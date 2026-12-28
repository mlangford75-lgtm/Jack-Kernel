# Shared native tools — experimental v1

Jack and Jill share operation semantics and the identical, local-first Python provider source. Neither app requires the other. Jack can run it independently with its existing Python runtime. Jill's core remains a Rust executable; its optional browser provider needs a local Python environment with Playwright installed. No hidden downloads or cloud inference. ICM describes operations, never grants access.

## Operator setup

For screenshots only, install Playwright into the Python environment used by the app, then install its Chromium browser:

    python -m pip install playwright
    python -m playwright install chromium

On Unix use python3 if needed. Jill invokes Python in isolated mode, so use an activated virtual environment or system installation, not a user-site-only install. Provider resolves Playwright Chromium, then PATH-installed Chromium/Chrome/Edge and standard Windows browser installation locations. It never recursively searches the filesystem or asks the model to locate an executable. Browser sandbox failures are reported; never disable the sandbox. Active browser content is not a read-only security boundary, even with a fresh context and HTTP routing restrictions. Run only on explicitly authorized local content under your existing execution policy.

## CLI surface (Jack or any authorized local executor)

    python native_tools.py math divide 1/3 7/8
    python native_tools.py temp /path/to/operator-owned/Temp
    python native_tools.py screenshot --workspace /path/to/workspace --source index.html --output /path/to/Temp/preview.png
    python native_tools.py image-info /path/to/Temp/preview.png
    python native_tools.py recycle-capture /path/to/private/Recycle_Bin /path/to/workspace file.txt
    python native_tools.py recycle-list /path/to/private/Recycle_Bin
    python native_tools.py recycle-restore /path/to/private/Recycle_Bin RECOVERY_ID /path/to/new-file.txt

Return envelope: version, status, result or error. Math is exact rational arithmetic; no executable expressions. Screenshot returns PNG bytes on disk plus dimensions, digest, and readiness conditions; screenshot is evidence of one rendered state, not full UI validation. Image info reads PNG header metadata only. Temp creates an operator-managed directory; it never deletes files. Capture preserves a specific regular file's bytes through an explicit operator action, not interception.

## Recovery contract

Each UUID record contains payload and record.json with original workspace, relative path, SHA-256, size, capture time and coverage. Restore verifies bytes and writes only to a new path (no overwrite); records survive independent of sessions. Partial/unreadable records are unresolved. Existing legacy backups are not automatically migrated. Byte fidelity only; permissions, timestamps, links, directory trees, arbitrary shell mutations, and concurrent/external writers are not qualified. Operator must explicitly choose retention and storage location; keep recovery private and outside repositories. No automatic disposal.

Jill automatically retains original bytes for its native structured workspace write/edit when the content changes, continuing its existing pre-edit backup behavior. Jill's native recovery CLI works without Python, with the app closed: `jill --recycle-list` and `jill --recycle-restore ID NEW_PATH`. Add `--data-dir PATH` for a non-default runtime. Session scratch is separate from recovery, and is deleted with its session. Old session-local .bak files remain unchanged.

Jack's provider is an independent executor-side implementation candidate; automatic pre-execution interception, reconciliation, UATE/ACG discovery/exposure, remote executor routing, and the Recycle Bin launcher toggle remain follow-on work. No changes to Jack cognitive stages, tool authority or main. Only invoke the CLI through an already-authorized execution route. This is not a claim of full Recycle Bin whitepaper coverage.

## Qualification

Python arithmetic and recovery unit tests pass locally; browser capture was attempted, but the installed Playwright package lacked bundled Chromium and the system Chromium launcher had a missing executable, and no sandbox bypass was attempted. Jill Rust and live browser qualification are separate. 
