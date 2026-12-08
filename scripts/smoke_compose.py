#!/usr/bin/env python3
"""Disposable Compose smoke: panel login, temporary SSH account, password auth and tunnel."""
from __future__ import annotations

import http.cookiejar
import os
import re
import subprocess
import time
import urllib.parse
import urllib.request
import urllib.error
import socket
import struct

BASE = os.environ.get("SMOKE_PANEL_URL", "http://127.0.0.1:19080")
SSH_PORT = int(os.environ.get("SMOKE_SSH_PORT", "22222"))
USERNAME = "smoke_ci_user"
PASSWORD = "Disposable-CI-Password-934!"
ADMIN = os.environ.get("PANEL_ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ["SMOKE_ADMIN_PASSWORD"]

cookies = http.cookiejar.CookieJar()
client = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookies))

def recv_exact(sock: socket.socket, length: int) -> bytes:
    chunks = bytearray()
    while len(chunks) < length:
        chunk = sock.recv(length - len(chunks))
        if not chunk:
            break
        chunks.extend(chunk)
    return bytes(chunks)

def request(path: str, data: dict[str, str] | None = None) -> tuple[int, str]:
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    req = urllib.request.Request(BASE + path, data=body)
    try:
        with client.open(req, timeout=15) as response:
            return response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")

status, login = request("/login")
assert status == 200 and "name=\"username\"" in login, f"login page failed: {status}"
status, _ = request("/login", {"username": ADMIN, "password": ADMIN_PASSWORD})
assert status in (200, 303), f"admin login failed: HTTP {status}"
status, dashboard = request("/")
assert status == 200 and "Crear cuenta" in dashboard, f"authenticated dashboard failed: HTTP {status}"
csrf_match = re.search(r'name="csrf" value="([^"]+)"', dashboard)
assert csrf_match, "CSRF token missing from dashboard"
csrf = csrf_match.group(1)

status, created = request("/users/create-test", {
    "csrf": csrf,
    "is_test": "1",
    "username": USERNAME,
    "password": PASSWORD,
    "owner_username": ADMIN,
    "limit_gb": "1",
    "test_hours": "2",
    "max_connections": "1",
    "enabled": "1",
    "note": "temporary integration test; deleted with runner",
    "category": "",
})
assert status == 200 and "Prueba creada" in created, f"temporary account creation failed: HTTP {status}"
assert USERNAME in created, "credential response did not include test username"

command = [
    "sshpass", "-e", "ssh", "-p", str(SSH_PORT),
    "-o", "StrictHostKeyChecking=no",
    "-o", "UserKnownHostsFile=/dev/null",
    "-o", "PreferredAuthentications=password",
    "-o", "PubkeyAuthentication=no",
    "-o", "ConnectTimeout=5",
    "-o", "ExitOnForwardFailure=yes",
    "-N", "-D", "127.0.0.1:1080", f"{USERNAME}@127.0.0.1",
]
echo_server = (
    "import socket; s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); "
    "s.bind(('127.0.0.1',18765)); s.listen(1); c,_=s.accept(); data=c.recv(128); "
    "c.sendall(data); c.close(); s.close()"
)
subprocess.run(["docker", "compose", "exec", "-d", "ssh-vpn", "python3", "-c", echo_server], check=True)
env = dict(os.environ, SSHPASS=PASSWORD)
proc = subprocess.Popen(command, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
try:
    deadline = time.time() + 15
    while time.time() < deadline and proc.poll() is None:
        try:
            with socket.create_connection(("127.0.0.1", 1080), timeout=0.25) as tunnel:
                tunnel.settimeout(3)
                tunnel.sendall(bytes([5, 1, 0]))
                response = recv_exact(tunnel, 2)
                assert response == bytes([5, 0]), f"SOCKS5 negotiation failed: {response!r}"
                tunnel.sendall(bytes([5, 1, 0, 1]) + socket.inet_aton("127.0.0.1") + struct.pack("!H", 18765))
                socks_reply = recv_exact(tunnel, 10)
                assert len(socks_reply) == 10 and socks_reply[1] == 0, f"SOCKS5 forwarded-connect failed: {socks_reply!r}"
                tunnel.sendall(b"roundtrip-ok")
                echoed = recv_exact(tunnel, 12)
                assert echoed == b"roundtrip-ok", f"forwarded payload did not round-trip: {echoed!r}"
                print("PASS: panel health, admin login, temporary SSH account, password auth, SOCKS5 negotiation and TCP forwarding payload")
                break
        except OSError:
            time.sleep(0.25)
    else:
        stderr = proc.stderr.read() if proc.stderr else ""
        raise AssertionError(f"SSH authentication/tunnel did not come up; exit={proc.poll()} stderr={stderr[-2000:]}")
finally:
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=5)
