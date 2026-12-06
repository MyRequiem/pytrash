# helpmess.py file is part of pytrash
#
# pytrash - implementation of the "trash" for Slackware linux
# Home page: https://github.com/MyRequiem/pytrash
#
# Copyright (c) 2018-2026 Vladimir MyRequiem Astrakhan, Russia
# <mrvladislavovich@gmail.com>
# All rights reserved
# See LICENSE for details.

"""Help messages and CLI usage formatting."""

from __future__ import annotations

from .utils import get_colors

USAGE_TEMPLATE = """Usage: pytrash <param> [param[, param ...]]

    {cyan}-h, --help{reset}
        Print this help message and exit.

    {cyan}-d, --del <path> [path[ path ...]]{reset}
        Move files or directories to the trash (~/.local/share/Trash/).

    {cyan}-f, --find <pattern>{reset}
        Search for files and directories in the trash.

    {cyan}-r, --restore [pattern]{reset}
        List files and directories in the trash for interactive recovery.
        If a pattern is specified, only matching entries are displayed.

    {cyan}-c, --clear{reset}
        Empty the trash permanently.

    {cyan}-s, --size{reset}
        Display the total size of the trash."""


def show_help_mess(error: bool = False) -> None:  # noqa: FBT001, FBT002
    """Display CLI usage instructions or raise an error on invalid flags."""
    colors = get_colors()
    if error:
        error_msg = (
            f"{colors['red']}Invalid arguments.{colors['reset']} "
            f"Run {colors['cyan']}'pytrash --help'{colors['reset']} for help."
        )
        raise ValueError(error_msg)

    print(
        USAGE_TEMPLATE.format(
            cyan=colors["cyan"],
            reset=colors["reset"],
        ),
    )
