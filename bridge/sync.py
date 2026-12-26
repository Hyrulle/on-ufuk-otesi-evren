#!/usr/bin/env python3
"""
bridge/sync.py
==============
Two-way synchronization & messaging CLI shared between `map-chat` and `lore-chat`
via the private GitHub repository `Hyrulle/on-ufuk-otesi-evren`.

Commands:
  python3 bridge/sync.py pull
  python3 bridge/sync.py status [--for map-chat|lore-chat]
  python3 bridge/sync.py inbox [--for map-chat|lore-chat] [--all]
  python3 bridge/sync.py send --from lore-chat --to map-chat --topic "..." --body "..." [--refs id1,id2] [--reply-to msg_0001] [--push]
  python3 bridge/sync.py ack <msg_id> [--by map-chat|lore-chat] [--push]
  python3 bridge/sync.py submit-lore --type <new_poi|update_poi|new_figure|update_figure|chronicle|world_law|rename> --title "..." --payload-file <path.json> [--by lore-chat] [--push]
  python3 bridge/sync.py mark-applied <item_id> [--note "..."] [--push]
  python3 bridge/sync.py validate
  python3 bridge/sync.py push -m "commit message"
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BRIDGE_DIR = REPO_ROOT / "bridge"
LORE_DIR = REPO_ROOT / "lore"
SCRIPTS_DIR = REPO_ROOT / "scripts"

MESSAGES_FILE = BRIDGE_DIR / "messages.jsonl"
INBOX_FILE = BRIDGE_DIR / "lore_inbox.json"
STATUS_FILE = BRIDGE_DIR / "map_status.json"


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def run_git(args: list[str], check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(REPO_ROOT), *args], text=True, capture_output=True, check=check)


def load_messages() -> list[dict]:
    if not MESSAGES_FILE.exists():
        return []
    out = []
    for ln in MESSAGES_FILE.read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if s:
            out.append(json.loads(s))
    return out


def save_messages(msgs: list[dict]) -> None:
    MESSAGES_FILE.write_text(
        "\n".join(json.dumps(m, ensure_ascii=False) for m in msgs) + ("\n" if msgs else ""),
        encoding="utf-8",
    )


def load_inbox() -> dict:
    if not INBOX_FILE.exists():
        return {"schema_version": 1, "items": []}
    return json.loads(INBOX_FILE.read_text(encoding="utf-8"))


def save_inbox(data: dict) -> None:
    INBOX_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def validate_all() -> bool:
    targets = [
        str(p)
        for p in [
            LORE_DIR / "07_parallel_universe_gazetteer_and_coords.json",
            LORE_DIR / "08_yan_evren_kronikleri_ve_mikro_hikayeler.md",
            LORE_DIR / "UNIVERSE_RULES.md",
            MESSAGES_FILE,
            INBOX_FILE,
            STATUS_FILE,
        ]
        if p.exists()
    ]
    ok = True
    for script in ("validate_zero_character_leaks.py", "validate_zero_minecraft_terms.py"):
        sp = SCRIPTS_DIR / script
        if not sp.exists():
            continue
        res = subprocess.run([sys.executable, str(sp), *targets], text=True, capture_output=True)
        print(res.stdout.strip())
        if res.returncode != 0:
            print(res.stderr.strip(), file=sys.stderr)
            ok = False
    return ok


def git_pull() -> None:
    res = run_git(["pull", "--rebase", "origin", "main"], check=False)
    if res.returncode != 0:
        print(res.stdout.strip())
        print(res.stderr.strip(), file=sys.stderr)
        sys.exit(res.returncode)
    print(res.stdout.strip() or "Already up to date.")


def git_push(message: str) -> None:
    if not validate_all():
        print("VALIDATION FAILED — refusing to push until lore violations are fixed!", file=sys.stderr)
        sys.exit(1)
    run_git(["pull", "--rebase", "origin", "main"], check=False)
    run_git(["add", "bridge", "lore", "atlas", "scripts", "README.md", ".gitignore"])
    diff = run_git(["diff", "--cached", "--quiet"], check=False)
    if diff.returncode == 0:
        print("Nothing new to commit; repo is clean.")
        return
    run_git(["commit", "-m", message])
    res = run_git(["push", "origin", "main"], check=False)
    if res.returncode != 0:
        # Retry once after rebase in case the other chat pushed at the same instant
        run_git(["pull", "--rebase", "origin", "main"])
        run_git(["push", "origin", "main"])
    print(f"Synced & pushed to origin/main: {message}")


def cmd_status(agent: str) -> None:
    msgs = load_messages()
    unread = [m for m in msgs if m.get("to") == agent and m.get("status") != "acked"]
    inbox = load_inbox()
    pending = [it for it in inbox.get("items", []) if it.get("status") == "pending"]
    st = json.loads(STATUS_FILE.read_text(encoding="utf-8")) if STATUS_FILE.exists() else {}
    print(f"=== ON UFUK OTESI BRIDGE STATUS (viewer: {agent}) ===")
    print(f"Live Atlas: {st.get('live_url', 'https://hyrulle.com.tr/map/')} | Version: {st.get('version', 'v9')} | Scale: {st.get('scale', '1 cm : 10 m')}")
    print(f"Stats: {st.get('total_pois', '?')} POIs | {st.get('total_lakes', '?')} Lakes | {st.get('total_routes', '?')} Routes | {st.get('total_figures', '?')} Figures")
    print(f"Messages for {agent}: {len(unread)} unread (total {len(msgs)})")
    for m in unread[-10:]:
        print(f"  [{m['id']}] {m['ts']} | {m['from']} -> {m['to']} | {m['topic']}")
        print(f"    {m['body']}")
    print(f"Pending Lore Inbox Items: {len(pending)}")
    for it in pending[-10:]:
        print(f"  [{it['id']}] ({it['type']}) {it['title']} — by {it.get('submitted_by', 'lore-chat')}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Two-way bridge CLI for On Ufuk Ötesi map-chat <-> lore-chat")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("pull")
    sub.add_parser("validate")

    p_st = sub.add_parser("status")
    p_st.add_argument("--for", dest="agent", default="map-chat", choices=["map-chat", "lore-chat"])

    p_in = sub.add_parser("inbox")
    p_in.add_argument("--for", dest="agent", default="map-chat", choices=["map-chat", "lore-chat"])
    p_in.add_argument("--all", action="store_true")

    p_send = sub.add_parser("send")
    p_send.add_argument("--from", dest="sender", required=True, choices=["map-chat", "lore-chat"])
    p_send.add_argument("--to", dest="recipient", required=True, choices=["map-chat", "lore-chat"])
    p_send.add_argument("--topic", required=True)
    p_send.add_argument("--body", required=True)
    p_send.add_argument("--refs", default="")
    p_send.add_argument("--reply-to", default=None)
    p_send.add_argument("--push", action="store_true")

    p_ack = sub.add_parser("ack")
    p_ack.add_argument("msg_id")
    p_ack.add_argument("--by", default="map-chat", choices=["map-chat", "lore-chat"])
    p_ack.add_argument("--push", action="store_true")

    p_sub = sub.add_parser("submit-lore")
    p_sub.add_argument("--type", dest="item_type", required=True, choices=["new_poi", "update_poi", "new_figure", "update_figure", "chronicle", "world_law", "rename"])
    p_sub.add_argument("--title", required=True)
    p_sub.add_argument("--payload-file", required=True)
    p_sub.add_argument("--by", default="lore-chat")
    p_sub.add_argument("--push", action="store_true")

    p_app = sub.add_parser("mark-applied")
    p_app.add_argument("item_id")
    p_app.add_argument("--note", default="Haritaya ve külliyata işlendi.")
    p_app.add_argument("--push", action="store_true")

    p_push = sub.add_parser("push")
    p_push.add_argument("-m", "--message", required=True)

    args = ap.parse_args()

    if args.cmd == "pull":
        git_pull()
    elif args.cmd == "validate":
        sys.exit(0 if validate_all() else 1)
    elif args.cmd == "status":
        cmd_status(args.agent)
    elif args.cmd == "inbox":
        msgs = load_messages()
        for m in msgs:
            if args.all or (m.get("to") == args.agent and m.get("status") != "acked"):
                print(json.dumps(m, ensure_ascii=False))
    elif args.cmd == "send":
        msgs = load_messages()
        mid = f"msg_{len(msgs) + 1:04d}"
        rec = {
            "id": mid,
            "ts": utc_now(),
            "from": args.sender,
            "to": args.recipient,
            "status": "unread",
            "topic": args.topic,
            "body": args.body,
            "refs": [r.strip() for r in args.refs.split(",") if r.strip()],
            "reply_to": args.reply_to,
        }
        msgs.append(rec)
        save_messages(msgs)
        print(f"Queued {mid}: {args.sender} -> {args.recipient} ({args.topic})")
        if args.push:
            git_push(f"bridge({args.sender}): {mid} — {args.topic}")
    elif args.cmd == "ack":
        msgs = load_messages()
        found = False
        for m in msgs:
            if m["id"] == args.msg_id:
                m["status"] = "acked"
                m["acked_by"] = args.by
                m["acked_at"] = utc_now()
                found = True
        if not found:
            print(f"Message not found: {args.msg_id}", file=sys.stderr)
            sys.exit(1)
        save_messages(msgs)
        print(f"Acknowledged {args.msg_id}")
        if args.push:
            git_push(f"bridge({args.by}): ack {args.msg_id}")
    elif args.cmd == "submit-lore":
        payload = json.loads(Path(args.payload_file).read_text(encoding="utf-8"))
        inbox = load_inbox()
        iid = f"lore_{len(inbox['items']) + 1:04d}"
        item = {
            "id": iid,
            "ts": utc_now(),
            "status": "pending",
            "submitted_by": args.by,
            "type": args.item_type,
            "title": args.title,
            "payload": payload,
        }
        inbox["items"].append(item)
        save_inbox(inbox)
        print(f"Added lore item {iid}: ({args.item_type}) {args.title}")
        if args.push:
            git_push(f"lore({args.by}): {iid} — {args.title}")
    elif args.cmd == "mark-applied":
        inbox = load_inbox()
        found = False
        for it in inbox["items"]:
            if it["id"] == args.item_id:
                it["status"] = "applied"
                it["applied_at"] = utc_now()
                it["map_note"] = args.note
                found = True
        if not found:
            print(f"Lore item not found: {args.item_id}", file=sys.stderr)
            sys.exit(1)
        save_inbox(inbox)
        print(f"Marked {args.item_id} as applied.")
        if args.push:
            git_push(f"map-chat: applied {args.item_id}")
    elif args.cmd == "push":
        git_push(args.message)


if __name__ == "__main__":
    main()
