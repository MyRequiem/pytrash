# checktrashdirs.py file is part of pytrash
#
# pytrash - implementation of the "trash" for Slackware linux
# Home page: https://github.com/MyRequiem/pytrash
#
# Copyright (c) 2018-2026 Vladimir MyRequiem Astrakhan, Russia
# <mrvladislavovich@gmail.com>
# All rights reserved
# See LICENSE for details.

"""Check if trash directories exist and create them if needed."""

from __future__ import annotations

from pathlib import Path

from .utils import get_trash_path


def check_trash_dirs() -> None:
    """Ensure required FreeDesktop trash directories exist."""
    for tpath in get_trash_path():
        Path(tpath).mkdir(parents=True, exist_ok=True)
