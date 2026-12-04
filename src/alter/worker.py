"""Lease-fenced fixture execution. All task work happens outside claim transactions."""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import UTC
from tempfile import NamedTemporaryFile

from .brief import fingerprint
from .domain import Claim, Scenario, SourceSnapshot, TaskSpec
from .provider import ProviderStop
from .radar import canonical, collect, fake_provider, material, sha, verify
from .sources import acquire, acquire_workflow
from .store import Store, uid


@dataclass(frozen=True)
class Work:
    run: str
    contract_id: str
    version: int
    task: TaskSpec
    owner: str
    case: Scenario
    results: dict


class Worker:
    def __init__(self, store: Store, lease_seconds: int = 15, provider=None):
        if lease_seconds <= 0:
            raise ValueError("lease must be positive")
        self.store = store
        self.lease_seconds = lease_seconds
        self.provider = provider

    def claim(self) -> Work | None:
        with self.store.transaction() as sql:
            now = self.store.now()
            expired = (
                sql("SELECT id FROM runs WHERE state='OPEN' AND deadline<=?", (now,))
                .scalars()
                .all()
            )
            for run in expired:
                self.store.stop_run(sql, run, "TIMED_OUT")
            # Serialize runs of the same responsibility so the next snapshot sees its predecessor.
            runs = sql("""SELECT r.id,r.contract_id,r.version,r.snapshot,r.deadline,r.history FROM runs r
                WHERE r.state='OPEN' AND NOT EXISTS(SELECT 1 FROM runs older WHERE
                older.contract_id=r.contract_id AND older.state='OPEN' AND older.rowid<r.rowid)
                ORDER BY r.rowid""").all()
            occupied = sql(
                "SELECT count(*) FROM tasks WHERE state='RUNNING' AND expires>?", (now,)
            ).scalar_one()
            for run, key, version, snapshot, deadline, history in runs:
                case = Scenario.model_validate_json(snapshot)
                rows = (
                    sql("SELECT * FROM tasks WHERE run_id=? ORDER BY rowid", (run,))
                    .mappings()
                    .all()
                )
                if any(
                    r["state"] == "RUNNING"
                    and r["expires"] <= now
                    and r["tries"] >= 1 + case.contract.limits.max_retries_per_task
                    for r in rows
                ):
                    self.store.stop_run(sql, run, "FAILED")
                    continue
                active = sum(
                    r["state"] == "RUNNING" and r["expires"] > now for r in rows
                )
                if occupied >= 3 or active >= case.contract.limits.max_parallel:
                    continue
                if history is None:
                    previous = dict(case.previous)
                    for source, items in sql(
                        "SELECT source,items FROM checkpoints WHERE contract_id=? AND version=?",
                        (key, version),
                    ):
                        previous[source] = json.loads(items)
                    history = json.dumps(previous)
                    sql("UPDATE runs SET history=? WHERE id=?", (history, run))
                case = case.model_copy(update={"previous": json.loads(history)})
                completed = {
                    r["node"]: json.loads(r["result"])
                    for r in rows
                    if r["state"] == "DONE"
                }
                for row in rows:
                    task = TaskSpec.model_validate_json(row["spec"])
                    if (
                        row["state"] == "DONE"
                        or (row["state"] == "BACKOFF" and row["expires"] > now)
                        or not set(task.depends_on) <= completed.keys()
                    ):
                        continue
                    if row["state"] == "RUNNING":
                        if row["expires"] > now:
                            continue
                        sql(
                            """UPDATE budget_entries SET state='UNKNOWN' WHERE run_id=? AND node=?
                               AND attempt=? AND state='RESERVED'""",
                            (run, task.id, row["tries"]),
                        )
                        sql(
                            "UPDATE attempts SET state='EXPIRED',ended=? WHERE run_id=? AND node=? AND owner=?",
                            (now, run, task.id, row["owner"]),
                        )
                    owner = uid()
                    lease = self.lease_seconds
                    if task.capability == "synthesize" and case.contract.hosted_model:
                        lease = max(lease, 90)
                    sql(
                        """UPDATE tasks SET state='RUNNING',tries=tries+1,owner=?,expires=?
                           WHERE run_id=? AND node=?""",
                        (owner, min(now + lease, deadline), run, task.id),
                    )
                    sql(
                        "INSERT INTO attempts VALUES(?,?,?,?,'RUNNING',?,NULL)",
                        (run, task.id, row["tries"] + 1, owner, now),
                    )
                    return Work(run, key, version, task, owner, case, completed)
        return None

    def execute(self, work: Work):
        task = work.task
        if task.capability == "fixture_read":
            snap = next(
                (s for s in work.case.snapshots if s.source == task.source), None
            )
            return snap.model_dump() if snap else None
        if task.capability in {"feed_read", "github_read", "docs_read"}:
            return self.fetch(work).model_dump()
        case = self.observed(work)
        evidence = [row for snap in case.snapshots for row in collect(snap)]
        if task.capability == "synthesize":
            required = material(case, evidence)
            if (
                case.contract.hosted_model
                and len(required) > 1
                and not case.contract.research_brief
            ):
                if self.provider is None:
                    raise ProviderStop("DECISION_REQUIRED")
                claims = self.provider.generate(self.store, work, required)
            else:
                claims = fake_provider(required, case.provider_fault)
            return [c.model_dump() for c in claims]
        claims = [Claim.model_validate(c) for c in work.results["draft"]]
        report = verify(case, evidence, claims)
        report["route_reasons"] = {
            "read": "Independent approved sources can be observed concurrently.",
            "synthesize": (
                "Bounded inference ranks material observations."
                if case.contract.hosted_model
                and len(material(case, evidence)) > 1
                and not case.contract.research_brief
                else "Deterministic selection satisfies this evidence check."
            ),
            "verify": "Exact excerpt, citation and coverage checks run in code.",
        }
        trace = self.store.inspect(work.run)
        if trace["model_attempts"]:
            report["provider"] = case.contract.provider
            report["model_attempts"] = trace["model_attempts"]
        entries = trace["ledger"]
        if entries:
            report["provider"] = case.contract.hosted_model
            report["cost_microusd"] = (
                sum(e["actual"] for e in entries)
                if all(e["actual"] is not None for e in entries)
                else None
            )
            report["ledger"] = entries
        return report

    def observed(self, work):
        snapshots = [
            SourceSnapshot.model_validate(result)
            for node, result in work.results.items()
            if node.startswith("read_") and result is not None
        ]
        return work.case.model_copy(update={"snapshots": snapshots})

    def fetch(self, work):
        from datetime import datetime

        source = work.task.source
        with self.store.transaction() as sql:
            now = self.store.now()
            expiry = sql(
                """SELECT expires FROM tasks WHERE run_id=? AND node=? AND owner=?
                            AND state='RUNNING' AND expires>?""",
                (work.run, work.task.id, work.owner, now),
            ).scalar()
            grant_expiry = work.case.contract.source_policy.grant_expires_at or 0
            expiry = min(expiry or 0, grant_expiry)
            slot = (
                source
                if not work.case.contract.repository
                else "github/" + work.case.contract.repository.slug.lower()
            )
            is_arxiv = source.startswith("arxiv_")
            arxiv_ready = (
                not is_arxiv
                or (
                    sql(
                        "SELECT next_allowed FROM source_slots WHERE source='arxiv/shared'"
                    ).scalar()
                    or 0
                )
                <= now
            )
            reserved = (
                expiry > now
                and arxiv_ready
                and sql(
                    """INSERT INTO source_slots VALUES(?,?) ON CONFLICT(source)
                DO UPDATE SET next_allowed=excluded.next_allowed WHERE source_slots.next_allowed<=?""",
                    (slot, now + (3600 if source == "arxiv_cs_dc" else 60), now),
                ).rowcount
            )
            if reserved and is_arxiv:
                sql(
                    """INSERT INTO source_slots VALUES('arxiv/shared',?)
                    ON CONFLICT(source) DO UPDATE SET next_allowed=excluded.next_allowed""",
                    (now + 15,),
                )
        if not reserved:
            return SourceSnapshot(
                source=source,
                status="unavailable",
                items=[],
                failure_reason="dispatch_blocked",
                observed_at=datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
        timeout = min(10, expiry - now)
        if work.task.capability != "feed_read":

            def still_authorized():
                with self.store.engine.connect() as db:
                    now = self.store.now()
                    return (
                        now < grant_expiry
                        and db.exec_driver_sql(
                            """SELECT 1 FROM tasks WHERE run_id=? AND node=? AND owner=?
                           AND state='RUNNING' AND expires>?""",
                            (work.run, work.task.id, work.owner, now),
                        ).scalar()
                        == 1
                    )

            return acquire_workflow(
                work.case.contract, source, timeout, authorize=still_authorized
            )
        return acquire(
            source, work.case.contract.source_policy.required_sources, timeout
        )

    def publish_file(self, payload: bytes):
        directory = self.store.directory / "objects"
        directory.mkdir(mode=0o700, exist_ok=True)
        path = directory / sha(payload)
        if path.exists() and sha(path.read_bytes()) == path.name:
            return
        with NamedTemporaryFile(dir=directory, delete=False) as tmp:
            tmp.write(payload)
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(tmp.name, path)
        fd = os.open(directory, os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

    def finish(self, work: Work, result) -> bool:
        payload = canonical(result)
        final = work.task.capability == "verify"
        with self.store.transaction() as sql:
            now = self.store.now()
            valid = sql(
                """UPDATE tasks SET state='DONE',result=?,owner=NULL WHERE
                run_id=? AND node=? AND state='RUNNING' AND owner=? AND expires>?""",
                (payload.decode(), work.run, work.task.id, work.owner, now),
            ).rowcount
            if not valid:
                return False
            if work.task.capability in {
                "feed_read",
                "docs_read",
                "github_read",
            } and result.get("failure_reason") in {
                "timeout",
                "http_429",
                "http_502",
                "http_503",
                "http_504",
            }:
                slot = (
                    "github/" + work.case.contract.repository.slug.lower()
                    if work.case.contract.repository
                    else work.task.source
                )
                next_slot = sql(
                    "SELECT next_allowed FROM source_slots WHERE source=?", (slot,)
                ).scalar()
                tries, deadline = sql(
                    """SELECT t.tries,r.deadline FROM tasks t JOIN runs r ON r.id=t.run_id
                    WHERE t.run_id=? AND t.node=?""",
                    (work.run, work.task.id),
                ).one()
                upstream_delay = result.get("retry_after_seconds")
                retry_at = max(
                    now + 2**tries, next_slot or now, now + (upstream_delay or 0)
                )
                if upstream_delay is not None:
                    sql(
                        "UPDATE source_slots SET next_allowed=max(next_allowed,?) WHERE source=?",
                        (retry_at, slot),
                    )
                if (
                    tries <= work.case.contract.limits.max_retries_per_task
                    and retry_at
                    < min(
                        deadline,
                        work.case.contract.source_policy.grant_expires_at or deadline,
                    )
                ):
                    sql(
                        "UPDATE tasks SET state='BACKOFF',expires=? WHERE run_id=? AND node=?",
                        (retry_at, work.run, work.task.id),
                    )
                    sql(
                        "UPDATE attempts SET state='TRANSIENT',ended=? WHERE run_id=? AND node=? AND owner=?",
                        (now, work.run, work.task.id, work.owner),
                    )
                    return True
            sql(
                "UPDATE attempts SET state='DONE',ended=? WHERE run_id=? AND node=? AND owner=?",
                (now, work.run, work.task.id, work.owner),
            )
            if final:
                # The manifest becomes visible on commit. After a crash the same bytes are reusable.
                self.publish_file(payload)
                sql(
                    "INSERT INTO artifacts VALUES(?,?,?)",
                    (work.run, sha(payload), payload.decode()),
                )
                sql("UPDATE runs SET state=? WHERE id=?", (result["status"], work.run))
                if result["status"] in {"VERIFIED", "BASELINE", "NO_CHANGE"}:
                    for snap in self.observed(work).snapshots:
                        items = dict(work.case.previous.get(snap.source, {}))
                        items.update(
                            {item.id: fingerprint(item) for item in snap.items}
                        )
                        sql(
                            """INSERT INTO checkpoints VALUES(?,?,?,?) ON CONFLICT(contract_id,version,source)
                               DO UPDATE SET items=excluded.items""",
                            (
                                work.contract_id,
                                work.version,
                                snap.source,
                                json.dumps(items),
                            ),
                        )
                self.store.audit(sql, work.contract_id, work.run, result["status"])
                from .attention import notify

                notify(sql, now, work.run, result["status"], result)
            return True

    def step(self) -> bool:
        work = self.claim()
        if work is None:
            return False
        try:
            result = self.execute(work)
        except ProviderStop as stop:
            with self.store.transaction() as sql:
                owned = sql(
                    """SELECT 1 FROM tasks WHERE run_id=? AND node=? AND owner=?
                               AND state='RUNNING' AND expires>?""",
                    (work.run, work.task.id, work.owner, self.store.now()),
                ).scalar()
                if owned:
                    self.store.stop_run(sql, work.run, stop.state)
            return True
        self.finish(work, result)
        return True

    def drain(self, should_stop=None):
        def consume():
            while should_stop is None or not should_stop():
                if not self.step():
                    return

        with ThreadPoolExecutor(max_workers=3) as pool:
            futures = [pool.submit(consume) for _ in range(3)]
            for future in futures:
                future.result()
