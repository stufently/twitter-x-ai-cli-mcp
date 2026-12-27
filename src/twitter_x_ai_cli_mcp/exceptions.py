"""Errors the CLI shows to the user as a message, not as a traceback."""


class XError(Exception):
    """Base class for every error this package raises."""


class XConfigError(XError):
    """The configuration cannot be read or a value is not allowed in it."""


class XValidationError(XError):
    """User input is not a post ID, post URL or username."""
