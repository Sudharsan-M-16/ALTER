"""Short SQLite transactions. Only server-generated IDs and vetted fixture snapshots are stored."""

import json
import time
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

from alembic import command
from alembic.config import Config
from sqlalchemy import URL, create_engine, event

from .domain import Scenario, research_plan
from .radar import canonical, sha
from .sources import DOCS, FEEDS


def uid() -> str:
    return uuid4().hex


class Store:
    def __init__(self, directory: Path, clock=time.time, *, max_run_microusd=0):
        self.directory = directory.resolve()
        if self.directory.is_relative_to("/mnt/c"):
            raise ValueError("choose a Linux filesystem for SQLite state")
        self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.clock = clock
        self.max_run_microusd = max_run_microusd
        self.engine = create_engine(
            URL.create("sqlite", database=str(self.directory / "alter.sqlite")),
            connect_args={"timeout": 10},
        )

        @event.listens_for(self.engine, "connect")
        def configure(db, _record):
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA synchronous=FULL")

    def migrate(self):
        config = Config()
        config.set_main_option(
            "script_location", str(Path(__file__).parent / "migrations")
        )
        with self.engine.connect() as db:
            db.exec_driver_sql("PRAGMA journal_mode=WAL")
            db.commit()
            db.exec_driver_sql("BEGIN IMMEDIATE")
            config.attributes["connection"] = db
            command.upgrade(config, "head")
            db.commit()
        self.cleanup_objects()

    def cleanup_objects(self):
        with self.transaction() as sql:
            for (digest,) in sql("SELECT digest FROM garbage_objects").all():
                used = sql(
                    "SELECT count(*) FROM artifacts WHERE digest=?", (digest,)
                ).scalar_one()
                if (
                    not used
                    and len(digest) == 64
                    and all(ch in "0123456789abcdef" for ch in digest)
                ):
                    (self.directory / "objects" / digest).unlink(missing_ok=True)
                sql("DELETE FROM garbage_objects WHERE digest=?", (digest,))

    def delete(self, key):
        with self.transaction() as sql:
            if not sql("SELECT id FROM contracts WHERE id=?", (key,)).scalar():
                raise ValueError("unknown responsibility")
            self._cancel_open(sql, key)
            subset = "(SELECT id FROM runs WHERE contract_id=?)"
            # Preserve only anonymous rate-limit counters until their rolling window expires.
            sql(
                """INSERT INTO retired_quota(provider,started,calls,tokens)
                SELECT provider,started,count(*),sum(coalesce(input_tokens+output_tokens,ceiling))
                FROM quota_entries WHERE run_id IN """
                + subset
                + """ AND started>? GROUP BY provider,started
                ON CONFLICT(provider,started) DO UPDATE SET calls=calls+excluded.calls,tokens=tokens+excluded.tokens""",
                (key, self.now() - 86400),
            )
            sql(
                "INSERT OR IGNORE INTO garbage_objects SELECT digest FROM artifacts WHERE run_id IN "
                + subset,
                (key,),
            )
            for table in (
                "attention_samples",
                "feedback",
                "decisions",
                "quota_entries",
                "budget_entries",
                "artifacts",
                "attempts",
                "tasks",
            ):
                sql("DELETE FROM " + table + " WHERE run_id IN " + subset, (key,))
            for table in ("audit_events", "checkpoints", "runs", "versions"):
                sql("DELETE FROM " + table + " WHERE contract_id=?", (key,))
            sql("DELETE FROM contracts WHERE id=?", (key,))
        self.cleanup_objects()

    @contextmanager
    def transaction(self):
        with self.engine.connect() as db:
            db.exec_driver_sql("BEGIN IMMEDIATE")
            yield db.exec_driver_sql
            db.commit()

    def now(self):
        return int(self.clock())

    def audit(self, sql, contract, run, kind):
        sql(
            "INSERT INTO audit_events(contract_id,run_id,kind,at) VALUES(?,?,?,?)",
            (contract, run, kind, self.now()),
        )

    def create(self, case: Scenario) -> str:
        research_plan(case.contract).ordered(case.contract)
        key = uid()
        with self.transaction() as sql:
            sql("INSERT INTO contracts(id,status) VALUES(?,'DRAFT')", (key,))
            self._version(sql, key, case, 1)
        return key

    def _version(self, sql, key, case, version):
        if case.contract.limits.budget_microusd > self.max_run_microusd:
            raise ValueError("contract exceeds deployment monetary limit")
        if (
            case.source_mode == "live_feed"
            and set(case.contract.source_policy.required_sources) - FEEDS.keys()
        ):
            raise ValueError("unknown live source")
        if (
            case.source_mode == "live_docs"
            and set(case.contract.source_policy.required_sources) - DOCS.keys()
        ):
            raise ValueError("unknown documentation source")
        if (
            case.source_mode == "live_repo"
            and case.contract.source_policy.required_sources != ["github"]
        ):
            raise ValueError("invalid repository source")
        payload = canonical(case.model_dump()).decode()
        sql(
            "INSERT INTO versions VALUES(?,?,?,?)",
            (key, version, payload, sha(payload.encode())),
        )
        self.audit(sql, key, None, "DRAFT_CREATED")

    def revise(self, key: str, case: Scenario) -> int:
        research_plan(case.contract).ordered(case.contract)
        with self.transaction() as sql:
            latest = sql(
                "SELECT max(version) FROM versions WHERE contract_id=?", (key,)
            ).scalar_one()
            if latest is None:
                raise ValueError("unknown contract")
            self._version(sql, key, case, latest + 1)
            return latest + 1

    def activate(
        self, key: str, version: int, *, allow_public_feed=False, allow_model=None
    ):
        with self.transaction() as sql:
            latest = sql(
                "SELECT max(version) FROM versions WHERE contract_id=?", (key,)
            ).scalar_one()
            if version != latest or not latest:
                raise ValueError("stale or unknown draft")
            spec = sql(
                "SELECT spec FROM versions WHERE contract_id=? AND version=?",
                (key, version),
            ).scalar_one()
            case = Scenario.model_validate_json(spec)
            if case.source_mode != "fixture" and not allow_public_feed:
                raise ValueError(
                    "live source activation requires explicit public feed permission"
                )
            if case.contract.hosted_model != allow_model:
                raise ValueError("activation must explicitly match the approved model")
            expiry = case.contract.source_policy.grant_expires_at
            if expiry is not None and expiry <= self.now():
                raise ValueError("expired source grant")
            current = sql(
                "SELECT status,active_version FROM contracts WHERE id=?", (key,)
            ).one()
            if current == ("ACTIVE", version):
                return
            self._cancel_open(sql, key)
            sql(
                "UPDATE contracts SET status='ACTIVE', active_version=?, next_due=? WHERE id=?",
                (
                    version,
                    None if case.contract.mode == "decision_mission" else self.now(),
                    key,
                ),
            )
            self.audit(sql, key, None, "ACTIVATED")

    def _cancel_open(self, sql, key):
        for (run,) in sql(
            "SELECT id FROM runs WHERE contract_id=? AND state='OPEN'", (key,)
        ).all():
            self.stop_run(sql, run, "CANCELED")

    def stop_run(self, sql, run, state):
        key = sql(
            "SELECT contract_id FROM runs WHERE id=? AND state='OPEN'", (run,)
        ).scalar()
        if key is None:
            return
        sql("UPDATE runs SET state=? WHERE id=?", (state, run))
        sql(
            "UPDATE tasks SET state='STOPPED', owner=NULL WHERE run_id=? AND state!='DONE'",
            (run,),
        )
        sql(
            "UPDATE budget_entries SET state='UNKNOWN' WHERE run_id=? AND state='RESERVED'",
            (run,),
        )
        sql(
            "UPDATE attempts SET state='STOPPED', ended=? WHERE run_id=? AND state='RUNNING'",
            (self.now(), run),
        )
        self.audit(sql, key, run, state)
        from .attention import notify

        notify(sql, self.now(), run, state)

    def pause(self, key: str):
        with self.transaction() as sql:
            if not sql(
                "UPDATE contracts SET status='PAUSED',next_due=NULL WHERE id=?", (key,)
            ).rowcount:
                raise ValueError("unknown contract")
            self._cancel_open(sql, key)
            self.audit(sql, key, None, "PAUSED")

    def cancel(self, run: str):
        with self.transaction() as sql:
            if sql("SELECT id FROM runs WHERE id=?", (run,)).scalar() is None:
                raise ValueError("unknown run")
            self.stop_run(sql, run, "CANCELED")

    def _enqueue(self, sql, key: str, slot: str):
        row = sql(
            """SELECT v.version,v.spec FROM versions v JOIN contracts c ON c.id=v.contract_id
                     AND c.active_version=v.version WHERE c.id=? AND c.status='ACTIVE'""",
            (key,),
        ).first()
        if row is None:
            raise ValueError("run requires an active contract")
        version, spec = row
        existing = sql(
            "SELECT id FROM runs WHERE contract_id=? AND version=? AND slot=?",
            (key, version, slot),
        ).scalar()
        if existing:
            return existing
        case = Scenario.model_validate_json(spec)
        run = uid()
        sql(
            "INSERT INTO runs(id,contract_id,version,slot,state,deadline,snapshot) VALUES(?,?,?,?,'OPEN',?,?)",
            (
                run,
                key,
                version,
                slot,
                self.now() + case.contract.limits.deadline_seconds,
                spec,
            ),
        )
        for node in research_plan(case.contract).ordered(case.contract):
            sql(
                "INSERT INTO tasks(run_id,node,spec,state) VALUES(?,?,?,'WAITING')",
                (run, node.id, node.model_dump_json()),
            )
        self.audit(sql, key, run, "ENQUEUED")
        return run

    def enqueue(self, key: str, request_key: str):
        if not 1 <= len(request_key) <= 128:
            raise ValueError("invalid request key")
        with self.transaction() as sql:
            return self._enqueue(sql, key, "manual/" + request_key)

    def tick(self) -> list[str]:
        now = self.now()
        with self.transaction() as sql:
            due = sql(
                """SELECT c.id,c.next_due,v.spec FROM contracts c JOIN versions v
                     ON v.contract_id=c.id AND v.version=c.active_version
                     WHERE c.status='ACTIVE' AND c.next_due<=?""",
                (now,),
            ).all()
            runs = []
            for key, first, spec in due:
                interval = Scenario.model_validate_json(spec).contract.interval_seconds
                latest = first + (now - first) // interval * interval
                runs.append(self._enqueue(sql, key, f"utc/{latest}"))
                sql(
                    "UPDATE contracts SET next_due=? WHERE id=?",
                    (latest + interval, key),
                )
            return runs

    def inspect(self, run):
        with self.engine.connect() as db:
            db.exec_driver_sql("BEGIN")
            row = (
                db.exec_driver_sql(
                    "SELECT id,contract_id,version,slot,state,deadline FROM runs WHERE id=?",
                    (run,),
                )
                .mappings()
                .first()
            )
            if row is None:
                raise ValueError("unknown run")
            data = dict(row)
            data["attempts"] = [
                dict(r)
                for r in db.exec_driver_sql(
                    "SELECT node,attempt,state,started,ended FROM attempts WHERE run_id=? ORDER BY rowid",
                    (run,),
                ).mappings()
            ]
            artifact = db.exec_driver_sql(
                "SELECT digest, report FROM artifacts WHERE run_id=?", (run,)
            ).first()
            if (
                artifact is not None
                and sha(artifact.report.encode()) != artifact.digest
            ):
                raise ValueError("stored report failed its integrity check")
            data["report"] = json.loads(artifact.report) if artifact else None
            data["attention"] = [
                dict(r)
                for r in db.exec_driver_sql(
                    "SELECT category,seconds FROM attention_samples WHERE run_id=? ORDER BY rowid",
                    (run,),
                ).mappings()
            ]
            data["model_attempts"] = [
                dict(r)
                for r in db.exec_driver_sql(
                    """SELECT provider,model,started,input_tokens,output_tokens,prompt_hash FROM quota_entries
                   WHERE run_id=? ORDER BY started""",
                    (run,),
                ).mappings()
            ]
            data["ledger"] = [
                dict(r)
                for r in db.exec_driver_sql(
                    "SELECT node,attempt,reserved,actual,state,model,prompt_hash,usage FROM budget_entries WHERE run_id=?",
                    (run,),
                ).mappings()
            ]
            data["metrics"] = run_metrics(
                data,
                db.exec_driver_sql(
                    "SELECT kind, occurrences, state FROM decisions WHERE run_id=?",
                    (run,),
                ).all(),
            )
            return data


def run_metrics(data, decisions):
    """Summarize existing observations. Retry and decision counts describe persisted rows."""
    attempts, calls = data["attempts"], data["model_attempts"]
    complete = (
        data["state"] != "OPEN"
        and bool(attempts)
        and all(a["ended"] is not None for a in attempts)
    )
    return {
        "attempt_span_seconds": (
            max(a["ended"] for a in attempts) - min(a["started"] for a in attempts)
            if complete
            else None
        ),
        "task_attempts": len(attempts),
        "retries": sum(a["attempt"] > 1 for a in attempts),
        "unsuccessful_attempts": sum(
            a["state"] not in {"DONE", "RUNNING"} for a in attempts
        ),
        "model_reservations": len(calls),
        "model_reservations_with_usage": sum(
            c["input_tokens"] is not None and c["output_tokens"] is not None
            for c in calls
        ),
        "known_input_tokens": sum(c["input_tokens"] or 0 for c in calls),
        "known_output_tokens": sum(c["output_tokens"] or 0 for c in calls),
        "verification_state": data["report"]["status"] if data["report"] else None,
        "completion_state": data["state"],
        "current_review_decisions": sum(
            kind == "review_required" and state == "OPEN"
            for kind, _, state in decisions
        ),
        "grouped_duplicate_notifications": sum(count - 1 for _, count, _ in decisions),
    }
