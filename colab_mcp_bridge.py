"""Stdio-to-Streamable-HTTP MCP bridge with OAuth2 auto-refresh for Google Colab.

Connects MCP stdio clients (Antigravity App, Antigravity IDE, agy CLI) to
https://colaboratory.googleapis.com/mcp while transparently managing OAuth 2.0
Bearer tokens and automatic refresh-token renewal.
"""

from __future__ import annotations

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import http.server
import json
import os
import secrets
import socket
import sys
import threading
import time
import urllib.parse
from pathlib import Path
from typing import Any

import httpx

COLAB_MCP_URL = os.environ.get(
    "COLAB_MCP_URL", "https://colaboratory.googleapis.com/mcp"
)
GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
DEFAULT_SCOPES = ["https://www.googleapis.com/auth/colaboratory", "openid", "email"]
DEFAULT_CREDS_PATH = (
    Path.home() / ".gemini" / "config" / "colab_mcp_oauth.json"
)
TOKEN_REFRESH_MARGIN_SECONDS = 120
LOCAL_CALLBACK_PORT = 8765
LOCAL_REDIRECT_URI = f"http://localhost:{LOCAL_CALLBACK_PORT}/callback"


def _creds_path() -> Path:
    env_path = os.environ.get("COLAB_MCP_CREDS_FILE")
    return Path(env_path).expanduser() if env_path else DEFAULT_CREDS_PATH


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")
    os.replace(tmp_path, path)


class OAuthTokenManager:
    """Thread-safe OAuth2 access token provider with automatic refresh."""

    def __init__(self, creds_file: Path, http_client: httpx.Client) -> None:
        self._creds_file = creds_file
        self._http = http_client
        self._lock = threading.Lock()
        self._data: dict[str, Any] = self._load()

    def _load(self) -> dict[str, Any]:
        if not self._creds_file.exists():
            raise FileNotFoundError(
                f"Colab MCP OAuth config not found at {self._creds_file}. "
                "Run with --login first."
            )
        with open(self._creds_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save(self) -> None:
        _atomic_write_json(self._creds_file, self._data)

    def get_access_token(self, failed_token: str | None = None) -> str:
        with self._lock:
            self._data = self._load()
            access_token = self._data.get("access_token")
            expires_at = float(self._data.get("expires_at") or 0)
            now = time.time()

            needs_refresh = (
                not access_token
                or now >= expires_at - TOKEN_REFRESH_MARGIN_SECONDS
                or (failed_token is not None and access_token == failed_token)
            )
            if not needs_refresh:
                return str(access_token)

            refresh_token = self._data.get("refresh_token")
            client_id = self._data.get("client_id")
            client_secret = self._data.get("client_secret")
            if not refresh_token or not client_id or not client_secret:
                raise RuntimeError(
                    "Missing refresh_token, client_id, or client_secret in "
                    f"{self._creds_file}. Re-run with --login."
                )

            resp = self._http.post(
                GOOGLE_TOKEN_URL,
                data={
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "refresh_token": refresh_token,
                    "grant_type": "refresh_token",
                },
                timeout=30.0,
            )
            if resp.status_code != 200:
                raise RuntimeError(
                    f"OAuth token refresh failed (HTTP {resp.status_code}): "
                    f"{resp.text[:300]}"
                )

            token_payload = resp.json()
            new_access_token = token_payload["access_token"]
            expires_in = int(token_payload.get("expires_in", 3600))
            self._data["access_token"] = new_access_token
            self._data["expires_at"] = time.time() + expires_in
            if token_payload.get("refresh_token"):
                self._data["refresh_token"] = token_payload["refresh_token"]
            self._save()
            return str(new_access_token)


class _DualStackHTTPServer(http.server.HTTPServer):
    """Listen on both IPv6 and IPv4 localhost when supported."""

    address_family = socket.AF_INET6

    def server_bind(self) -> None:
        self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        super().server_bind()


def run_login(creds_file: Path, print_url_only: bool = False) -> int:
    if not creds_file.exists():
        print(f"Missing client config at {creds_file}", file=sys.stderr)
        return 1

    with open(creds_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    client_id = data.get("client_id")
    client_secret = data.get("client_secret")
    if not client_id or not client_secret:
        print("client_id and client_secret must be set in creds file.", file=sys.stderr)
        return 1

    redirect_uri = data.get("redirect_uri") or LOCAL_REDIRECT_URI
    scopes = data.get("scopes") or DEFAULT_SCOPES

    verifier = secrets.token_urlsafe(48)
    challenge = (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest())
        .rstrip(b"=")
        .decode()
    )
    state = secrets.token_urlsafe(16)
    auth_url = GOOGLE_AUTH_URL + "?" + urllib.parse.urlencode(
        {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": " ".join(scopes),
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "access_type": "offline",
            "prompt": "consent",
            "state": state,
        }
    )

    if print_url_only:
        print(auth_url)
        return 0

    result: dict[str, str | None] = {"code": None, "error": None, "state": None}

    class CallbackHandler(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path != "/callback":
                self.send_response(404)
                self.end_headers()
                return
            qs = urllib.parse.parse_qs(parsed.query)
            result["code"] = qs.get("code", [None])[0]
            result["error"] = qs.get("error", [None])[0]
            result["state"] = qs.get("state", [None])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            body = (
                "<html><body><h2>Google Colab MCP authentication complete.</h2>"
                "<p>You may close this tab.</p></body></html>"
            ).encode("utf-8")
            self.wfile.write(body)

        def log_message(self, format: str, *args: Any) -> None:
            return

    parsed_redir = urllib.parse.urlparse(redirect_uri)
    port = parsed_redir.port or LOCAL_CALLBACK_PORT
    try:
        server: http.server.HTTPServer = _DualStackHTTPServer(
            ("::", port), CallbackHandler
        )
    except OSError:
        server = http.server.HTTPServer(("127.0.0.1", port), CallbackHandler)

    server.timeout = 240
    print("OPEN_AUTH_URL=" + auth_url, flush=True)

    # Wait until /callback is hit (ignoring favicon/extra requests)
    deadline = time.time() + 240
    while result["code"] is None and result["error"] is None and time.time() < deadline:
        server.handle_request()
    server.server_close()

    if result["error"] or not result["code"]:
        print(f"OAuth login failed: {result['error'] or 'timed out'}", file=sys.stderr)
        return 1
    if result["state"] != state:
        print("OAuth state mismatch.", file=sys.stderr)
        return 1

    resp = httpx.post(
        GOOGLE_TOKEN_URL,
        data={
            "code": result["code"],
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
            "code_verifier": verifier,
        },
        timeout=30.0,
    )
    if resp.status_code != 200:
        print(f"Token exchange failed ({resp.status_code}): {resp.text}", file=sys.stderr)
        return 1

    tok = resp.json()
    data["redirect_uri"] = redirect_uri
    data["scopes"] = scopes
    data["access_token"] = tok["access_token"]
    if tok.get("refresh_token"):
        data["refresh_token"] = tok["refresh_token"]
    data["expires_at"] = time.time() + int(tok.get("expires_in", 3600))
    _atomic_write_json(creds_file, data)
    print(f"Saved OAuth credentials to {creds_file}", flush=True)
    return 0


class ColabMcpBridge:
    """Forwards stdio JSON-RPC 2.0 messages to Google Colab's Streamable HTTP MCP."""

    def __init__(self, creds_file: Path) -> None:
        self._http = httpx.Client(
            timeout=httpx.Timeout(connect=30.0, read=650.0, write=30.0, pool=30.0)
        )
        self._tokens = OAuthTokenManager(creds_file, self._http)
        self._stdout_lock = threading.Lock()
        self._session_lock = threading.Lock()
        self._mcp_session_id: str | None = None
        self._protocol_version: str | None = None

    def close(self) -> None:
        self._http.close()

    def _emit(self, payload: dict[str, Any]) -> None:
        line = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
        with self._stdout_lock:
            sys.stdout.write(line + "\n")
            sys.stdout.flush()

    def _emit_error(
        self, req_id: Any, code: int, message: str, data: Any = None
    ) -> None:
        err: dict[str, Any] = {"code": code, "message": message}
        if data is not None:
            err["data"] = data
        self._emit({"jsonrpc": "2.0", "id": req_id, "error": err})

    def _build_headers(self, access_token: str) -> dict[str, str]:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "Authorization": f"Bearer {access_token}",
        }
        with self._session_lock:
            if self._mcp_session_id:
                headers["Mcp-Session-Id"] = self._mcp_session_id
            if self._protocol_version:
                headers["MCP-Protocol-Version"] = self._protocol_version
        return headers

    def _capture_headers(self, response: httpx.Response) -> None:
        sid = response.headers.get("mcp-session-id")
        if sid:
            with self._session_lock:
                self._mcp_session_id = sid

    def _post_with_auth_retry(
        self, msg: dict[str, Any]
    ) -> tuple[int, dict[str, str], bytes, str | None]:
        """Send JSON-RPC payload with one automatic refresh-and-retry on HTTP 401."""
        token = self._tokens.get_access_token()
        for attempt in range(2):
            headers = self._build_headers(token)
            with self._http.stream(
                "POST", COLAB_MCP_URL, headers=headers, json=msg
            ) as resp:
                self._capture_headers(resp)
                if resp.status_code == 401 and attempt == 0:
                    resp.read()
                    token = self._tokens.get_access_token(failed_token=token)
                    continue
                content_type = resp.headers.get("content-type", "").lower()
                if "text/event-stream" in content_type:
                    return self._handle_sse_stream(resp, msg), dict(resp.headers), b"", content_type
                body = resp.read()
                return resp.status_code, dict(resp.headers), body, content_type
        raise RuntimeError("Unexpected auth retry loop exit")

    def _handle_sse_stream(
        self, resp: httpx.Response, original_msg: dict[str, Any]
    ) -> int:
        req_id = original_msg.get("id")
        is_request = "id" in original_msg and req_id is not None
        sent_terminal = False
        data_lines: list[str] = []

        def flush_event() -> None:
            nonlocal sent_terminal
            if not data_lines:
                return
            raw = "\n".join(data_lines).strip()
            data_lines.clear()
            if not raw or raw == "[DONE]":
                return
            try:
                event_obj = json.loads(raw)
            except json.JSONDecodeError:
                return
            if isinstance(event_obj, dict):
                if is_request and event_obj.get("id") == req_id:
                    self._maybe_record_protocol(original_msg, event_obj)
                    sent_terminal = True
                self._emit(event_obj)

        for line in resp.iter_lines():
            if line == "":
                flush_event()
            elif line.startswith("data:"):
                data_lines.append(line[5:].lstrip())
            elif line.startswith(":"):
                continue

        flush_event()
        if is_request and not sent_terminal:
            self._emit_error(
                req_id, -32603, "SSE stream ended before returning a response."
            )
        return resp.status_code

    def _maybe_record_protocol(
        self, req: dict[str, Any], resp_obj: dict[str, Any]
    ) -> None:
        if req.get("method") == "initialize" and isinstance(resp_obj.get("result"), dict):
            pv = resp_obj["result"].get("protocolVersion")
            if isinstance(pv, str) and pv:
                with self._session_lock:
                    self._protocol_version = pv

    def handle_message(self, raw_line: str) -> None:
        try:
            msg = json.loads(raw_line)
        except json.JSONDecodeError as exc:
            self._emit_error(None, -32700, f"Parse error: {exc}")
            return

        if not isinstance(msg, dict):
            self._emit_error(None, -32600, "Invalid JSON-RPC request object.")
            return

        req_id = msg.get("id")
        is_request = "id" in msg and req_id is not None
        method = msg.get("method", "")

        try:
            status, headers, body, content_type = self._post_with_auth_retry(msg)
        except Exception as exc:
            if is_request:
                self._emit_error(req_id, -32603, f"Bridge request failed: {exc}")
            else:
                print(f"[colab-mcp-bridge] notification error: {exc}", file=sys.stderr)
            return

        if content_type and "text/event-stream" in content_type:
            return

        if not is_request:
            return

        if not body:
            if status in (200, 202, 204):
                self._emit({"jsonrpc": "2.0", "id": req_id, "result": {}})
            else:
                self._emit_error(
                    req_id, -32603, f"Upstream returned empty HTTP {status} response."
                )
            return

        try:
            parsed = json.loads(body.decode("utf-8"))
        except Exception:
            if status == 404:
                self._emit_error(
                    req_id,
                    -32601,
                    f"Method not found on Colab MCP server: {method}",
                )
            else:
                snippet = body.decode("utf-8", errors="replace")[:300]
                self._emit_error(
                    req_id,
                    -32603,
                    f"Upstream HTTP {status} non-JSON response",
                    data=snippet,
                )
            return

        if isinstance(parsed, dict):
            if "id" not in parsed or parsed["id"] is None:
                parsed["id"] = req_id
            self._maybe_record_protocol(msg, parsed)
            self._emit(parsed)
        else:
            self._emit_error(req_id, -32603, "Unexpected JSON payload from upstream.")

    def check_status(self) -> int:
        token = self._tokens.get_access_token()
        headers = self._build_headers(token)
        sub = self._http.post(
            COLAB_MCP_URL,
            headers=headers,
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {"name": "get_subscription", "arguments": {}},
            },
            timeout=30.0,
        )
        specs = self._http.post(
            COLAB_MCP_URL,
            headers=headers,
            json={
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": "list_runtime_specs", "arguments": {}},
            },
            timeout=30.0,
        )
        print("SUBSCRIPTION_HTTP:", sub.status_code, sub.text)
        print("SPECS_HTTP:", specs.status_code)
        if specs.status_code == 200:
            data = specs.json()
            eligible = [
                s["key"]
                for s in data.get("result", {})
                .get("structuredContent", {})
                .get("runtimeSpecs", [])
                if s.get("eligible")
            ]
            print("ELIGIBLE_SPECS:", json.dumps(eligible))
        return 0 if sub.status_code == 200 and specs.status_code == 200 else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Google Colab MCP stdio OAuth bridge")
    parser.add_argument(
        "--login",
        action="store_true",
        help="Run browser OAuth2 login flow and save refresh token.",
    )
    parser.add_argument(
        "--print-auth-url",
        action="store_true",
        help="Print the OAuth2 authorization URL and exit.",
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Verify token refresh and query Colab subscription + eligible specs.",
    )
    args = parser.parse_args()
    creds_file = _creds_path()

    if args.login or args.print_auth_url:
        return run_login(creds_file, print_url_only=args.print_auth_url)

    bridge = ColabMcpBridge(creds_file)
    try:
        if args.status:
            return bridge.check_status()

        sys.stdin.reconfigure(encoding="utf-8")
        sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
        with ThreadPoolExecutor(max_workers=16) as pool:
            for line in sys.stdin:
                stripped = line.strip()
                if not stripped:
                    continue
                pool.submit(bridge.handle_message, stripped)
        return 0
    finally:
        bridge.close()


if __name__ == "__main__":
    raise SystemExit(main())
