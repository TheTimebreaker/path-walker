import logging
import shutil
import subprocess
import sys
from collections.abc import Generator, Iterable
from pathlib import Path
from typing import Literal


def iter_filesystem_es(
    input_dir: Path,
    include_subdirs: bool = True,
    return_type: Literal["files", "directories", "both"] = "files",
    allowed_file_extensions: Iterable[str] | None = None,
    disallowed_file_extensions: Iterable[str] | None = None,
) -> Generator[Path]:
    logging.info(
        "Using 'Everything search' to iter elements from %s (%s).",
        input_dir,
        "including subdirectories" if include_subdirs else "without subdirectories",
    )

    cli = shutil.which("es") or shutil.which("es.exe")
    if not cli:
        raise RuntimeError

    # fmt: off
    cmd: list[str] = [
        cli,
        "-cp", "65001",  # Force UTF-8 output
        "-full-path",
        "-path", str(input_dir),
        "-s",  # Path-based sorting, to prevent stuff like subdir appearing before the parent
    ]
    # fmt: on
    if not include_subdirs:
        input_depth = len(input_dir.parents)
        cmd.append(f"depth:{input_depth+1}")
    if allowed_file_extensions:
        cmd.append(f"ext:{';'.join(allowed_file_extensions)}")
    if disallowed_file_extensions:
        cmd.append(f"!ext:{';'.join(disallowed_file_extensions)}")
    if return_type == "directories":
        cmd.append("/ad")
    elif return_type == "files":
        cmd.append("/a-d")

    with subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    ) as proc:
        if not proc.stdout:
            sys.exit(1)
        for line in proc.stdout:
            file_path_str = line.rstrip("\r\n")
            if not file_path_str:
                continue

            yield Path(file_path_str)

        if proc.wait() != 0:
            raise RuntimeError(f"Everything exited with code {proc.returncode}")
