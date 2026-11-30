"""Integer micro-USD accounting. Rates and reservation bounds must come from trusted configuration."""

import json
from typing import TYPE_CHECKING

from .domain import Scenario, TaskSpec
from .store import Store, uid

if TYPE_CHECKING:
    from .worker import Work


class Ledger:
    def __init__(self, store: Store, daily_limit: int):
        if type(daily_limit) is not int or daily_limit < 0:
            raise ValueError("invalid daily limit")
        self.store, self.daily_limit = store, daily_limit

    def reserve(
        self, work: "Work", upper_bound: int, *, model=None, prompt_hash=None
    ) -> str:
        if type(upper_bound) is not int or upper_bound <= 0:
            raise ValueError("positive integer reservation required")
        with self.store.transaction() as sql:
            now = self.store.now()
            row = sql(
                """SELECT t.tries,r.snapshot,t.spec FROM tasks t JOIN runs r ON r.id=t.run_id
                JOIN contracts c ON c.id=r.contract_id AND c.active_version=r.version
                WHERE r.id=? AND t.node=? AND t.owner=? AND t.state='RUNNING'
                AND t.expires>? AND r.deadline>? AND r.state='OPEN' AND c.status='ACTIVE'""",
                (work.run, work.task.id, work.owner, now, now),
            ).first()
            if row is None:
                raise ValueError("attempt no longer authorized")
            if TaskSpec.model_validate_json(row.spec).capability != "synthesize":
                raise ValueError("not a model task")
            contract = Scenario.model_validate_json(row.snapshot).contract
            if model is not None and (
                model != contract.hosted_model
                or (contract.source_policy.grant_expires_at or 0) <= now
            ):
                raise ValueError("model egress not authorized")
            limits = contract.limits
            day = now // 86400
            run_spend, calls = sql(
                """SELECT coalesce(sum(coalesce(actual,reserved)),0), count(*)
                                       FROM budget_entries WHERE run_id=?""",
                (work.run,),
            ).one()
            daily_spend = sql(
                "SELECT coalesce(sum(coalesce(actual,reserved)),0) FROM budget_entries WHERE day=?",
                (day,),
            ).scalar_one()
            if (
                calls >= limits.max_model_calls
                or run_spend + upper_bound > limits.budget_microusd
                or (daily_spend + upper_bound > self.daily_limit)
            ):
                raise ValueError("budget or call limit exceeded")
            key = uid()
            sql(
                """INSERT INTO budget_entries(id,run_id,node,attempt,day,reserved,state,model,prompt_hash)
                   VALUES(?,?,?,?,?,?,'RESERVED',?,?)""",
                (
                    key,
                    work.run,
                    work.task.id,
                    row.tries,
                    day,
                    upper_bound,
                    model,
                    prompt_hash,
                ),
            )
            return key

    def unknown(self, key):
        with self.store.transaction() as sql:
            if not sql(
                "UPDATE budget_entries SET state='UNKNOWN' WHERE id=? AND state!='SETTLED'",
                (key,),
            ).rowcount:
                raise ValueError("unknown or already settled reservation")

    def settle(self, key, actual, *, usage=None):
        if type(actual) is not int or actual < 0:
            raise ValueError("invalid actual charge")
        with self.store.transaction() as sql:
            row = sql("SELECT actual FROM budget_entries WHERE id=?", (key,)).first()
            if row is None or (row.actual is not None and row.actual != actual):
                raise ValueError("unknown or conflicting settlement")
            sql(
                "UPDATE budget_entries SET actual=?,state='SETTLED',usage=coalesce(usage,?) WHERE id=?",
                (actual, json.dumps(usage) if usage else None, key),
            )
