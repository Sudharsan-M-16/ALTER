"""Optional local structured proposal. Source grants, model routing and activation remain operator inputs."""

from typing import Literal

from pydantic import Field

from .domain import Record
from .provider import OLLAMA, ProviderStop
from .quota import Quota
from .templates import Request, compile_request


class Proposal(Record):
    mode: Literal["research_radar", "decision_mission", "repository_steward"]
    keyword: str = Field(max_length=120)


def assisted_draft(request: Request, provider, store):
    cfg = provider.config
    if cfg.provider != "ollama":
        raise ProviderStop("DENIED")
    instruction = (
        "Classify the user's responsibility into one mode. For research_radar extract a short topic "
        "verbatim from the request as keyword. Use an empty keyword for other modes. Return only JSON."
    )
    if (
        len((request.objective + instruction).encode()) + 512 + cfg.output_tokens
        > cfg.context_tokens
    ):
        raise ValueError("request exceeds local compiler context")
    with provider._client() as client:
        provider.discover(client)
        Quota(store).reserve_draft(cfg)
        reply = provider._json(
            client,
            "POST",
            OLLAMA + "/api/chat",
            json={
                "model": cfg.model,
                "stream": False,
                "format": Proposal.model_json_schema(),
                "options": {
                    "temperature": 0,
                    "num_ctx": cfg.context_tokens,
                    "num_predict": cfg.output_tokens,
                },
                "messages": [
                    {"role": "system", "content": instruction},
                    {"role": "user", "content": request.objective},
                ],
            },
        )
    if reply.get("model") != cfg.model or reply.get("done") is not True:
        raise ProviderStop("UNKNOWN")
    proposal = Proposal.model_validate_json(reply["message"]["content"])
    fields = {"mode": request.mode or proposal.mode}
    if (
        not request.keyword
        and fields["mode"] == "research_radar"
        and proposal.keyword
        and proposal.keyword.casefold() in request.objective.casefold()
    ):
        fields["keyword"] = proposal.keyword
    draft = compile_request(request.model_copy(update=fields))
    draft["compiler"] = {
        "provider": "ollama",
        "model": cfg.model,
        "input_tokens": reply.get("prompt_eval_count"),
        "output_tokens": reply.get("eval_count"),
        "monetary_cost_microusd": 0,
    }
    return draft
