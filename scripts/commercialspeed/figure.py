"""The chart: scheduled and observed speed per mode, axis from zero."""

from pathlib import Path

from dailyprofile import svgkit as kit

from commercialspeed import marks
from commercialspeed.summary import ModeSummary

HEIGHT = 330
LEFT = 170
PLOT_W = 580
GRID_TOP = 80
GRID_BOTTOM = 262
AXIS_LABEL_Y = 280
FOOTNOTE_Y = 312
FIRST_ROW_Y = 113
ROW_STEP = 60
TICK_KMH = 5
TITLE_Y = 26
SUBTITLE_Y = 45
LEGEND_Y = 64
# Offsets from the middle of a dot to the text beside it.
CENTRED = 4
NOTE_DOWN = 20
LEGEND_RIGHT = 12
MIDDLE = (('text-anchor', 'middle'),)
# A white outline keeps a value readable where it crosses a grid line.
OUTLINED = (
    *MIDDLE,
    ('paint-order', 'stroke'),
    ('stroke', '#ffffff'),
    ('stroke-width', 5),
)
LOW_SHARE = 0.8
# Colour, offset of the value from its dot, legend text and its place.
SCHEDULED = ('#8a94a0', -13, 'timetable, value above', 30)
OBSERVED = ('#1a4f8a', 22, 'observed, value below', 200)
FOOTNOTE = (
    'Second stop to next-to-last stop of every trip the archive follows '
    'past each stop in between.'
)


def _share_note(y_pos: float, share: float) -> list:
    if share >= LOW_SHARE:
        return []
    percent = round(share * 100)
    text = f'{percent}% of trips observed'
    return [marks.small(marks.MARGIN, y_pos, text)]


class _Chart:
    """Draws on one scale, from 0 to the fastest dot rounded up."""

    def __init__(self, summaries: dict) -> None:
        speeds = [one.total[1:] for one in summaries.values()]
        fastest_kmh = max(map(max, speeds))
        self._top_kmh = (int(fastest_kmh // TICK_KMH) + 1) * TICK_KMH

    def axis(self) -> list:
        """Vertical grid lines with km/h under them."""
        parts = []
        for kmh in range(0, self._top_kmh + 1, TICK_KMH):
            x_pos = self._x_of(kmh)
            unit = ' km/h' if kmh == self._top_kmh else ''
            parts.extend((
                marks.line(
                    (x_pos, GRID_TOP),
                    (x_pos, GRID_BOTTOM),
                    '#dcdcdc',
                    1,
                ),
                marks.small(x_pos, AXIS_LABEL_Y, f'{kmh}{unit}', MIDDLE),
            ))
        return parts

    def row(self, y_pos: float, name: str, summary: ModeSummary) -> list:
        """One mode: its name, two dots and their values."""
        _, scheduled, observed = summary.total
        start = (self._x_of(scheduled), y_pos)
        end = (self._x_of(observed), y_pos)
        return [
            marks.dark(y_pos + CENTRED, name),
            *_share_note(y_pos + NOTE_DOWN, summary.share),
            marks.line(start, end, '#c4cad1', 3),
            *self._speed(y_pos, scheduled, SCHEDULED),
            *self._speed(y_pos, observed, OBSERVED),
        ]

    def _speed(self, y_pos: float, kmh: float, look: tuple) -> tuple:
        x_pos = self._x_of(kmh)
        text = kit.one_decimal(kmh)
        return (
            marks.dot(x_pos, y_pos, look[0]),
            marks.small(x_pos, y_pos + look[1], text, OUTLINED),
        )

    def _x_of(self, kmh: float) -> float:
        return round(LEFT + PLOT_W * kmh / self._top_kmh, 1)


def _legend() -> list:
    parts = []
    for color, _, text, x_pos in (SCHEDULED, OBSERVED):
        parts.extend((
            marks.dot(x_pos, LEGEND_Y, color),
            marks.small(x_pos + LEGEND_RIGHT, LEGEND_Y + CENTRED, text),
        ))
    return parts


def _heading(dates: list) -> list:
    first, *_, last = dates
    span = f'{len(dates)} weekdays, {first} to {last}'
    subtitle = f'{span}, time at stops included'
    return [
        marks.dark(TITLE_Y, 'Commercial speed by mode, Sofia'),
        marks.small(marks.MARGIN, SUBTITLE_Y, subtitle),
        *_legend(),
    ]


def _write(parts: list, out: Path) -> None:
    size = (('width', kit.WIDTH), ('height', HEIGHT))
    frame = (
        ('xmlns', 'http://www.w3.org/2000/svg'),
        ('viewBox', f'0 0 {kit.WIDTH} {HEIGHT}'),
        ('font-family', 'Helvetica,Arial,sans-serif'),
    )
    paper = kit.tag('rect', (*size, (kit.FILL, '#ffffff')))
    body = '\n'.join(('', paper, *parts, ''))
    svg = kit.tag('svg', (*frame, *size), body)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f'{svg}\n', encoding='utf-8')


def draw(summaries: dict, dates: list, out: Path) -> None:
    """Write the chart of {mode name: summary} to the file `out`."""
    chart = _Chart(summaries)
    parts = [*_heading(dates), *chart.axis()]
    y_pos = FIRST_ROW_Y
    for name, summary in summaries.items():
        parts.extend(chart.row(y_pos, name, summary))
        y_pos += ROW_STEP
    parts.append(marks.small(marks.MARGIN, FOOTNOTE_Y, FOOTNOTE))
    _write(parts, out)
