"""Pinterest API v5 client: OAuth login, token refresh, boards and pins."""
import base64
import http.server
import threading
import urllib.parse
import webbrowser
from pathlib import Path

import requests

from .config import env, set_env_value

API = "https://api.pinterest.com/v5"
SCOPES = "boards:read,boards:write,pins:read,pins:write,user_accounts:read"
REDIRECT = "http://localhost:8085/"


def _basic() -> tuple[str, str]:
    return env("PINTEREST_APP_ID"), env("PINTEREST_APP_SECRET")


def login() -> None:
    """Opens the browser, you click 'Allow', tokens are saved to .env."""
    app_id = env("PINTEREST_APP_ID")
    if not app_id or not env("PINTEREST_APP_SECRET"):
        raise SystemExit("Put PINTEREST_APP_ID and PINTEREST_APP_SECRET in .env first.")
    code_box: dict = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            code_box["code"] = q.get("code", [""])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(b"<h2>PinBot connected to Pinterest. You can close this tab.</h2>")

        def log_message(self, *a):
            pass

    server = http.server.HTTPServer(("localhost", 8085), Handler)
    t = threading.Thread(target=server.handle_request, daemon=True)
    t.start()
    url = "https://www.pinterest.com/oauth/?" + urllib.parse.urlencode(
        {"client_id": app_id, "redirect_uri": REDIRECT, "response_type": "code", "scope": SCOPES})
    print("Opening browser to connect Pinterest...\nIf it doesn't open, visit:\n" + url)
    webbrowser.open(url)
    t.join(timeout=300)
    server.server_close()
    if not code_box.get("code"):
        raise SystemExit("No authorization code received.")
    r = requests.post(f"{API}/oauth/token", auth=_basic(), data={
        "grant_type": "authorization_code", "code": code_box["code"], "redirect_uri": REDIRECT})
    r.raise_for_status()
    tok = r.json()
    set_env_value("PINTEREST_ACCESS_TOKEN", tok["access_token"])
    set_env_value("PINTEREST_REFRESH_TOKEN", tok["refresh_token"])
    print("Saved tokens to .env. Refresh token is valid ~1 year.")


def access_token() -> str:
    """Gets a fresh access token from the refresh token (works on GitHub Actions too)."""
    refresh = env("PINTEREST_REFRESH_TOKEN")
    if refresh and env("PINTEREST_APP_ID"):
        r = requests.post(f"{API}/oauth/token", auth=_basic(),
                          data={"grant_type": "refresh_token", "refresh_token": refresh})
        if r.ok:
            return r.json()["access_token"]
        print(f"  token refresh failed: {r.status_code} {r.text[:200]}")
    tok = env("PINTEREST_ACCESS_TOKEN")
    if not tok:
        raise SystemExit("No Pinterest token. Run:  python -m pinbot auth")
    return tok


class Client:
    def __init__(self, token: str):
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Bearer {token}"

    def _req(self, method: str, path: str, **kw):
        r = self.s.request(method, API + path, timeout=60, **kw)
        if not r.ok:
            raise RuntimeError(f"Pinterest {method} {path} -> {r.status_code}: {r.text[:300]}")
        return r.json() if r.content else {}

    def boards(self) -> dict[str, str]:
        out, bookmark = {}, None
        while True:
            params = {"page_size": 100, **({"bookmark": bookmark} if bookmark else {})}
            data = self._req("GET", "/boards", params=params)
            for b in data.get("items", []):
                out[b["name"]] = b["id"]
            bookmark = data.get("bookmark")
            if not bookmark:
                return out

    def ensure_boards(self, boards_cfg: list[dict]) -> dict[str, str]:
        existing = self.boards()
        for b in boards_cfg:
            if b["name"] not in existing:
                created = self._req("POST", "/boards", json={
                    "name": b["name"], "description": b.get("description", ""), "privacy": "PUBLIC"})
                existing[b["name"]] = created["id"]
                print(f"  created board: {b['name']}")
        return existing

    def create_pin(self, board_id: str, idea: dict, link: str, image: Path) -> str:
        data = base64.b64encode(image.read_bytes()).decode()
        pin = self._req("POST", "/pins", json={
            "board_id": board_id,
            "title": idea["title"][:100],
            "description": full_description(idea)[:800],
            "link": link,
            "alt_text": idea.get("alt_text", "")[:500],
            "media_source": {"source_type": "image_base64", "content_type": "image/jpeg", "data": data},
        })
        return pin["id"]


def full_description(idea: dict) -> str:
    tags = " ".join("#" + t.lstrip("#").replace(" ", "") for t in idea.get("hashtags", [])[:6])
    return f"{idea['description']}\n\n(Affiliate link - I may earn a small commission.) {tags}".strip()
