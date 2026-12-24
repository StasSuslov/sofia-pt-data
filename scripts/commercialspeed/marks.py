"""SVG pieces of the chart."""

from dailyprofile import svgkit as kit

MARGIN = 24


def line(start: tuple, end: tuple, stroke: str, width: int) -> str:
    """A straight line."""
    path = 'M{} {}L{} {}'.format(*start, *end)
    paint = (('stroke', stroke), ('stroke-width', width))
    return kit.tag('path', (('d', path), *paint))


def dot(x_pos: float, y_pos: float, color: str) -> str:
    """A dot; its white ring keeps two close ones apart."""
    ring = (('stroke', '#ffffff'), ('stroke-width', 2))
    centre = (('cx', x_pos), ('cy', y_pos), ('r', 6))
    return kit.tag('circle', (*centre, (kit.FILL, color), *ring))


def dark(y_pos: float, text: str) -> str:
    """A title or row name at the left margin."""
    place = (('x', MARGIN), ('y', y_pos), ('font-size', kit.FONT_TITLE))
    return kit.tag('text', (*place, (kit.FILL, '#111')), text)


def small(x_pos: float, y_pos: float, text: str, extra: tuple = ()) -> str:
    """A grey note, value or axis label."""
    return kit.label(x_pos, y_pos, kit.FONT_SUBTITLE, text, extra)
