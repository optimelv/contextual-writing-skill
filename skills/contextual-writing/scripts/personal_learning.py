#!/usr/bin/env python3
"""Maintain an opt-in private writing profile; interpretation stays with the agent."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path


DEFAULT_DIRECTORY = Path.home() / ".config" / "contextual-writing" / "personal-writing"
TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "personal-writing-skill.template.md"
PROFILE_NAME = "SKILL.md"
STATE_NAME = "learning.json"
REQUIRED_SECTIONS = (
    "## Writing preferences",
    "## Context-specific guidance",
    "## Emerging observations",
)


def digest(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def atomic_write(path: Path, content: str) -> None:
    descriptor, temporary = tempfile.mkstemp(prefix=".writing-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


@contextmanager
def locked(directory: Path):
    # OS locks release on process exit, including interrupted writes.
    with (directory / ".lock").open("a+b") as handle:
        if os.name == "nt":
            import msvcrt

            handle.seek(0, os.SEEK_END)
            if handle.tell() == 0:
                handle.write(b"\0")
                handle.flush()
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def read_state(directory: Path) -> dict:
    path = directory / STATE_NAME
    if not path.exists():
        return {"enabled": False}
    state = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(state, dict) or type(state.get("enabled")) is not bool:
        raise ValueError("Invalid learning state; existing files were left unchanged.")
    return state


def status(directory: Path) -> dict:
    state = read_state(directory)
    if not (directory / STATE_NAME).exists():
        return {"enabled": False}
    profile = directory / PROFILE_NAME
    if not profile.is_file():
        raise ValueError("The personal profile is missing; existing files were left unchanged.")
    content = profile.read_text(encoding="utf-8")
    return {"enabled": state["enabled"], "profile": str(profile), "revision": digest(content)}


def enable(directory: Path) -> dict:
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    with locked(directory):
        state_path = directory / STATE_NAME
        profile = directory / PROFILE_NAME
        created = not state_path.exists()
        if created:
            if profile.exists():
                raise ValueError("An unrelated profile already exists; it was not overwritten.")
            atomic_write(profile, TEMPLATE.read_text(encoding="utf-8"))
        else:
            read_state(directory)
            if not profile.is_file():
                raise ValueError("The personal profile is missing; it was not recreated.")
        try:
            atomic_write(state_path, json.dumps({"enabled": True}) + "\n")
        except OSError:
            if created:
                profile.unlink(missing_ok=True)
            raise
        return status(directory)


def disable(directory: Path) -> dict:
    if not (directory / STATE_NAME).exists():
        return {"enabled": False}
    with locked(directory):
        atomic_write(directory / STATE_NAME, json.dumps({"enabled": False}) + "\n")
        return {"enabled": False}


def validate_profile(content: str) -> None:
    if not content.startswith("---\nname: contextual-personal-writing\n"):
        raise ValueError("The profile must retain its personal-writing front matter.")
    if any(section not in content for section in REQUIRED_SECTIONS):
        raise ValueError("The profile must retain its three guidance sections.")


def save_locked(directory: Path, expected_revision: str, content: str) -> dict:
    current = status(directory)
    if not current["enabled"]:
        raise ValueError("Learning is paused or not enabled.")
    if current["revision"] != expected_revision:
        raise ValueError("The profile changed since it was read; reload it before saving.")
    validate_profile(content)
    if digest(content) == expected_revision:
        return current
    profile = directory / PROFILE_NAME
    versions = directory / "versions"
    versions.mkdir(mode=0o700, exist_ok=True)
    previous = versions / f"{expected_revision}.md"
    if previous.exists():
        if digest(previous.read_text(encoding="utf-8")) != expected_revision:
            raise ValueError("A saved revision is invalid; no changes were made.")
    else:
        atomic_write(previous, profile.read_text(encoding="utf-8"))
    atomic_write(profile, content)
    return status(directory)


def save(directory: Path, expected_revision: str, content: str) -> dict:
    if not (directory / STATE_NAME).exists():
        raise ValueError("Learning is not enabled.")
    with locked(directory):
        return save_locked(directory, expected_revision, content)


def history(directory: Path) -> dict:
    current = status(directory)
    versions = directory / "versions"
    revisions = sorted(path.stem for path in versions.glob("*.md")) if versions.exists() else []
    return {"current": current.get("revision"), "revisions": revisions}


def restore(directory: Path, revision: str, expected_revision: str) -> dict:
    if not re.fullmatch(r"[0-9a-f]{64}", revision):
        raise ValueError("Invalid revision.")
    if not (directory / STATE_NAME).exists():
        raise ValueError("Learning is not enabled.")
    with locked(directory):
        path = directory / "versions" / f"{revision}.md"
        content = path.read_text(encoding="utf-8")
        if digest(content) != revision:
            raise ValueError("The saved revision is invalid; no changes were made.")
        return save_locked(directory, expected_revision, content)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=DEFAULT_DIRECTORY)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("status", "enable", "disable", "history"):
        commands.add_parser(name)
    save_parser = commands.add_parser("save")
    save_parser.add_argument("--expected-revision", required=True)
    restore_parser = commands.add_parser("restore")
    restore_parser.add_argument("revision")
    restore_parser.add_argument("--expected-revision", required=True)
    args = parser.parse_args()
    directory = args.directory.expanduser()
    try:
        if args.command == "status":
            result = status(directory)
        elif args.command == "enable":
            result = enable(directory)
        elif args.command == "disable":
            result = disable(directory)
        elif args.command == "history":
            result = history(directory)
        elif args.command == "save":
            result = save(directory, args.expected_revision, sys.stdin.read())
        else:
            result = restore(directory, args.revision, args.expected_revision)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Personal writing learning: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
