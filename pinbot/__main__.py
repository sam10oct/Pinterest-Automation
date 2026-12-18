"""PinBot command line.

  python -m pinbot test           make 3 sample pins (nothing is posted)
  python -m pinbot csv            make a month of pins + Pinterest bulk-upload CSV
  python -m pinbot auth           connect your Pinterest account (api mode)
  python -m pinbot boards         create the boards from config.yaml (api mode)
  python -m pinbot post [N]       generate and post N pins now (api mode, default 1)
"""
import csv
import random
import sys
import time
import urllib.parse
from datetime import datetime, timedelta, timezone

from . import history, ideas, images, pinterest
from .config import OUTPUT, env, load_config


def programs(cfg: dict) -> list[dict]:
    return [p for p in cfg.get("affiliates", []) if p.get("enabled")]


def require_programs(cfg: dict) -> None:
    if not programs(cfg):
        raise SystemExit("No affiliate program is enabled. In config.yaml set enabled: true for at least "
                         "one program under 'affiliates:' (see README Step 4).")
    if any("{tag}" in p["link"] for p in programs(cfg)) and not env("AMAZON_TAG"):
        raise SystemExit("Amazon is enabled but AMAZON_TAG is empty - pins would earn nothing. "
                         "Add it to .env (and GitHub Secrets), or set amazon enabled: false.")


def affiliate_link(cfg: dict, idea: dict, pin_id: str = "") -> str:
    """Builds the affiliate link for a pin; pins are spread across enabled programs.

    A pin about one product from products.yaml (idea["asin"]) links straight to that
    product page; otherwise it links to a store search for idea["product_search"].
    pin_id makes every link unique: Pinterest rejects bulk-upload rows whose link
    was already used ("Duplicate Pin link"). Amazon ignores the extra parameter.
    """
    active = programs(cfg)
    if not active:
        return "(no affiliate program enabled yet)"
    direct = [p for p in active if p.get("product_link")] if idea.get("asin") else []
    if direct:
        p = random.choice(direct)
        link = p["product_link"].format(asin=idea["asin"], tag=env("AMAZON_TAG"))
    else:
        p = random.choice(active)
        q = urllib.parse.quote_plus(idea["product_search"])
        dest = p.get("search_url", "").format(query=q)
        link = p["link"].format(query=q, url=urllib.parse.quote(dest, safe=""), tag=env("AMAZON_TAG"))
    if pin_id:
        link += ("&" if "?" in link else "?") + "pin=" + urllib.parse.quote(pin_id)
    return link


def pin_id_of(image_name: str) -> str:
    """'20261128-091426-001-some-title.jpg' -> '20261128091426001' (unique per pin)."""
    return "".join(image_name.split("-")[:3])


def build(cfg: dict, n: int, hist: list[dict]) -> list[tuple[dict, str]]:
    print(f"Generating {n} pin ideas...")
    batch = ideas.generate(cfg, n, history.recent_titles(hist), history.asin_counts(hist))
    out = []
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for i, idea in enumerate(batch, 1):
        name = f"{stamp}-{i:03d}-{images.slugify(idea['title'])}.jpg"
        path = images.make_pin(idea, cfg, name)
        print(f"  [{i}/{len(batch)}] {idea['title']}")
        out.append((idea, path.name))
    return out


def cmd_test(cfg: dict) -> None:
    for idea, name in build(cfg, 3, history.load()):
        print(f"\n{name}\n  board: {idea['board']}\n  link: {affiliate_link(cfg, idea)}")
    print(f"\nOpen the folder {OUTPUT / 'images'} to see the pins.")


def cmd_csv(cfg: dict) -> None:
    require_programs(cfg)
    base = cfg.get("image_base_url", "").rstrip("/")
    if not base and env("GITHUB_REPOSITORY"):  # running on GitHub Actions: images are public in the repo
        base = f"https://raw.githubusercontent.com/{env('GITHUB_REPOSITORY')}/main/output/images"
    if not base:
        print("WARNING: image_base_url is empty in config.yaml - Pinterest needs public image URLs.\n"
              "         See README step 7. Images are still created.\n")
    per_day, days = int(cfg["pins_per_day"]), int(cfg["csv_days"])
    hours = sorted(cfg["posting_hours_utc"])
    hist = history.load()

    # Delete images of pins posted more than 7 days ago (Pinterest keeps its own copy).
    old = datetime.now(timezone.utc) - timedelta(days=7)
    for h in hist:
        if h.get("publish_at") and datetime.fromisoformat(h["publish_at"]).replace(tzinfo=timezone.utc) < old:
            (OUTPUT / "images" / h["image"]).unlink(missing_ok=True)

    # Pinterest allows at most 100 scheduled pins: only fill the free room,
    # and start the day after the last pin that is already scheduled.
    now = datetime.now(timezone.utc)
    pending = [datetime.fromisoformat(h["publish_at"]).replace(tzinfo=timezone.utc)
               for h in hist if h.get("publish_at")]
    pending = [d for d in pending if d > now]
    room = int(cfg.get("max_scheduled", 95)) - len(pending)
    n = min(per_day * days, room)
    if n <= 0:
        print(f"Nothing to do: {len(pending)} pins are still scheduled (limit {cfg.get('max_scheduled', 95)}).")
        return
    start = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    if pending:
        start = max(start, (max(pending) + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0))
    print(f"{len(pending)} pins still scheduled -> making {n} new pins starting {start:%Y-%m-%d}.")
    made = build(cfg, n, hist)

    rows, chunk = [], 0
    for idx, (idea, name) in enumerate(made):
        day, slot = divmod(idx, per_day)
        hour = hours[slot % len(hours)]
        when = start.replace(hour=hour) + timedelta(days=day, minutes=random.randint(0, 50))
        rows.append({
            "Title": idea["title"][:100],
            "Media URL": f"{base}/{name}" if base else name,
            "Pinterest board": idea["board"],
            "Thumbnail": "",
            "Description": pinterest.full_description(idea)[:500],
            "Link": affiliate_link(cfg, idea, pin_id_of(name)),
            "Publish date": when.strftime("%Y-%m-%dT%H:%M:%S"),
            "Keywords": ", ".join(idea.get("keywords", [])[:10]),
        })
        history.add(hist, idea, name, publish_at=rows[-1]["Publish date"])
    history.save(hist)

    # Pinterest accepts max 200 rows per file
    files = []
    for chunk_start in range(0, len(rows), 200):
        chunk += 1
        f = OUTPUT / f"pinterest_bulk_upload_{datetime.now():%Y%m%d}_{chunk}.csv"
        with f.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows[chunk_start:chunk_start + 200])
        files.append(f)
    print(f"\nDone: {len(rows)} pins scheduled from {start:%Y-%m-%d}.")
    for f in files:
        print(f"  Upload this file at pinterest.com/settings/bulk-create-pins/ : {f}")


def cmd_post(cfg: dict, n: int) -> None:
    require_programs(cfg)
    hist = history.load()
    client = pinterest.Client(pinterest.access_token())
    board_ids = client.ensure_boards(cfg["boards"])
    for idea, name in build(cfg, n, hist):
        pin_id = client.create_pin(board_ids[idea["board"]], idea,
                                   affiliate_link(cfg, idea, pin_id_of(name)),
                                   images.IMAGES / name)
        print(f"  posted pin {pin_id}")
        history.add(hist, idea, name, pin_id=pin_id)
        history.save(hist)
        if n > 1:
            time.sleep(random.randint(60, 180))  # look human


def main() -> None:
    args = sys.argv[1:] or ["help"]
    cfg = load_config()
    cmd = args[0]
    if cmd == "test":
        cmd_test(cfg)
    elif cmd == "csv":
        cmd_csv(cfg)
    elif cmd == "auth":
        pinterest.login()
    elif cmd == "boards":
        pinterest.Client(pinterest.access_token()).ensure_boards(cfg["boards"])
        print("Boards ready.")
    elif cmd == "post":
        if "--jitter" in args:  # random delay so posts don't happen at exact times
            time.sleep(random.randint(0, 1500))
        nums = [a for a in args[1:] if a.isdigit()]
        cmd_post(cfg, int(nums[0]) if nums else 1)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
