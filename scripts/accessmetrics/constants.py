"""Method constants. They do not depend on the city."""

import datetime as dt

THRESHOLDS_MIN = (30, 45)
PROXIMITY_SPEED_KMH = 15
CORE_FIRST = dt.time(7, 0)
CORE_STEP_MIN = 15
CORE_COUNT = 9
SUPPLEMENT_WINDOW_MIN = 120
SUPPLEMENT_PERCENTILES = (25, 50, 75)
MATRIX_KINDS = ('core', *(f'p{percent}' for percent in SUPPLEMENT_PERCENTILES))
WALK_SPEED_KMH = 4.788
MAX_TIME_MIN = 60
MAX_RIDES = 8
HEX_FLAT_TO_FLAT_M = 250.0
UNSNAPPED_POPULATION_LIMIT = 0.01
UNREACHABLE = 255
CANDIDATE_WINDOW_DAYS = 28
# a cell point that R5 moved further than this to reach a street is reported
SNAP_MOVE_REPORT_M = 100
# R5 returns whole minutes with the seconds cut off: a mean of x covers true
# times up to x + 1, so the stored value counts the mid-point of that minute
CORE_MEAN_OFFSET_MIN = 0.5
# a percentile of x whole minutes is a time below x + 1, so x < T is the rule
PERCENTILE_OFFSET_MIN = 1

# Input archive
SOURCE_KINDS = ('population', 'municipality', 'street_network', 'urban_centre')
DOWNLOAD_TIMEOUT_SEC = 60
DOWNLOAD_CHUNK_BYTES = 1048576

# Run
DEFAULT_BATCH_SIZE = 100
# members of the GTFS zip that R5 cannot read; left out of a copy only
GTFS_DROP_FILES: tuple[str, ...] = ('pathways.txt',)
# stops.txt rows of these location types go too: generic nodes (3) and boarding
# areas (4) may have no stop_name, which R5 refuses, and only pathways.txt
# refers to them; entrances (2) need a name and stay
GTFS_DROP_LOCATION_TYPES: tuple[str, ...] = ('3', '4')
STOP_EXIT_CODE = 3
