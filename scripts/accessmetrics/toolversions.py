"""Where the code and the tools that produced a run came from."""

import os
import subprocess  # noqa: S404  # fixed argument list, no shell
import sys
from importlib.metadata import version
from pathlib import Path

from accessmetrics import jvm

UNKNOWN = 'unknown'
REPO_ROOT = Path(__file__).resolve().parents[2]
CODE_PATHS = ('scripts', 'cityprofile', 'cities', 'config.py')


def _java_version() -> str:
    running = jvm.java_version()
    if running is not None:
        return running
    home = os.environ.get('JAVA_HOME')
    command = str(Path(home) / 'bin' / 'java') if home else 'java'
    try:
        shown = subprocess.run(  # noqa: S603  # fixed command
            [command, '-version'],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return UNKNOWN
    return (shown.stderr or shown.stdout).splitlines()[0]


def _git(*arguments: str) -> str | None:
    try:
        shown = subprocess.run(  # noqa: S603  # fixed argument list
            ['git', '-C', str(REPO_ROOT), *arguments],  # noqa: S607
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return shown.stdout.strip()


def code_state() -> dict:
    """Return the git commit of the code and whether its files differ."""
    commit = _git('rev-parse', 'HEAD')
    changed = _git('status', '--porcelain', '--untracked-files=no', *CODE_PATHS)
    return {
        'commit': commit or UNKNOWN,
        'modified': UNKNOWN if changed is None else bool(changed),
    }


def versions() -> dict:
    """Return the tool versions that decide a travel time."""
    classpath = sys.modules.get('r5py.util.classpath')
    return {
        'r5py': version('r5py'),
        'r5_jar': getattr(classpath, 'R5_JAR_URL', None),
        'java': _java_version(),
    }
