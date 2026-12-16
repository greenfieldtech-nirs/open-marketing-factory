#!/usr/bin/env python3
"""Fixed, repeatable steps for the Open Marketing Factory workspace.

Standard library only, so it runs anywhere Python 3.8+ runs.

  campaign.py setup                      create ./marketing/ from templates (never overwrites)
  campaign.py init "<title>"             create a campaign folder, print its id
  campaign.py log <id> <role> "<text>"   append a line to the campaign journal
  campaign.py status <id> <state>        record a state change in the journal
  campaign.py list                       list campaigns and their last journal line

Use --root <dir> to point at a workspace other than the current directory.
"""
import argparse
import datetime as _dt
import re
import shutil
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATES = SKILL_DIR / "templates"
STATES = ["brief", "in-progress", "in-review", "awaiting-approval", "approved", "published", "blocked"]


def now():
    return _dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z").strip()


def slugify(text, limit=40):
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return (slug[:limit].rstrip("-")) or "campaign"


def workspace(root):
    return Path(root).resolve() / "marketing"


def render(src, dst, values):
    text = src.read_text(encoding="utf-8")
    for key, val in values.items():
        text = text.replace("{{" + key + "}}", val)
    dst.write_text(text, encoding="utf-8")


def cmd_setup(args):
    ws = workspace(args.root)
    created, kept = [], []
    pairs = [(TEMPLATES / "factory.md", ws / "factory.md"),
             (TEMPLATES / "connectors.md", ws / "connectors.md")]
    for src in sorted((TEMPLATES / "brand").rglob("*")):
        if src.is_file():
            pairs.append((src, ws / "brand" / src.relative_to(TEMPLATES / "brand")))
    for src, dst in pairs:
        if dst.exists():
            kept.append(dst)
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        created.append(dst)
    (ws / "campaigns").mkdir(parents=True, exist_ok=True)
    for p in created:
        print(f"created  {p.relative_to(ws.parent)}")
    for p in kept:
        print(f"kept     {p.relative_to(ws.parent)} (already exists)")
    print(f"workspace ready: {ws}")


def campaign_dir(root, cid):
    path = workspace(root) / "campaigns" / cid
    if not path.is_dir():
        sys.exit(f"error: campaign '{cid}' not found under {path.parent}")
    return path


def append(path, role, text):
    line = f"- {now()} | {role} | {' '.join(text.split())}\n"
    with path.open("a", encoding="utf-8") as fh:
        fh.write(line)
    return line


def cmd_init(args):
    ws = workspace(args.root)
    if not (ws / "factory.md").exists():
        sys.exit("error: workspace not set up. Run: campaign.py setup")
    date = _dt.date.today().isoformat()
    base = f"{date}-{slugify(args.title)}"
    cid, n = base, 2
    while (ws / "campaigns" / cid).exists():
        cid, n = f"{base}-{n}", n + 1
    cdir = ws / "campaigns" / cid
    (cdir / "deliverables").mkdir(parents=True)
    values = {"title": args.title, "id": cid, "date": date}
    for name in ("brief.md", "plan.md", "journal.md"):
        render(TEMPLATES / "campaign" / name, cdir / name, values)
    append(cdir / "journal.md", "marketing-manager", f"Campaign created: {args.title}")
    print(cid)


def cmd_log(args):
    cdir = campaign_dir(args.root, args.id)
    sys.stdout.write(append(cdir / "journal.md", args.role, args.text))


def cmd_status(args):
    state = args.state.lower()
    if state not in STATES:
        sys.exit(f"error: unknown state '{args.state}'. Use one of: {', '.join(STATES)}")
    cdir = campaign_dir(args.root, args.id)
    sys.stdout.write(append(cdir / "journal.md", "marketing-manager", f"STATE -> {state}"))


def cmd_list(args):
    camps = workspace(args.root) / "campaigns"
    if not camps.is_dir():
        print("no campaigns yet")
        return
    for cdir in sorted(p for p in camps.iterdir() if p.is_dir()):
        journal = cdir / "journal.md"
        last = ""
        if journal.exists():
            lines = [l for l in journal.read_text(encoding="utf-8").splitlines() if l.startswith("- ")]
            last = lines[-1][2:] if lines else ""
        print(f"{cdir.name}\t{last}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".", help="workspace root (default: current directory)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("setup").set_defaults(fn=cmd_setup)
    p = sub.add_parser("init"); p.add_argument("title"); p.set_defaults(fn=cmd_init)
    p = sub.add_parser("log"); p.add_argument("id"); p.add_argument("role"); p.add_argument("text"); p.set_defaults(fn=cmd_log)
    p = sub.add_parser("status"); p.add_argument("id"); p.add_argument("state"); p.set_defaults(fn=cmd_status)
    sub.add_parser("list").set_defaults(fn=cmd_list)
    args = ap.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
