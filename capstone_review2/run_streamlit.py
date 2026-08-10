from __future__ import annotations

import os
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
VENDOR_DIR = PROJECT_ROOT / "vendor"
try:
    from streamlit.web import cli as stcli  # type: ignore
except ModuleNotFoundError:
    if str(VENDOR_DIR) not in sys.path:
        sys.path.append(str(VENDOR_DIR))
    from streamlit.web import cli as stcli  # type: ignore


if __name__ == "__main__":
    os.environ.setdefault("STREAMLIT_SERVER_FILE_WATCHER_TYPE", "none")
    sys.argv = [
        "streamlit",
        "run",
        str(PROJECT_ROOT / "app.py"),
    ]
    raise SystemExit(stcli.main())
