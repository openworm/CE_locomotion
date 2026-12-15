"""Command-line entry point for Worm2D."""

import argparse
import sys
from importlib.resources import files
from pathlib import Path

from .runner import run_main


def _copy_notebook(argv):
    parser = argparse.ArgumentParser(
        prog="worm2d notebook", description="Copy the workspace notebook and example model."
    )
    parser.add_argument("directory", type=Path, nargs="?", default=Path.cwd())
    directory = parser.parse_args(argv).directory.expanduser()
    template = files("worm2d").joinpath("notebooks")
    paths = (
        Path("Worm2D_User_Workspace.ipynb"),
        Path("example_model/worm_data_worm.json"),
    )
    try:
        for path in paths:
            destination = directory / path
            if destination.exists() or destination.is_symlink():
                raise FileExistsError(f"Refusing to overwrite {destination}")
        example_directory = directory / "example_model"
        if example_directory.is_symlink() or (
            example_directory.exists() and not example_directory.is_dir()
        ):
            raise FileExistsError(f"Cannot use {example_directory} as a directory")
        for path in paths:
            contents = template.joinpath(*path.parts).read_bytes()
            destination = directory / path
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("xb") as output:
                output.write(contents)
            print(f"Created {destination}")
    except OSError as exc:
        parser.error(str(exc))


def main():
    if sys.argv[1:2] == ["notebook"]:
        _copy_notebook(sys.argv[2:])
    else:
        run_main()
