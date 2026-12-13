"""What the running JVM says: R5's hard-coded limits and the Java version."""

import sys
from types import ModuleType

TRANSIT_LAYER = 'com.conveyal.r5.transit.TransitLayer'
STREET_LAYER = 'com.conveyal.r5.streets.StreetLayer'
ENGINE_LIMITS = (
    ('walk_from_last_stop_m', TRANSIT_LAYER, 'WALK_DISTANCE_LIMIT_METERS'),
    ('walk_between_stops_m', TRANSIT_LAYER, 'TRANSFER_DISTANCE_LIMIT_METERS'),
    ('snap_radius_m', STREET_LAYER, 'LINK_RADIUS_METERS'),
)


def _jpype() -> ModuleType | None:
    """Return jpype when a JVM is running in this process, else None."""
    jpype = sys.modules.get('jpype')
    return jpype if jpype is not None and jpype.isJVMStarted() else None


def engine_limits_m() -> dict[str, int] | None:
    """Return R5's distance limits in metres, None without a running JVM."""
    jpype = _jpype()
    if jpype is None:
        return None
    return {
        name: round(getattr(jpype.JClass(owner), field))
        for name, owner, field in ENGINE_LIMITS
    }


def java_version() -> str | None:
    """Return the runtime of the running JVM, None without one."""
    jpype = _jpype()
    if jpype is None:
        return None
    system = jpype.JClass('java.lang.System')
    name = system.getProperty('java.runtime.name')
    return f'{name} {system.getProperty("java.runtime.version")}'
