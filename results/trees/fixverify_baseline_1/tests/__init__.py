import os
import pathlib

# Experiment bookkeeping: count test runs (outside the work tree, in .git/).
_log = pathlib.Path(__file__).resolve().parent.parent / ".git" / "test_runs"
if _log.parent.exists():
    with open(_log, "a") as _f:
        _f.write(f"hook={int(bool(os.environ.get('AMF_HOOK')))}\n")
