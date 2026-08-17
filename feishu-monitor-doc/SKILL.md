# Feishu Monitor Doc — task progress display strategy

User rule for ALL tasks (established 2026-08-16):

1. **At task start**: create a "monitor doc" in Feishu Drive
   (`AstroHermes/ESO` folder), named `<TaskName> Monitor`.
2. **Every progress/status message** that would otherwise go to chat is
   written into that doc instead.
3. The doc keeps a **rolling window of the 20 most recent messages**,
   newest first, continuously overwritten.
4. **Chat stays quiet**: only (a) questions / clarification requests,
   (b) abort notices, (c) final completion notices are sent to chat.

## How to use

```bash
# copy the generic helper into the task directory (state lives next to it)
cp ~/Works/hermes/eso/skills/feishu-monitor-doc/monitor_doc.py <task_dir>/

# log a progress message (creates the doc on first call)
cd <task_dir>
MONITOR_DOC_TITLE="MyTask Monitor" python3 monitor_doc.py "stage 1 done"
```

Or from Python:

```python
import monitor_doc
monitor_doc.DOC_TITLE = "MyTask Monitor"
monitor_doc.log("worker 3 finished night 2026-02-19")
```

## State files (per task dir)

- `monitor_messages.json` — rolling buffer, max 20 entries, newest first
- `monitor_doc_id.txt`    — cached Feishu document id

## Dependencies

- `feishu_doc_sync.py` (token/api/block helpers) — auto-located in
  `eso/data-reduction/xshooter-mrk1239/`, override with env
  `FEISHU_SYNC_BASE=/path/to/dir`.
- Feishu app credentials in `~/.hermes/.env` (FEISHU_APP_ID/SECRET).

## Notes

- Doc is created once and then updated in place (full rebuild of body).
- User is granted `full_access` on creation; doc moved to
  `AstroHermes/ESO`.
- Existing instance for program 116.28PA.001:
  `eso/data-reduction/116.28PA.001/monitor_doc.py`
  (doc id in `monitor_doc_id.txt`).
