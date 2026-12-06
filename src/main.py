# main.py file is part of pytrash
#
# pytrash - implementation of the "trash" for Slackware linux
# Home page: https://github.com
#
# Copyright (c) 2018-2026 Vladimir MyRequiem Astrakhan, Russia
# <mrvladislavovich@gmail.com>
# All rights reserved
# See LICENSE for details.

"""Main CLI logic for pytrash."""

from __future__ import annotations

import errno
import os
import shutil
import socket
import stat
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

from .checktrashdirs import check_trash_dirs
from .helpmess import show_help_mess
from .utils import get_colors, get_full_path, get_trash_path

if TYPE_CHECKING:
    from collections.abc import Callable


class Main:
    """CLI controller for moving, searching, restoring, and clearing trash."""

    def __init__(self) -> None:
        """Initialize CLI arguments, trash paths, and command dispatch."""
        self.args: list[str] = sys.argv[1:]
        raw_paths = get_trash_path()
        self.files_dir: Path = Path(raw_paths[0])
        self.info_dir: Path = Path(raw_paths[1])
        self.colors: dict[str, str] = get_colors()
        self.params: dict[str, Callable[[], None]] = {
            "-h": self.show_help,
            "--help": self.show_help,
            "-d": self.move_to_trash,
            "--del": self.move_to_trash,
            "-f": self.restore,
            "--find": self.restore,
            "-r": self.restore,
            "--restore": self.restore,
            "-c": self.clear,
            "--clear": self.clear,
            "-s": self.get_trash_size,
            "--size": self.get_trash_size,
        }

    def start(self) -> None:
        """Parse arguments and execute the selected action."""
        if not self.args or self.args[0] not in self.params:
            show_help_mess(error=True)
            return

        if self.args[0] not in {"-h", "--help"}:
            check_trash_dirs()

        self.params[self.args[0]]()

    def show_help(self) -> None:
        """Display help message or fail on unexpected extra arguments."""
        if len(self.args) == 1:
            show_help_mess()
        else:
            show_help_mess(error=True)

    def move_to_trash(self) -> None:
        """Move specified files, directories, links, or sockets to trash."""
        if len(self.args) == 1:
            show_help_mess(error=True)
            return

        clrs = self.colors
        for raw_path in self.args[1:]:
            target = Path(get_full_path(raw_path))
            try:
                st = target.lstat()
            except FileNotFoundError:
                print(
                    f"{clrs['red']}File or directory "
                    f"{clrs['cyan']}{target}{clrs['red']} "
                    f"not found.{clrs['reset']}",
                )
                continue
            except OSError as err:
                print(
                    f"{clrs['cyan']}{target}{clrs['reset']}: "
                    f"{clrs['red']}{err.strerror or err}{clrs['reset']}",
                )
                continue

            if target in {
                self.files_dir,
                self.info_dir,
                self.files_dir.parent,
            }:
                print(
                    f"{clrs['red']}Refusing to move trash directory itself: "
                    f"{clrs['cyan']}{target}{clrs['reset']}",
                )
                continue

            if not os.access(target.parent, os.W_OK | os.X_OK):
                print(
                    f"{clrs['cyan']}{target}{clrs['reset']}: "
                    f"{clrs['red']}permission denied!{clrs['reset']}",
                )
                continue

            timestamp = datetime.now().strftime(  # noqa: DTZ005
                "%d:%m:%y:%H:%M:%S.%f",
            )
            new_name = f"{timestamp}__{target.name}"
            dest_file = self.files_dir / new_name
            dest_info = self.info_dir / new_name

            try:
                self._relocate_entry(target, dest_file, st.st_mode)
                dest_info.write_text(f"{target.parent}\n", encoding="utf-8")
            except OSError as err:
                print(
                    f"{clrs['cyan']}{target}{clrs['reset']}: "
                    f"{clrs['red']}{err.strerror or err}{clrs['reset']}",
                )
                continue

            print(
                f"{clrs['cyan']}{target}{clrs['grey']} moved "
                f"to trash{clrs['reset']}",
            )

    def _relocate_entry(self, src: Path, dst: Path, mode: int) -> None:
        """Move any filesystem entry to trash, handling cross-FS specials."""
        try:
            src.rename(dst)
        except OSError as err:
            if err.errno != errno.EXDEV:
                raise

            if stat.S_ISFIFO(mode):
                os.mkfifo(dst, stat.S_IMODE(mode))
                src.unlink()
            elif stat.S_ISSOCK(mode):
                with socket.socket(socket.AF_UNIX) as sock:
                    sock.bind(str(dst))
                dst.chmod(stat.S_IMODE(mode))
                src.unlink()
            elif stat.S_ISCHR(mode) or stat.S_ISBLK(mode):
                dst.touch()
                src.unlink()
            else:
                shutil.move(str(src), str(dst))

    def restore(self) -> None:
        """List, filter, and interactively restore entries from the trash."""
        if len(self.args) > 2:
            show_help_mess(error=True)
            return

        find_only = self.args[0] in {"-f", "--find"}
        if find_only and len(self.args) == 1:
            show_help_mess(error=True)
            return

        clrs = self.colors
        entries = sorted(
            self.files_dir.iterdir(),
            key=lambda p: p.name,
            reverse=True,
        )
        if not entries:
            print(f"{clrs['green']}Trash is empty{clrs['reset']}")
            return

        if len(self.args) > 1:
            pattern = self.args[1]
            entries = [item for item in entries if pattern in item.name]
            if not entries:
                print(
                    f"{clrs['red']}Matches with template "
                    f"{clrs['cyan']}{pattern}{clrs['red']} "
                    f"not found{clrs['reset']}",
                )
                return

        for idx, entry in enumerate(entries, start=1):
            is_dir = not entry.is_symlink() and entry.is_dir()
            color = clrs["yellow"] if is_dir else clrs["cyan"]
            suffix = "/" if is_dir else ""
            print(f" {idx:<5} {color}{entry.name}{suffix}{clrs['reset']}")

        if find_only:
            return

        self._restore_prompt(entries)

    def _restore_prompt(self, entries: list[Path]) -> None:
        """Prompt user to pick a trash item number and restore it."""
        clrs = self.colors
        prompt = (
            f"{clrs['lyellow']}Your choice for restore "
            f"{clrs['grey']}({clrs['lred']}q{clrs['grey']}uit)"
            f"{clrs['reset']}: "
        )

        while True:
            try:
                choice = input(prompt).strip()
            except (EOFError, KeyboardInterrupt):
                print()
                return

            if choice.lower() == "q":
                return

            if not choice.isdigit():
                continue

            index = int(choice)
            if not 1 <= index <= len(entries):
                continue

            selected = entries[index - 1]
            info_file = self.info_dir / selected.name
            if not info_file.is_file():
                print(
                    f"{clrs['red']}Path to restore "
                    f"{clrs['cyan']}{selected.name}{clrs['red']} "
                    f"not found.{clrs['reset']}",
                )
                continue

            lines = info_file.read_text(encoding="utf-8").splitlines()
            if not lines or not lines[0].strip():
                print(
                    f"{clrs['red']}Invalid restore metadata for "
                    f"{clrs['cyan']}{selected.name}{clrs['reset']}",
                )
                continue

            restore_dir = Path(lines[0].strip())
            print(
                f"Restore {clrs['cyan']}{selected.name}{clrs['reset']}\n"
                f"to {clrs['yellow']}{restore_dir}{clrs['reset']} ...",
                end="",
            )

            restore_dir.mkdir(parents=True, exist_ok=True)
            self._relocate_entry(
                selected,
                restore_dir / selected.name,
                selected.lstat().st_mode,
            )

            info_file.unlink()
            print(f" {clrs['lgreen']}Ok{clrs['reset']}")
            return

    def clear(self) -> None:
        """Permanently delete all items in the trash after confirmation."""
        if len(self.args) > 1:
            show_help_mess(error=True)
            return

        clrs = self.colors
        prompt = (
            f"{clrs['red']}All files and directories from "
            f"trash will be deleted{clrs['reset']} [yes/No]: "
        )
        try:
            choice = input(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            print("\nCanceled")
            return

        if choice != "yes":
            print("Canceled")
            return

        trash_root = self.get_global_trash_path()
        if trash_root.exists():
            shutil.rmtree(trash_root)
        check_trash_dirs()
        print(f"{clrs['green']}Trash cleared{clrs['reset']}")

    def get_trash_size(self) -> None:
        """Display total disk usage of the trash directory."""
        if len(self.args) > 1:
            show_help_mess(error=True)
            return

        subprocess.run(
            ["/usr/bin/du", "-sh", str(self.get_global_trash_path())],
            check=False,
        )

    def get_global_trash_path(self) -> Path:
        """Return the base FreeDesktop Trash directory path."""
        return self.files_dir.parent
