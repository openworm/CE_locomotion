"""Command-line entry point for Worm2D."""

import argparse
import sys
from importlib.resources import files
from pathlib import Path

from .runner import run_main


def _copy_notebook(argv):
    parser = argparse.ArgumentParser(
        prog="worm2d notebook", description="Copy a notebook and its starter model."
    )
    examples = parser.add_mutually_exclusive_group()
    examples.add_argument(
        "--hello-world",
        action="store_true",
        help="Copy the single-simulation notebook.",
    )
    examples.add_argument(
        "--w2d18-swing",
        action="store_true",
        help="Copy the W2D18 head circuit and salt-sensor optimization example.",
    )
    examples.add_argument(
        "--w2d18-network",
        action="store_true",
        help="Copy the three-stage W2D18 network editing example.",
    )
    examples.add_argument(
        "--w2d21",
        action="store_true",
        help="Copy the W2D21 circuit and muscle-to-body optimization example.",
    )
    parser.add_argument("directory", type=Path, nargs="?", default=Path.cwd())
    args = parser.parse_args(argv)
    directory = args.directory.expanduser()
    notebook = (
        "Worm2D_Hello_World.ipynb"
        if args.hello_world
        else "Worm2D_User_Workspace.ipynb"
    )
    model_name = "w2d18"
    if args.w2d18_swing:
        notebook = "Worm2D_Hello_World_Swing.ipynb"
        model_name = "w2d18_2"
    elif args.w2d18_network:
        notebook = "Worm2D_Hello_World_W2D18_Network.ipynb"
        model_name = "w2d18_2"
    elif args.w2d21:
        notebook = "Worm2D_Hello_World_W2D21.ipynb"
        model_name = "w2d21"
    package = files("worm2d")
    model = package.joinpath("models", model_name)
    model_files = ["worm_data_worm.json"]
    if args.w2d18_swing:
        model_files.append("fitness.dat")
    example_directory = directory / "example_model"
    exports = [
        (package.joinpath("notebooks", notebook), directory / notebook),
        *((model.joinpath(name), example_directory / name) for name in model_files),
    ]
    try:
        for _, destination in exports:
            if destination.exists() or destination.is_symlink():
                raise FileExistsError(f"Refusing to overwrite {destination}")
        if example_directory.is_symlink() or (
            example_directory.exists() and not example_directory.is_dir()
        ):
            raise FileExistsError(f"Cannot use {example_directory} as a directory")
        for source, destination in exports:
            contents = source.read_bytes()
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
