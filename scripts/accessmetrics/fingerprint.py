"""What a batch directory came from, so another run cannot reuse it."""

import json
from pathlib import Path

from accessmetrics.stop import AccessibilityStop

NAME = 'fingerprint.json'


def _differing(saved: dict, fingerprint: dict) -> list[str]:
    # a round trip through JSON gives the shape the file has
    current = json.loads(json.dumps(fingerprint))
    return sorted(
        field
        for field in saved.keys() | current.keys()
        if saved.get(field) != current.get(field)
    )


def _read(path: Path) -> dict:
    try:
        saved = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as unreadable:
        raise AccessibilityStop(
            f'{path} cannot be read; move its directory aside',
        ) from unreadable
    if not isinstance(saved, dict):
        raise AccessibilityStop(f'{path} is not a fingerprint')
    return saved


def check_fingerprint(work_dir: Path, fingerprint: dict) -> None:
    """Write the fingerprint, or refuse if the directory has another one."""
    path = work_dir / NAME
    if not path.exists():
        work_dir.mkdir(parents=True, exist_ok=True)
        part = path.with_name(f'{NAME}.part')
        part.write_text(json.dumps(fingerprint, indent=2), encoding='utf-8')
        part.replace(path)
        return
    differing = _differing(_read(path), fingerprint)
    if differing:
        fields = ', '.join(differing)
        raise AccessibilityStop(
            f'{work_dir} holds batches of another run (differs: {fields}); '
            'move it aside to start again',
        )
