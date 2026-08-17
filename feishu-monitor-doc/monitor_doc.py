#!/usr/bin/env python3
"""
feishu-monitor-doc — generic rolling "monitor doc" helper.

Display strategy (user rule):
  * At the START of any task, create a monitor doc in Feishu Drive
    (AstroHermes/ESO folder).
  * ALL progress/status messages go into that doc — NOT into chat.
  * The doc keeps only the 20 most recent messages, newest first.
  * Chat output is restricted to: questions/clarifications, abort
    notices, and the final completion notice.

Usage (per task):
  1. Copy or symlink this file into the task directory (it stores its
     state next to itself):
       monitor_messages.json  — rolling message buffer (max 20)
       monitor_doc_id.txt     — cached Feishu doc id (created on first log)
  2. Log progress:
       python3 monitor_doc.py "stage 3 done: 12/15 nights reduced"
     or from Python:
       import monitor_doc; monitor_doc.log("stage 3 done")

Requires: feishu_doc_sync.py (token/api/block helpers) — resolved via
FEISHU_SYNC_BASE env var, or by looking in the known data-reduction
directories under ~/Works/hermes/eso/.
"""
import json
import os
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
MSG_FILE = os.path.join(HERE, "monitor_messages.json")
ID_FILE = os.path.join(HERE, "monitor_doc_id.txt")
MAX_MSGS = 20

# Doc title: override via env MONITOR_DOC_TITLE or argv[2] on CLI.
DOC_TITLE = os.environ.get("MONITOR_DOC_TITLE",
                           os.path.basename(HERE) + " Monitor")


def _import_base():
    """Locate feishu_doc_sync.py (shared Feishu API helpers)."""
    candidates = []
    if os.environ.get("FEISHU_SYNC_BASE"):
        candidates.append(os.environ["FEISHU_SYNC_BASE"])
    home = os.path.expanduser("~")
    candidates += [
        os.path.join(home, "Works/hermes/eso/data-reduction/xshooter-mrk1239"),
        os.path.join(HERE, "..", "xshooter-mrk1239"),
    ]
    for c in candidates:
        if os.path.exists(os.path.join(c, "feishu_doc_sync.py")):
            sys.path.insert(0, os.path.abspath(c))
            import feishu_doc_sync as base  # noqa: E402
            return base
    sys.exit("feishu_doc_sync.py not found; set FEISHU_SYNC_BASE")


def _ensure_doc(base, tok):
    doc_id = open(ID_FILE).read().strip() if os.path.exists(ID_FILE) else ""
    if doc_id:
        meta = base.api("GET", f"/docx/v1/documents/{doc_id}", None, tok)
        if meta.get("data", {}).get("document", {}).get("document_id"):
            return doc_id
    # create
    r = base.api("POST", "/docx/v1/documents",
                 {"title": DOC_TITLE, "folder_token": ""}, tok)
    doc_id = r["data"]["document"]["document_id"]
    # move into AstroHermes/ESO and grant permission
    try:
        root = base.api("GET", "/drive/explorer/v2/root_folder/meta", None, tok)
        root_token = root["data"]["token"]
        astro = base.find_child(tok, root_token, "AstroHermes")
        eso = base.find_child(tok, astro, "ESO") if astro else None
        if eso:
            base.api("POST", f"/drive/v1/files/{doc_id}/move",
                     {"type": "docx", "folder_token": eso}, tok)
        base.api("POST", f"/drive/v1/permissions/{doc_id}/members",
                 {"member_type": "openid", "member_id": base.USER_OPEN_ID,
                  "perm": "full_access"}, tok)
    except Exception as e:
        print(f"folder/share warn: {e}")
    open(ID_FILE, "w").write(doc_id)
    return doc_id


def log(msg, title=None):
    """Append one message (newest first, keep MAX_MSGS) and sync the doc."""
    global DOC_TITLE
    if title:
        DOC_TITLE = title
    msgs = json.load(open(MSG_FILE)) if os.path.exists(MSG_FILE) else []
    msgs.insert(0, {"time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "text": msg})
    msgs = msgs[:MAX_MSGS]
    json.dump(msgs, open(MSG_FILE, "w"), ensure_ascii=False, indent=1)

    base = _import_base()
    tok = base.get_token()
    doc_id = _ensure_doc(base, tok)

    # wipe old children of the page block
    old = base.api("GET",
                   f"/docx/v1/documents/{doc_id}/blocks/{doc_id}/children?page_size=500",
                   None, tok)
    kids = [c["block_id"] for c in old.get("data", {}).get("items", [])
            if c.get("block_id") != doc_id]
    for i in range(0, len(kids), 50):
        base.api("DELETE",
                 f"/docx/v1/documents/{doc_id}/blocks/{doc_id}/children/batch_delete",
                 {"start_index": i, "end_index": i + len(kids[i:i + 50])}, tok)

    blocks = [base.heading(DOC_TITLE, 1),
              base.para(f"实时工作日志（最近 {MAX_MSGS} 条，最新在上）。"
                        "此文档只记录过程消息；聊天窗口只保留提问/中止/完成通知。",
                        bold=True),
              base.divider()]
    for m in msgs:
        blocks.append(base.para(f"[{m['time']}] {m['text']}"))
    for i in range(0, len(blocks), 50):
        base.api("POST",
                 f"/docx/v1/documents/{doc_id}/blocks/{doc_id}/children",
                 {"children": blocks[i:i + 50], "index": -1}, tok)
    url = f"https://bytedance.feishu.cn/docx/{doc_id}"
    print(f"monitor doc: {url}  ({len(msgs)} msgs)")
    return url


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: monitor_doc.py 'message' ['Doc Title']")
        sys.exit(1)
    t = sys.argv[2] if len(sys.argv) > 2 else None
    print(log(" ".join(sys.argv[1:2]), title=t))
