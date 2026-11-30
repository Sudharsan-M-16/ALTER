"""Attention and explicit preference decisions for the single local owner."""

import json

from .domain import Scenario
from .radar import canonical, sha
from .store import uid


def notify(sql, now, run, state, report=None):
    if state in {"NO_CHANGE", "BASELINE", "CANCELED"}:
        return
    report = report or {}
    key, version = sql("SELECT contract_id,version FROM runs WHERE id=?", (run,)).one()
    kind = "deliverable" if state == "VERIFIED" else "review_required"
    payload = {
        "reason": state,
        "severity": "information" if kind == "deliverable" else "attention",
        "options": ["inspect_run", "acknowledge"]
        if kind == "deliverable"
        else ["inspect_run", "revise_contract", "pause"],
        "issues": report.get("issues", []),
        "evidence_ids": [f["evidence_id"] for f in report.get("findings", [])],
        "action": "inspect_report"
        if kind == "deliverable"
        else "review_scope_sources_or_limits",
    }
    digest = sha(canonical([key, version, state, payload, report.get("findings", [])]))
    sql(
        """INSERT INTO decisions VALUES(?,?,?,?,?,?,?,'OPEN',1,?,?,?) ON CONFLICT(dedupe) DO UPDATE SET
        occurrences=occurrences+1,run_id=excluded.run_id,expires=excluded.expires,
        state=CASE WHEN excluded.kind='review_required' THEN 'OPEN' ELSE decisions.state END""",
        (
            uid(),
            key,
            version,
            run,
            kind,
            state,
            digest,
            now,
            now + 7 * 86400,
            json.dumps(payload),
        ),
    )


def resolve(store, decision):
    with store.transaction() as sql:
        row = sql(
            """SELECT d.contract_id,d.run_id FROM decisions d JOIN contracts c ON c.id=d.contract_id
            AND c.active_version=d.version WHERE d.id=? AND d.state='OPEN' AND d.expires>?""",
            (decision, store.now()),
        ).first()
        if row is None:
            raise ValueError("decision expired, stale, or already resolved")
        sql("UPDATE decisions SET state='REVIEWED' WHERE id=?", (decision,))
        store.audit(sql, *row, "DECISION_REVIEWED")


def propose(store, run, detail):
    if detail not in {"standard", "compact"}:
        raise ValueError("unsupported preference")
    key = uid()
    with store.transaction() as sql:
        row = sql(
            """SELECT r.version,v.spec,r.contract_id FROM runs r JOIN artifacts a ON a.run_id=r.id
            JOIN versions v ON v.contract_id=r.contract_id AND v.version=r.version WHERE r.id=?""",
            (run,),
        ).first()
        if row is None:
            raise ValueError("deliverable required")
        current = Scenario.model_validate_json(row.spec).contract.report_detail
        if current == detail:
            raise ValueError("preference already set")
        sql(
            "INSERT INTO feedback VALUES(?,?,?,?,?,'PENDING')",
            (key, run, row.version, current, detail),
        )
        store.audit(sql, row.contract_id, run, "PREFERENCE_PROPOSED")
    return key


def decide_preference(store, key, accept):
    with store.transaction() as sql:
        row = (
            sql(
                """SELECT f.*,r.contract_id,v.spec,c.active_version,c.status FROM feedback f
            JOIN runs r ON r.id=f.run_id JOIN contracts c ON c.id=r.contract_id
            JOIN versions v ON v.contract_id=r.contract_id AND v.version=f.version
            WHERE f.id=? AND f.state='PENDING'""",
                (key,),
            )
            .mappings()
            .first()
        )
        if row is None:
            raise ValueError("unknown or resolved preference")
        version = row["version"]
        if accept:
            latest = sql(
                "SELECT max(version) FROM versions WHERE contract_id=?",
                (row["contract_id"],),
            ).scalar_one()
            if (
                row["active_version"] != version
                or latest != version
                or row["status"] != "ACTIVE"
            ):
                raise ValueError("preference targets a stale version")
            case = Scenario.model_validate_json(row["spec"])
            updated = case.model_copy(
                update={
                    "contract": case.contract.model_copy(
                        update={"report_detail": row["proposed"]}
                    )
                }
            )
            # Only a rendering preference is copied. This also supports rollback via an inverse proposal.
            version += 1
            store._version(sql, row["contract_id"], updated, version)
            store._cancel_open(sql, row["contract_id"])
            sql(
                "UPDATE contracts SET active_version=? WHERE id=?",
                (version, row["contract_id"]),
            )
            sql(
                """INSERT INTO checkpoints SELECT contract_id,?,source,items FROM checkpoints
                WHERE contract_id=? AND version=?""",
                (version, row["contract_id"], version - 1),
            )
        state = "ACCEPTED" if accept else "REJECTED"
        sql("UPDATE feedback SET state=? WHERE id=?", (state, key))
        store.audit(sql, row["contract_id"], row["run_id"], "PREFERENCE_" + state)
    return version
