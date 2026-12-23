"""Shared helper: run a Mavka file and return (exit status, plain output)."""
import os
import re
import shutil
import subprocess


def find(explicit=None):
    home = os.path.expanduser("~/.mavka/bin/мавка")
    path = explicit or shutil.which("мавка") or (home if os.path.exists(home) else None)
    if not path:
        raise SystemExit("Не знайдено програму «мавка». Вкажіть шлях: --mavka /шлях/до/мавка")
    return os.path.abspath(os.path.expanduser(path))


def run(mavka, name, cwd, timeout=10):
    """Exit status is None on timeout and negative when a signal killed the program."""
    try:
        p = subprocess.run([mavka, name], cwd=cwd, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
        status, raw = p.returncode, p.stdout
    except subprocess.TimeoutExpired:
        return None, "(зациклення)"
    text = re.sub(r"\x1b\[[0-9;]*m", "", raw.decode("utf-8", "replace"))
    return status, "\n".join(line.rstrip() for line in text.strip().split("\n"))
