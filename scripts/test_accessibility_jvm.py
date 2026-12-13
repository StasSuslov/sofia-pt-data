"""Guards on what the running JVM says: R5's reach and the Java version."""

import sys
from pathlib import Path
from types import MappingProxyType

import pytest

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parents[1]))

pytest.importorskip('geopandas')

from accessmetrics import jvm, toolversions
from accessmetrics.r5engine import r5py
from test_accessibility_r5 import MIN_JDK, pytestmark  # noqa: F401  # skip rule

LIMITS = MappingProxyType({
    'walk_from_last_stop_m': 2000,
    'walk_between_stops_m': 1000,
    'snap_radius_m': 1600,
})


@pytest.fixture(scope='module', autouse=True)
def started():
    """Start the JVM through r5py."""
    return r5py()


def test_engine_limits_are_pinned():
    """An R5 upgrade that moves a hard-coded reach fails here."""
    assert jvm.engine_limits_m() == dict(LIMITS)


def test_java_version_is_the_running_jvm():
    """The manifest names the JVM r5py started, not the one on the PATH."""
    assert str(MIN_JDK) in jvm.java_version()
    assert toolversions.versions()['java'] == jvm.java_version()
