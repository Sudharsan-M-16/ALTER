"""Conservative sliding-window quota reservations independent of money."""

from .provider import ProviderStop
from .store import uid


class Quota:
    def __init__(self, store):
        self.store = store

    def check_dispatch(self, work):
        with self.store.transaction() as sql:
            self._attempt(sql, work, self.store.now())

    def _attempt(self, sql, work, now):
        attempt = sql(
            """SELECT tries FROM tasks WHERE run_id=? AND node=? AND owner=?
                       AND expires>? AND state='RUNNING'""",
            (work.run, work.task.id, work.owner, now),
        ).scalar()
        expiry = work.case.contract.source_policy.grant_expires_at
        if not attempt or (expiry is not None and now >= expiry):
            raise ProviderStop("DENIED")
        return attempt

    def reserve(self, work, config, prompt_hash):
        with self.store.transaction() as sql:
            now = self.store.now()
            attempt = self._attempt(sql, work, now)
            calls = sql(
                "SELECT count(*) FROM quota_entries WHERE run_id=?", (work.run,)
            ).scalar_one()
            if calls >= work.case.contract.limits.max_model_calls:
                raise ProviderStop("QUOTA_BLOCKED")
            self._check_window(sql, config, now)
            key = uid()
            sql(
                "INSERT INTO quota_entries VALUES(?,?,?,?,?,?,?,?,NULL,NULL,?)",
                (
                    key,
                    work.run,
                    work.task.id,
                    attempt,
                    config.provider,
                    config.model,
                    now,
                    config.context_tokens,
                    prompt_hash,
                ),
            )
            return key

    @staticmethod
    def _check_window(sql, config, now):
        day = sql(
            "SELECT count(*) FROM quota_entries WHERE provider=? AND started>?",
            (config.provider, now - 86400),
        ).scalar_one()
        minute, tokens = sql(
            """SELECT count(*),coalesce(sum(coalesce(input_tokens+output_tokens,ceiling)),0)
            FROM quota_entries WHERE provider=? AND started>?""",
            (config.provider, now - 60),
        ).one()
        sql("DELETE FROM retired_quota WHERE started<=?", (now - 86400,))
        retired_day, retired_minute, retired_tokens = sql(
            """SELECT coalesce(sum(calls),0),
            coalesce(sum(CASE WHEN started>? THEN calls ELSE 0 END),0),
            coalesce(sum(CASE WHEN started>? THEN tokens ELSE 0 END),0)
            FROM retired_quota WHERE provider=?""",
            (now - 60, now - 60, config.provider),
        ).one()
        day += retired_day
        minute += retired_minute
        tokens += retired_tokens
        if (
            day >= config.requests_per_day
            or minute >= config.requests_per_minute
            or tokens + config.context_tokens > config.tokens_per_minute
        ):
            raise ProviderStop("QUOTA_BLOCKED")

    def reserve_draft(self, config):
        with self.store.transaction() as sql:
            now = self.store.now()
            self._check_window(sql, config, now)
            sql(
                """INSERT INTO retired_quota VALUES(?,?,1,?) ON CONFLICT(provider,started)
                   DO UPDATE SET calls=calls+1,tokens=tokens+excluded.tokens""",
                (config.provider, now, config.context_tokens),
            )

    def settle(self, key, used_input, used_output):
        with self.store.transaction() as sql:
            sql(
                "UPDATE quota_entries SET input_tokens=?,output_tokens=? WHERE id=?",
                (used_input, used_output, key),
            )
