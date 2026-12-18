"""
background.py: start a server, use it, stop it. One command, one terminal.

Several modules need an HTTP server running while a client talks to it. Doing
that by hand means two terminals and remembering to stop things. This helper
does it inside one script:

    from shared.background import background

    with background(["python", "d_mcp_server/server.py"], port=8000, name="files"):
        ...  # the server is up here; talk to it
    # here it has been stopped

The server's own output goes to out/logs/<name>.log, so you can read it after.
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "out" / "logs"


def port_is_open(port: int, host: str = "127.0.0.1") -> bool:
    with socket.socket() as s:
        s.settimeout(0.2)
        return s.connect_ex((host, port)) == 0


@contextmanager
def background(cmd: list[str], port: int, name: str, env: dict | None = None,
               timeout: float = 20.0):
    """Run `cmd` in the background until the `with` block ends.

    Waits until something is listening on `port`, so the server is ready before
    your code sends anything. `cmd[0] == "python"` means this project's Python.
    """
    if port_is_open(port):
        raise RuntimeError(f"Port {port} is already in use. Stop whatever is running there.")
    if cmd[0] == "python":
        cmd = [sys.executable, *cmd[1:]]
    LOGS.mkdir(parents=True, exist_ok=True)
    log_path = LOGS / f"{name}.log"
    log = log_path.open("w")
    proc = subprocess.Popen(cmd, cwd=ROOT, env={**os.environ, **(env or {})},
                            stdout=log, stderr=subprocess.STDOUT)
    try:
        deadline = time.monotonic() + timeout
        while not port_is_open(port):
            if proc.poll() is not None:
                raise RuntimeError(f"{name} exited at startup. See {log_path}")
            if time.monotonic() > deadline:
                raise RuntimeError(f"{name} did not open port {port} in {timeout}s. See {log_path}")
            time.sleep(0.1)
        yield proc
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        log.close()
