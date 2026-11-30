"""Local operator commands. Explicit activation binds a reviewed version."""

import json
import time
from pathlib import Path

from .radar import load_case, markdown


def arguments(commands):
    runtime = commands.add_parser("runtime", help="durable local fixture runner")
    runtime.add_argument(
        "--state", type=Path, default=Path.home() / ".local/share/alter/state"
    )
    ops = runtime.add_subparsers(dest="op", required=True)
    for name in (
        "init",
        "draft",
        "revise",
        "activate",
        "run",
        "pause",
        "cancel",
        "show",
        "tick",
        "work",
        "serve",
    ):
        sub = ops.add_parser(name)
        if name in {"draft", "revise"}:
            sub.add_argument("--case", type=Path, required=True)
        if name in {"revise", "activate", "run", "pause", "cancel", "show"}:
            sub.add_argument("id")
        if name == "activate":
            sub.add_argument("--version", required=True, type=int)
            sub.add_argument("--allow-public-feed", action="store_true")
            sub.add_argument(
                "--allow-model",
                help="approve transfer of material public titles to this model",
            )
        if name in {"work", "serve"}:
            sub.add_argument(
                "--provider-config",
                type=Path,
                help="operator-approved model, rates and daily cap",
            )
        if name == "run":
            sub.add_argument("--key", required=True)
        if name == "show":
            sub.add_argument("--markdown", action="store_true")


def handle(args):
    from .store import Store
    from .worker import Worker

    store = Store(args.state)
    try:
        if args.op == "init":
            store.migrate()
        elif args.op == "draft":
            print(store.create(load_case(args.case)))
        elif args.op == "revise":
            print(store.revise(args.id, load_case(args.case)))
        elif args.op == "activate":
            store.activate(
                args.id,
                args.version,
                allow_public_feed=args.allow_public_feed,
                allow_model=args.allow_model,
            )
        elif args.op == "run":
            print(store.enqueue(args.id, args.key))
        elif args.op == "pause":
            store.pause(args.id)
        elif args.op == "cancel":
            store.cancel(args.id)
        elif args.op == "show":
            state = store.inspect(args.id)
            if args.markdown and state["report"]:
                print(markdown(state["report"]))
            else:
                print(json.dumps(state, indent=2))
        elif args.op == "tick":
            print(json.dumps(store.tick()))
        else:
            from .provider import HostedModel

            provider = (
                HostedModel.from_file(args.provider_config)
                if args.provider_config
                else None
            )
            worker = Worker(store, provider=provider)
            if args.op == "work":
                worker.drain()
                return
            while True:
                store.tick()
                worker.drain()
                time.sleep(1)
    finally:
        store.engine.dispose()
