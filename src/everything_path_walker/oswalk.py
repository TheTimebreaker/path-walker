import logging
import os
from collections.abc import Generator, Iterable
from pathlib import Path
from typing import Literal


def iter_filesystem_walk(
    input_dir: Path,
    include_subdirs: bool = True,
    return_type: Literal["files", "directories", "both"] = "files",
    allowed_file_extensions: Iterable[str] | None = None,
    disallowed_file_extensions: Iterable[str] | None = None,
) -> Generator[Path]:
    logging.info(
        "Using 'os.walk' to iter elements from %s (%s).",
        input_dir,
        "including subdirectories" if include_subdirs else "without subdirectories",
    )
    if include_subdirs:
        # As much as I dislike os for this, it is about 10 times faster compared to Path().rglob("*")
        for root, dirs, files in os.walk(input_dir):
            if return_type in ("files", "both"):
                for file in files:
                    p = Path(root) / file
                    passed_allowed = allowed_file_extensions is None or p.suffix in allowed_file_extensions
                    passed_disallowed = disallowed_file_extensions is None or p.suffix not in disallowed_file_extensions
                    if passed_allowed and passed_disallowed:
                        yield p
            if return_type in ("directories", "both"):
                for dir in dirs:
                    yield Path(root) / dir
    else:
        for p in input_dir.iterdir():
            if return_type in ("files", "both") and p.is_file():
                passed_allowed = allowed_file_extensions is None or p.suffix in allowed_file_extensions
                passed_disallowed = disallowed_file_extensions is None or p.suffix not in disallowed_file_extensions
                if passed_allowed and passed_disallowed:
                    yield p
            if return_type in ("directories", "both") and p.is_dir():
                yield p
