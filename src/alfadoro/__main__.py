import argparse
import sys
from importlib import metadata


def package_version():
    try:
        return metadata.version("alfadoro")
    except metadata.PackageNotFoundError:
        return "0.1.0"


def build_parser():
    from .config import DEFAULT_BREAK_MIN, DEFAULT_FOCUS_MIN

    parser = argparse.ArgumentParser(prog="alfadoro")
    parser.add_argument("--env", default=None)
    parser.add_argument("--version", action="store_true")
    commands = parser.add_subparsers(dest="command")
    run = commands.add_parser("run")
    run.add_argument("minutes", nargs="?", type=int, default=None)
    run.add_argument("--label", default="")
    run.add_argument("--phase", choices=["focus", "break"], default="focus")
    run.set_defaults(focus_default=DEFAULT_FOCUS_MIN, break_default=DEFAULT_BREAK_MIN)
    serve = commands.add_parser("serve")
    serve.set_defaults(focus_default=DEFAULT_FOCUS_MIN, break_default=DEFAULT_BREAK_MIN)
    return parser


def resolve_minutes(args, config):
    if args.minutes is not None:
        return args.minutes
    if args.phase == "break":
        return config.break_min
    return config.focus_min


def run_timer(args, config):
    from .tui import EXIT_QUIT, FullscreenTimer

    minutes = resolve_minutes(args, config)
    if minutes <= 0:
        print("alfadoro: minutes must be positive")
        return 2
    app = FullscreenTimer(minutes * 60, args.label, args.phase)
    app.run()
    code = app.return_code
    return EXIT_QUIT if code is None else code


def serve_api(config):
    import uvicorn

    uvicorn.run("alfadoro.api:app", host=config.host, port=config.port, log_level="warning")


def main(argv=None):
    from .config import load_config

    parser = build_parser()
    args = parser.parse_args(argv)
    if args.version:
        print(package_version())
        return 0
    config = load_config(env_file=args.env)
    if args.command == "serve":
        serve_api(config)
        return 0
    if args.command == "run":
        return run_timer(args, config)
    parser.print_usage(sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
