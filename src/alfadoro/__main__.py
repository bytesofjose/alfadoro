import argparse
import sys
from importlib import metadata


def package_version():
    try:
        return metadata.version("alfadoro")
    except metadata.PackageNotFoundError:
        return "0.1.0"


def build_parser():
    parser = argparse.ArgumentParser(prog="alfadoro")
    parser.add_argument("--env", default=None)
    parser.add_argument("--version", action="store_true")
    commands = parser.add_subparsers(dest="command")
    run = commands.add_parser("run")
    run.add_argument("minutes", nargs="?", type=int, default=None)
    run.add_argument("--label", default="")
    run.add_argument("--phase", choices=["focus", "break"], default="focus")
    watch = commands.add_parser("progress")
    watch.add_argument("--log", required=True)
    watch.add_argument("--title", default="")
    done = commands.add_parser("done")
    done.add_argument("--title", default="alfadoro")
    done.add_argument("--message", default="")
    done.add_argument("--timeout", type=int, default=30)
    done.add_argument("--wait", action="store_true")
    return parser


def resolve_minutes(args, config):
    if args.minutes is not None:
        return args.minutes
    if args.phase == "break":
        return config.break_min
    return config.focus_min


def run_timer(args, config):
    minutes = resolve_minutes(args, config)
    if minutes <= 0:
        print("alfadoro: minutes must be positive")
        return 2
    from .tui import EXIT_QUIT, FullscreenTimer

    app = FullscreenTimer(minutes * 60, args.label, args.phase)
    app.run()
    code = app.return_code
    return EXIT_QUIT if code is None else code


def run_done(args):
    from .notify import run_done as run_notify_done

    return run_notify_done(args)


def run_progress(args):
    from .progress import ProgressScreen

    if not args.log:
        print("alfadoro: progress needs --log PATH")
        return 2
    app = ProgressScreen(args.log, args.title)
    app.run()
    code = app.return_code
    return 1 if code is None else code


def main(argv=None):
    from .config import load_config

    parser = build_parser()
    args = parser.parse_args(argv)
    if args.version:
        print(package_version())
        return 0
    config = load_config(env_file=args.env)
    if args.command == "run":
        return run_timer(args, config)
    if args.command == "progress":
        return run_progress(args)
    if args.command == "done":
        return run_done(args)
    parser.print_usage(sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
