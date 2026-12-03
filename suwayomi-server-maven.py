#!/usr/bin/env python3
"""Fetch and verify the Maven inputs for an offline Suwayomi build."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path, PurePosixPath
import re
import subprocess
from typing import NamedTuple
from urllib.parse import urlsplit


class Artifact(NamedTuple):
    digest: str
    url: str
    path: PurePosixPath


def read_lock(lock):
    artifacts = []
    paths = set()
    for number, line in enumerate(lock.read_text(encoding="utf-8").splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        columns = line.split("\t")
        if len(columns) != 3:
            raise ValueError(f"{lock}:{number}: expected three tab-separated fields")
        digest, url, relative = columns
        parts = urlsplit(url)
        path = PurePosixPath(relative)
        if (
            not re.fullmatch(r"[0-9a-f]{64}", digest)
            or parts.scheme != "https"
            or not parts.hostname
            or parts.username is not None
            or parts.query
            or parts.fragment
            or any(character.isspace() for character in url)
            or any(item in ("", ".", "..") for item in relative.split("/"))
            or path in paths
        ):
            raise ValueError(f"{lock}:{number}: invalid or duplicate Maven entry")
        artifacts.append(Artifact(digest, url, path))
        paths.add(path)
    if not artifacts:
        raise ValueError(f"{lock}: empty Maven lock")
    return artifacts


def verify(artifact, filename):
    with filename.open("rb") as content:
        actual = hashlib.file_digest(content, "sha256").hexdigest()
    if actual != artifact.digest:
        raise ValueError(
            f"{artifact.path}: SHA-256 mismatch, expected {artifact.digest}, got {actual}"
        )


def fetch(artifact, directory):
    target = directory / artifact.path
    if target.is_file():
        verify(artifact, target)
        return

    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + ".part")
    try:
        subprocess.run(
            [
                "curl", "--fail", "--location", "--silent", "--show-error",
                "--proto", "=https", "--proto-redir", "=https",
                "--connect-timeout", "15", "--max-time", "180", "--retry", "2",
                "--output", str(partial), "--", artifact.url,
            ],
            check=True,
        )
        verify(artifact, partial)
        partial.replace(target)
    except subprocess.CalledProcessError as error:
        raise ValueError(f"{artifact.path}: download failed from {artifact.url}") from error
    finally:
        partial.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("fetch", "verify"))
    parser.add_argument("lock", type=Path)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        artifacts = read_lock(args.lock)
        if args.command == "fetch":
            with ThreadPoolExecutor(max_workers=8) as pool:
                for _ in pool.map(lambda item: fetch(item, args.directory), artifacts):
                    pass
        else:
            for item in artifacts:
                verify(item, args.directory / item.path)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Verified {len(artifacts)} Maven artifacts.")


if __name__ == "__main__":
    main()
