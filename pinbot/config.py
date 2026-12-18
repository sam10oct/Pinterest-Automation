"""Loads config.yaml and .env (environment variables override .env)."""
import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "output"
IMAGES = OUTPUT / "images"
DATA = ROOT / "data"
ASSETS = ROOT / "assets"
ENV_FILE = ROOT / ".env"


def load_env() -> None:
    if not ENV_FILE.exists():
        return
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def set_env_value(key: str, value: str) -> None:
    """Write/replace KEY=value in .env (used by the auth command)."""
    lines = ENV_FILE.read_text(encoding="utf-8").splitlines() if ENV_FILE.exists() else []
    for i, line in enumerate(lines):
        if line.split("=", 1)[0].strip() == key:
            lines[i] = f"{key}={value}"
            break
    else:
        lines.append(f"{key}={value}")
    ENV_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.environ[key] = value


def env(key: str, default: str = "") -> str:
    return os.environ.get(key, default).strip()


def load_config() -> dict:
    load_env()
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    for d in (OUTPUT, IMAGES, DATA, ASSETS):
        d.mkdir(parents=True, exist_ok=True)
    return cfg


def load_products() -> list[dict]:
    """Real Amazon products (products.yaml) that pins link to directly. Empty list = search links."""
    f = ROOT / "products.yaml"
    if not f.exists():
        return []
    items = (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("products") or []
    return [i for i in items if i.get("asin") and i.get("name") and i.get("board")]
