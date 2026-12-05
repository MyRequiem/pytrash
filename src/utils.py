# utils.py file is part of pytrash
#
# pytrash - implementation of the "trash" for Slackware linux
# Home page: https://github.com/MyRequiem/pytrash
#
# Copyright (c) 2018-2026 Vladimir MyRequiem Astrakhan, Russia
# <mrvladislavovich@gmail.com>
# All rights reserved
# See LICENSE for details.

"""Shared utility functions for paths, formatting, and terminal colors."""

from __future__ import annotations

import os
from pathlib import Path


def get_full_path(file_path: str) -> str:
    """Expand user directory and return an absolute normalized path string."""
    cleaned = file_path.rstrip("/") or "/"
    return os.path.abspath(Path(cleaned).expanduser())  # noqa: PTH100


def get_trash_path() -> list[str]:
    """Return absolute paths to FreeDesktop Trash 'files' and 'info' dirs."""
    xdg_data = os.environ.get("XDG_DATA_HOME")
    base_trash = (
        Path(xdg_data).expanduser() / "Trash"
        if xdg_data
        else Path.home() / ".local" / "share" / "Trash"
    )
    return [str(base_trash / "files"), str(base_trash / "info")]


def get_indent(width1: int, width2: int) -> str:
    """Return space padding for aligned terminal output."""
    return " " * max(0, width2 - width1)


def get_colors() -> dict[str, str]:
    """Return ANSI terminal color escape codes."""
    return {
        "red": "\x1b[0;31m",
        "lred": "\x1b[1;31m",
        "green": "\x1b[0;32m",
        "lgreen": "\x1b[1;32m",
        "yellow": "\x1b[0;33m",
        "lyellow": "\x1b[1;33m",
        "cyan": "\x1b[0;36m",
        "grey": "\x1b[38;5;247m",
        "reset": "\x1b[0m",
    }
