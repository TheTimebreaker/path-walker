import logging
import shutil
from collections.abc import Generator, Iterable
from enum import StrEnum
from pathlib import Path
from typing import Literal, Protocol

from .everything import iter_filesystem_es
from .oswalk import iter_filesystem_walk


class Walker(StrEnum):
    Everything = "everything-cli"
    oswalk = "os.walk"


class FilesystemFunction(Protocol):
    def __call__(
        self,
        input_dir: Path,
        include_subdirs: bool = True,
        return_type: Literal["files", "directories", "both"] = "files",
        allowed_file_extensions: Iterable[str] | None = None,
    ) -> Generator[Path]: ...


def get_filesystem_function(use: Walker) -> FilesystemFunction:
    if use == Walker.Everything:
        return iter_filesystem_es
    elif use == Walker.oswalk:
        return iter_filesystem_walk
    else:
        raise NotImplementedError


def get_use_var(force: Walker | None = None) -> Walker:
    if force is not None:
        logging.info("Forced to use %s .", force)
        return force

    everything_installed: bool = bool(shutil.which("es") or shutil.which("es.exe"))
    if everything_installed:
        logging.info("Decided to use %s .", Walker.Everything)
        return Walker.Everything
    logging.info("Decided to use %s .", Walker.oswalk)
    return Walker.oswalk


def iter_directories(
    input_dir: Path,
    include_subdirs: bool = True,
    *,
    force: Walker | None = None,
) -> Generator[Path]:
    use = get_use_var(force)
    func = get_filesystem_function(use)
    generator = func(
        input_dir=input_dir,
        include_subdirs=include_subdirs,
        return_type="directories",
    )
    return generator


def iter_files(
    input_dir: Path,
    include_subdirs: bool = True,
    allowed_file_extensions: Iterable[str] | None = None,
    *,
    force: Walker | None = None,
) -> Generator[Path]:
    use = get_use_var(force)
    func = get_filesystem_function(use)
    generator = func(
        input_dir=input_dir,
        include_subdirs=include_subdirs,
        return_type="files",
        allowed_file_extensions=allowed_file_extensions,
    )
    return generator
