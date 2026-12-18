# Trading bot dashboard: nightly refresh

Dashboard: "Trading bot", artifact slug `0794ae29-0ac4-486d-b26f-226b92562a07`
(https://claude.ai/artifact/1wJ4mxL2vcbhxD2nQG3hzW). Its page source is `ops/dashboard_page.html`; its data comes from
`ops/dashboard_data.py`, which reads this repo, GitHub's run history and Yahoo closes and writes
`ops/dashboard/<dataset>.json` (git-ignored).

Datasets (each is an attached JSON file): account, equity, trades, jobs, needs, strategies, tested, queue, recs,
checklist. Dataset document `datasets/<name>` points at its file via `source.url` (`/_blob/<id>`).

## Tools
Use whichever artifact tools the session has; they do the same thing:
- **claude-artifacts MCP**: `upload_asset`, `db_get`, `db_write` (ops with `ifVersion`), `delete_asset`.
- **Built-in**: `Artifact` (upload each file as an asset with `asset: true` to the dashboard's url) and `ArtifactData`
  (`get` / `update` / `delete` on documents, with the version from the last read).
Load deferred tools with ToolSearch first. If neither set exists, stop and say so.

## Each refresh
1. `cd /home/user/trading-bot && git checkout main && git pull`.
2. `python3 ops/dashboard_data.py`. If it exits non-zero, upload the files it did write and say which parts failed.
3. Upload all 10 files as assets (slug/url above; name = `<dataset>.json`, path = absolute path of
   `ops/dashboard/<dataset>.json`).
4. For each dataset: read `datasets/<name>` (for its version and old `source.url`), then an `update` of that document: `source.url` = the new `/_blob/<id>`, `updated` = `{"at": <now ISO, Z>, "by":
   "ops/dashboard_data.py"}`, with `ifVersion`. Then delete each old asset id (the 32 characters after
   `/_blob/` in the old url) that no dataset names any more.
5. Never change `files/index.html`, `dash/settings`, `dash/certification` or the dataset titles, and never share
   the dashboard. Never place orders or touch the bot. Don't commit the generated files.
6. End with one line: refreshed datasets, any failures.
