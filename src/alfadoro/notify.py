import os
import shutil
import subprocess
from importlib import resources


TITLE_ENV = "ALFADORO_DONE_TITLE"
MESSAGE_ENV = "ALFADORO_DONE_MESSAGE"
TIMEOUT_ENV = "ALFADORO_DONE_TIMEOUT"
OVERLAY_ENV = "ALFADORO_OVERLAY"

EXIT_DELIVERED = 0
EXIT_USAGE = 2


def qml_path():
    return str(resources.files("alfadoro") / "qml" / "done.qml")


def overlay_available(env=None):
    env = os.environ if env is None else env
    if env.get(OVERLAY_ENV) == "0":
        return False
    if env.get(OVERLAY_ENV) == "1":
        return shutil.which("quickshell") is not None
    if shutil.which("quickshell") is None:
        return False
    return "HYPRLAND_INSTANCE_SIGNATURE" in env or "WAYLAND_DISPLAY" in env


def overlay_env(title, message, timeout):
    return {
        TITLE_ENV: title,
        MESSAGE_ENV: message,
        TIMEOUT_ENV: str(timeout),
    }


def run_overlay(title, message, timeout, wait):
    full_env = dict(os.environ)
    full_env.update(overlay_env(title, message, timeout))
    cmd = ["quickshell", "-p", qml_path()]
    if wait:
        completed = subprocess.run(cmd, env=full_env)
        return completed.returncode
    subprocess.Popen(
        cmd,
        env=full_env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    return EXIT_DELIVERED


def run_fallback_notify(title, message, timeout):
    if shutil.which("notify-send") is None:
        print("%s: %s" % (title, message))
        return EXIT_DELIVERED
    cmd = [
        "notify-send",
        "--app-name", "alfadoro",
        "--urgency", "critical",
        title,
        message,
    ]
    if timeout > 0:
        cmd += ["--expire-time", str(timeout * 1000)]
    completed = subprocess.run(cmd)
    return completed.returncode


def run_done(args):
    if args.timeout < 0:
        print("alfadoro: done needs timeout >= 0 (0 stays until dismissed)")
        return EXIT_USAGE
    if overlay_available():
        if args.wait:
            code = run_overlay(args.title, args.message, args.timeout, True)
            if code == 0:
                return EXIT_DELIVERED
        else:
            run_overlay(args.title, args.message, args.timeout, False)
            return EXIT_DELIVERED
    return run_fallback_notify(args.title, args.message, args.timeout)
