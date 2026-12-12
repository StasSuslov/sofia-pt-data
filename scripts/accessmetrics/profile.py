"""Reading the accessibility block of a city profile."""

from config import CityProfileError


def require_accessibility(city: dict) -> dict:
    """Return the profile's accessibility block, or raise without one."""
    block = city.get('accessibility')
    if block is None:
        raise CityProfileError(
            f"profile {city.get('slug')!r} has no 'accessibility' block",
        )
    return block
