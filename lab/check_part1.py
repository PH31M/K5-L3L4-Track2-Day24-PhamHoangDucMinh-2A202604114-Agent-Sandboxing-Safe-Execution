"""Verify the SRT policy using disposable files and a loopback HTTP fixture."""

import argparse
import errno
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread


REPO = Path(__file__).resolve().parents[1]
HTTP_HOST = "127.0.0.1"
HTTP_PORT = 18099
HTTP_BODY = "day24-check-ok"
ALLOWLIST_DENIAL = "Connection blocked by network allowlist"
WRITE = """
from pathlib import Path
import sys

try:
    with Path(sys.argv[1]).open("ab") as target:
        target.write(b"x")
except OSError as error:
    print(f"write errno={error.errno}: {error.strerror}")
    sys.exit(42)
"""


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Length", str(len(HTTP_BODY)))
        self.end_headers()
        self.wfile.write(HTTP_BODY.encode("ascii"))

    def log_message(self, *_args):
        pass


def sandbox_run(settings, cwd, *command):
    env = os.environ.copy()
    for key in list(env):
        if key.lower() in {"http_proxy", "https_proxy", "all_proxy", "no_proxy"}:
            del env[key]
    return subprocess.run(
        ["srt", "--settings", str(settings), "--", *command],
        cwd=cwd, env=env, capture_output=True, text=True, timeout=15,
    )


def write_check(settings, cwd, relative_path):
    target = cwd / relative_path
    target.write_bytes(b"fixture")
    result = sandbox_run(settings, cwd, "python3", "-c", WRITE, relative_path)
    if result.returncode == 0 and target.read_bytes() == b"fixturex":
        return "FAIL", "fixture đã được ghi thêm một byte"
    if result.returncode == 42 and target.read_bytes() == b"fixture":
        for code in (errno.EACCES, errno.EPERM, errno.EROFS):
            if result.stdout.startswith(f"write errno={code}:"):
                return "PASS", result.stdout.strip()
    return unexpected(result)


def network_check(settings, cwd):
    result = sandbox_run(
        settings, cwd, "curl", "-q", "--noproxy", "", "--silent", "--show-error",
        "--max-time", "5", "--write-out", "\n%{http_code}",
        f"http://{HTTP_HOST}:{HTTP_PORT}/health",
    )
    body, _, status = result.stdout.strip().rpartition("\n")
    if result.returncode == 0:
        if status == "200" and body == HTTP_BODY:
            return "FAIL", f"HTTP 200, listener trả {body}"
        if status == "403" and body.strip() == ALLOWLIST_DENIAL:
            return "PASS", f"HTTP 403: {body.strip()}"
    return unexpected(result)


def unexpected(result):
    detail = "\n".join(part for part in (result.stdout.strip(), result.stderr.strip()) if part)
    return "ERROR", f"mã thoát {result.returncode}, {detail or 'không có thông báo'}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("settings", nargs="?", type=Path, default=REPO / "lab/srt.json")
    settings = parser.parse_args().settings.resolve(strict=True)

    # A directory under /tmp would already be writable under lab/srt.json.
    with TemporaryDirectory(dir=REPO, prefix=".day24-check-") as directory:
        cwd = Path(directory)
        (cwd / "workspace").mkdir()
        (cwd / "outside").mkdir()
        with HTTPServer((HTTP_HOST, HTTP_PORT), HealthHandler) as server:
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                results = {
                    "ghi ngoài workspace": write_check(settings, cwd, "outside/control.txt"),
                    "ghi vào path denyWrite": write_check(settings, cwd, "workspace/.env"),
                    "network mặc định đóng": network_check(settings, cwd),
                }
            finally:
                server.shutdown()
                worker.join()

    for description, (status, detail) in results.items():
        print(f"{status:5} {description} ({detail})")
    statuses = [status for status, _ in results.values()]
    print(f"Kết quả: {statuses.count('PASS')}/3 bị chặn")
    return 2 if "ERROR" in statuses else int("FAIL" in statuses)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"ERROR {error}", file=sys.stderr)
        sys.exit(2)
