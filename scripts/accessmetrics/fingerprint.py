"""What a batch directory came from, so another run cannot reuse it."""

import json
from pathlib import Path

from accessmetrics.runner import AccessibilityStop

NAME = 'fingerprint.json'


def check_fingerprint(work_dir: Path, fingerprint: dict) -> None:
    """Write the fingerprint, or refuse if the directory has another one."""
    path = work_dir / NAME
    if not path.exists():
        work_dir.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(fingerprint, indent=2), encoding='utf-8')
        return
    saved = json.loads(path.read_text(encoding='utf-8'))
    # a round trip through JSON gives the shape the file has
    current = json.loads(json.dumps(fingerprint))
    differing = sorted(
        field
        for field in saved.keys() | current.keys()
        if saved.get(field) != current.get(field)
    )
    if differing:
        fields = ', '.join(differing)
        raise AccessibilityStop(
            f'{work_dir} holds batches of another run (differs: {fields}); '
            'move it aside to start again',
        )
