import argparse
import json
import sys
from pathlib import Path

from pydantic import ValidationError

from . import runtime_cli
from .radar import load_case, markdown, run


def main() -> int:
    parser = argparse.ArgumentParser(prog="alter")
    commands = parser.add_subparsers(dest="command", required=True)
    runtime_cli.arguments(commands)
    compiler = commands.add_parser(
        "compile-local", help="propose an inert draft using local Ollama"
    )
    compiler.add_argument("objective")
    compiler.add_argument("--provider-config", type=Path, required=True)
    compiler.add_argument(
        "--state", type=Path, default=Path.home() / ".local/share/alter/state"
    )
    web = commands.add_parser(
        "web", help="start single-owner loopback UI and scheduler"
    )
    web.add_argument(
        "--state", type=Path, default=Path.home() / ".local/share/alter/state"
    )
    web.add_argument("--provider-config", type=Path)
    web.add_argument("--port", type=int, default=8765)
    execute = commands.add_parser("run", help="run an offline research fixture")
    execute.add_argument("--case", type=Path, required=True)
    execute.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "compile-local":
            from .draft import assisted_draft
            from .provider import HostedModel, ProviderStop
            from .store import Store
            from .templates import Request

            store = Store(args.state)
            try:
                store.migrate()
                result = assisted_draft(
                    Request(objective=args.objective),
                    HostedModel.from_file(args.provider_config),
                    store,
                )
                print(json.dumps(result, indent=2))
                return 0
            except ProviderStop as stop:
                print(stop.state, file=sys.stderr)
                return 2
            finally:
                store.engine.dispose()
        if args.command == "web":
            import uvicorn

            from .api import application
            from .provider import HostedModel
            from .store import Store

            provider = (
                HostedModel.from_file(args.provider_config)
                if args.provider_config
                else None
            )
            uvicorn.run(
                application(Store(args.state), provider),
                host="127.0.0.1",
                port=args.port,
                proxy_headers=False,
                access_log=False,
            )
            return 0
        if args.command == "runtime":
            runtime_cli.handle(args)
            return 0
        report = run(load_case(args.case))
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / "report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8"
        )
        (args.out / "report.md").write_text(markdown(report), encoding="utf-8")
    except ValidationError as error:
        fields = [
            "/".join(map(str, e["loc"])) for e in error.errors(include_input=False)
        ]
        print("invalid fields: " + ", ".join(fields), file=sys.stderr)
        return 2
    except (ValueError, OSError) as error:
        print(f"run rejected: {error}", file=sys.stderr)
        return 2
    print(report["status"])
    return 0
