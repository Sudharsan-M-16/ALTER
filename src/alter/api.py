"""Single-owner, same-origin loopback application."""

import hashlib
import hmac
import json
import secrets
import sqlite3
import time
from contextlib import asynccontextmanager
from threading import Event, Thread
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import Field, ValidationError
from sqlalchemy.exc import OperationalError
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import attention
from .domain import Record, Scenario
from .radar import markdown
from .store import Store, uid
from .templates import ROOT, compile_request
from .templates import Request as CompileRequest
from .worker import Worker


class Activation(Record):
    version: int = Field(ge=1)
    allow_public_sources: bool = False
    allow_model: str | None = None


class Trigger(Record):
    request_key: str = Field(min_length=1, max_length=128)


class Preference(Record):
    detail: Literal["compact", "standard"]


class Resolution(Record):
    accept: bool


class AttentionSample(Record):
    category: Literal[
        "setup",
        "instruction",
        "approval",
        "review",
        "correction",
        "repair",
        "administration",
        "manual_baseline",
    ]
    seconds: int = Field(ge=0, le=86400)


def application(store: Store, provider=None, *, background=True):
    signing = secrets.token_bytes(32)
    stop = Event()
    health = {"scheduler": "disabled"}

    def loop():
        worker = Worker(store, provider=provider)
        try:
            while not stop.is_set():
                health["scheduler"] = "running"
                try:
                    store.tick()
                    worker.drain(stop.is_set)
                except OperationalError as error:
                    code = getattr(error.orig, "sqlite_errorcode", 0)
                    if code & 0xFF not in {sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED}:
                        raise
                    health["scheduler"] = "database_busy"
                stop.wait(1)
        except Exception:
            health["scheduler"] = "failed"
            raise

    @asynccontextmanager
    async def lifespan(app):
        store.migrate()
        thread = Thread(target=loop, name="alter-scheduler", daemon=True)
        if background:
            thread.start()
        try:
            yield
        finally:
            stop.set()
            if background:
                thread.join()
            store.engine.dispose()

    app = FastAPI(
        title="ALTER",
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])

    def tag(value):
        return hmac.new(signing, value.encode(), hashlib.sha256).hexdigest()

    def valid_cookie(cookie):
        try:
            stamp, nonce, signature = cookie.split(".")
            return 0 <= time.time() - int(stamp) < 86400 and hmac.compare_digest(
                signature, tag(stamp + "." + nonce)
            )
        except (ValueError, TypeError):
            return False

    @app.middleware("http")
    async def protect(req, call_next):
        if req.url.hostname not in {"localhost", "127.0.0.1"}:
            return JSONResponse({"error": "invalid host"}, 400)
        if req.headers.get("sec-fetch-site") == "cross-site":
            return JSONResponse({"error": "cross-site request denied"}, 403)
        if req.method not in {"GET", "HEAD"}:
            cookie = req.cookies.get("alter_session", "")
            origin = req.headers.get("origin")
            if (
                origin != str(req.base_url).rstrip("/")
                or not valid_cookie(cookie)
                or not hmac.compare_digest(
                    req.headers.get("x-alter-csrf", ""), tag("csrf/" + cookie)
                )
            ):
                return JSONResponse({"error": "session or origin rejected"}, 403)
            try:
                length = int(req.headers.get("content-length", "0"))
            except ValueError:
                return JSONResponse({"error": "invalid content length"}, 400)
            if length > 262144 or "transfer-encoding" in req.headers:
                return JSONResponse({"error": "request too large"}, 413)
        response = await call_next(req)
        response.headers.update(
            {
                "X-Content-Type-Options": "nosniff",
                "Referrer-Policy": "no-referrer",
                "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
                "Cache-Control": "no-store",
            }
        )
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid(req, exc):
        return JSONResponse(
            {
                "error": "invalid request",
                "fields": [list(e["loc"]) for e in exc.errors()],
            },
            422,
        )

    @app.exception_handler(ValueError)
    async def conflict(req, exc):
        if isinstance(exc, ValidationError):
            return JSONResponse(
                {
                    "error": "invalid contract",
                    "fields": [list(e["loc"]) for e in exc.errors()],
                },
                422,
            )
        return JSONResponse({"error": str(exc)}, 409)

    def rows(statement, args=()):
        with store.engine.connect() as db:
            return [dict(r) for r in db.exec_driver_sql(statement, args).mappings()]

    base = "/api/v1"

    @app.get(base + "/session")
    def session(req: Request):
        cookie = req.cookies.get("alter_session", "")
        if not valid_cookie(cookie):
            ident = f"{int(time.time())}.{secrets.token_hex(24)}"
            cookie = ident + "." + tag(ident)
        response = JSONResponse({"csrf": tag("csrf/" + cookie)})
        response.set_cookie(
            "alter_session",
            cookie,
            httponly=True,
            samesite="strict",
            max_age=86400,
            path="/",
        )
        return response

    @app.get(base + "/health")
    def get_health():
        return health

    @app.post(base + "/contracts/compile")
    def compile_contract(payload: CompileRequest):
        return compile_request(payload)

    @app.post(base + "/contracts")
    def create(payload: Scenario):
        if payload.contract.limits.budget_microusd:
            raise ValueError("deployment monetary cap is zero")
        return {"id": store.create(payload), "version": 1}

    @app.get(base + "/contracts")
    def contracts():
        return rows("""SELECT c.*,v.version AS latest_version,json_extract(v.spec,'$.contract.objective') AS objective,
            json_extract(v.spec,'$.contract.mode') mode,json_extract(v.spec,'$.source_mode') source_mode
            FROM contracts c JOIN versions v ON v.contract_id=c.id AND v.version=
            (SELECT max(version) FROM versions WHERE contract_id=c.id) ORDER BY c.rowid DESC""")

    @app.get(base + "/contracts/{key}")
    def detail(key: str):
        versions = rows(
            "SELECT version,hash,spec FROM versions WHERE contract_id=? ORDER BY version DESC",
            (key,),
        )
        if not versions:
            raise HTTPException(404, "unknown responsibility")
        for v in versions:
            v["case"] = json.loads(v.pop("spec"))
        return {
            "versions": versions,
            "runs": rows(
                "SELECT id,state,slot,version FROM runs WHERE contract_id=? ORDER BY rowid DESC",
                (key,),
            ),
        }

    @app.post(base + "/contracts/{key}/versions")
    def revise(key: str, payload: Scenario):
        if payload.contract.limits.budget_microusd:
            raise ValueError("deployment monetary cap is zero")
        return {"version": store.revise(key, payload)}

    @app.post(base + "/contracts/{key}/activate")
    def activate(key: str, payload: Activation):
        store.activate(
            key,
            payload.version,
            allow_public_feed=payload.allow_public_sources,
            allow_model=payload.allow_model,
        )
        return {"status": "ACTIVE"}

    @app.post(base + "/contracts/{key}/pause")
    def pause(key: str):
        store.pause(key)
        return {"status": "PAUSED"}

    @app.post(base + "/contracts/{key}/run")
    def enqueue(key: str, payload: Trigger):
        return {"id": store.enqueue(key, payload.request_key)}

    @app.get(base + "/runs")
    def runs():
        return rows(
            "SELECT id,contract_id,version,slot,state FROM runs ORDER BY rowid DESC LIMIT 100"
        )

    @app.get(base + "/runs/{run}")
    def inspect(run: str):
        result = store.inspect(run)
        result["tasks"] = rows(
            "SELECT node,state,spec FROM tasks WHERE run_id=? ORDER BY rowid", (run,)
        )
        return result

    @app.post(base + "/runs/{run}/cancel")
    def cancel(run: str):
        store.cancel(run)
        return {"state": store.inspect(run)["state"]}

    @app.get(base + "/runs/{run}/artifacts")
    def artifacts(run: str):
        result = store.inspect(run)["report"]
        return {"json": result, "markdown": markdown(result) if result else None}

    @app.post(base + "/runs/{run}/attention")
    def record_attention(run: str, payload: AttentionSample):
        with store.transaction() as sql:
            if not sql("SELECT id FROM runs WHERE id=?", (run,)).scalar():
                raise HTTPException(404, "unknown run")
            sql(
                "INSERT INTO attention_samples VALUES(?,?,?,?,?)",
                (uid(), run, payload.category, payload.seconds, store.now()),
            )
        return {"recorded_seconds": payload.seconds}

    @app.get(base + "/decisions")
    def inbox():
        with store.transaction() as sql:
            sql(
                "UPDATE decisions SET state='EXPIRED' WHERE state='OPEN' AND expires<=?",
                (store.now(),),
            )
        return rows("""SELECT * FROM decisions ORDER BY
            CASE WHEN state <> 'OPEN' THEN 2 WHEN kind = 'review_required' THEN 0 ELSE 1 END,
            created DESC, id DESC""")

    @app.post(base + "/decisions/{key}/resolve")
    def resolve(key: str):
        attention.resolve(store, key)
        return {"state": "REVIEWED"}

    @app.post(base + "/artifacts/{run}/feedback")
    def propose(run: str, payload: Preference):
        return {"id": attention.propose(store, run, payload.detail)}

    @app.get(base + "/feedback")
    def list_feedback():
        return rows("SELECT * FROM feedback ORDER BY rowid DESC")

    @app.post(base + "/feedback/{key}/resolve")
    def feedback(key: str, payload: Resolution):
        return {"version": attention.decide_preference(store, key, payload.accept)}

    @app.get(base + "/usage")
    def usage():
        return {
            "caps_microusd": {"per_run": 0, "daily": 0, "monthly": 0},
            "paid_fallback": False,
            "model_attempts": rows(
                "SELECT provider,model,started,input_tokens,output_tokens FROM quota_entries ORDER BY started DESC"
            ),
            "capability_outcomes": rows("""SELECT json_extract(r.snapshot,'$.contract.mode') workflow,
                    json_extract(t.spec,'$.capability') capability,t.state,count(*) observations
                    FROM tasks t JOIN runs r ON r.id=t.run_id GROUP BY workflow,capability,t.state"""),
            "reported_attention": rows("""SELECT category,count(*) observations,sum(seconds) measured_seconds
                    FROM attention_samples GROUP BY category"""),
            "provider": provider.config.provider if provider else "mock",
        }

    @app.get(base + "/export")
    def export():
        tables = (
            "contracts",
            "versions",
            "runs",
            "tasks",
            "attempts",
            "artifacts",
            "audit_events",
            "decisions",
            "feedback",
            "checkpoints",
            "budget_entries",
            "quota_entries",
            "attention_samples",
        )
        with store.transaction() as sql:
            return {
                table: [dict(r) for r in sql("SELECT * FROM " + table).mappings()]
                for table in tables
            }

    @app.delete(base + "/contracts/{key}")
    def delete(key: str, confirm: str):
        if confirm != key:
            raise ValueError("confirm the selected responsibility ID")
        store.delete(key)
        return {"deleted": key}

    dist = ROOT / "frontend/dist"
    if dist.is_dir():
        app.mount("/", StaticFiles(directory=dist, html=True), name="frontend")
    return app
