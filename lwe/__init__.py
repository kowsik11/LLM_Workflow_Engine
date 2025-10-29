"""Top-level package for LWE++ Workflow Engine."""

from importlib.metadata import PackageNotFoundError, version


try:
    __all__ = ["__version__"]
    __version__ = version("lwepp")
except PackageNotFoundError:  # pragma: no cover
    __version__ = "0.0.0"
