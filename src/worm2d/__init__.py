"""Python interface for the Worm2D neuromechanical simulator."""

from importlib.metadata import PackageNotFoundError, version

try:
    # Single source of truth: the version in pyproject.toml, via package metadata.
    __version__ = version("worm2d")
except PackageNotFoundError:  # running from a source checkout without installing
    __version__ = "0+unknown"

from .runner import run  # noqa: E402

__all__ = ["__version__", "run"]
