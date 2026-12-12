"""The one exception a run uses to say it must not go on."""


class AccessibilityStop(Exception):  # noqa: N818  # a stop is a decision
    """The run must not go on; the message says why."""
