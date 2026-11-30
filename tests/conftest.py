# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
os.chdir(ROOT)
os.environ.pop("HAIKX_RUNTIME", None)

import pytest  # noqa: E402

from fakes import install_fake_runtime  # noqa: E402

RUNTIME = install_fake_runtime()


@pytest.fixture
def runtime():
    return RUNTIME
