"""Compatibility module; prefer :mod:`worm2d.F2_fig_behavior`."""

try:
    from src.worm2d.F2_fig_behavior import *  # noqa: F401,F403
except ModuleNotFoundError:
    from worm2d.F2_fig_behavior import *  # noqa: F401,F403
