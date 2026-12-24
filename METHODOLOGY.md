# Methodology

I wrote this down before I had any findings to report, so that a later
result can be checked against a method that had no chance to bend around
it.

The method is archived on Zenodo next to the code that implements it:
[10.5281/zenodo.22256653](https://doi.org/10.5281/zenodo.22256653). When I
change the method, the change goes out as a new version of that record, so
you can always read a result against the method as it stood on the day the
result was produced.

The data this method runs on is archived as its own record:
[10.5281/zenodo.22285128](https://doi.org/10.5281/zenodo.22285128). It carries
the licence each feed arrives under, CC BY 4.0 for the realtime positions and
CC BY-SA 4.0 for the static snapshots and, from version 3.0.0 on, for the
trip updates and service notices. Cite both when you cite a result.

## Scope

I archive Sofia's public transport GTFS-RT and GTFS Static feeds and run a
repeatable pipeline over the result. The analyses I mean to keep repeating
are congestion, schedule reliability and network coverage. Every
city-specific value (feed URLs, bounding box, timezone, district
boundaries) lives in configuration, so the same pipeline can run against a
second city without a rewrite.

## Data sources

- **GTFS-RT vehicle positions.** Polled every 30–60 seconds from Sofia's
  public transport open data portal,
  [urbandata.sofia.bg](https://urbandata.sofia.bg) (Level 1). This feed
  states no licence of its own and takes the portal's default, CC BY 4.0.
  Snapshot schema: `snapshot_ts, vehicle_id, route_id, trip_id, lat, lon,
  bearing, speed_ms, vehicle_ts, stop_id, current_status, occupancy_status,
  congestion_level, schedule_relationship`. The last five came with a
  collector update. The first snapshot to carry them is `snapshot_ts`
  1791640417 (2026-10-10 13:53:37 UTC), and rows written before it have no
  such keys. Rows after it carry `null` where the feed left the field out or sent
  an enum value that gtfs-realtime-bindings 2.0.0 does not know, and the
  archive cannot tell those two apart. Enums are written by name.
  `occupancy_status` and `congestion_level` are ЦГМ's own readings, and I do
  not know how ЦГМ derives either. My speed and slowdown figures come from
  positions and do not use `congestion_level`.
- **GTFS-RT service notices (alerts).** Fetched every five minutes since
  2026-10-10 13:53 UTC. A response is kept, gzipped as served, only when the alerts
  in it changed. The comparison leaves out the entity ids, which ЦГМ
  regenerates on every request. A response with no alerts is kept only when
  two runs in a row see none, and a response without a feed header is
  refused. A run log beside the files records every attempt, so a stretch
  with no new file can be told from a stretch with no runs. The dataset
  record carries the alerts archive and its run log from version 3.0.0
  (October 2026) on.
- **GTFS-RT trip updates.** Fetched every 45 seconds since 2026-10-17 15:06
  UTC, on a fixed grid of the clock, and kept as served. One test fetch at
  13:54 UTC that day precedes the series. A response is refused, and the
  refusal logged, only when the request fails or the body is not a feed with
  a header. ЦГМ builds the feed on every request, so no two responses match
  and none is skipped as a duplicate. The responses of each UTC hour are
  bundled into one `tar.xz`, every member named by its fetch time, so a
  missed poll shows as a missing member; a refused one also leaves a line in
  the `runs.ndjson` beside them. The feed's licence is CC BY-SA 4.0, see the
  table below. I do not analyse trip updates yet. The dataset record carries
  them from version 3.0.0 (October 2026) on.
- **GTFS Static.** Routes, stops, schedules and shapes, from the same
  portal. It gives me the collection bounding box and everything that works
  without real-time data (route and stop coverage, accessibility). Unlike the
  realtime feed it states a licence of its own, Creative Commons
  Attribution-ShareAlike, which reaches everything I derive from it. See
  "Licence of the source feeds" below.
- **District boundaries** from the same portal, dataset `regions_sofia-zip`:
  24 administrative districts, CC BY. OpenStreetMap carries no Sofia
  districts, only the municipality as a single polygon and, below it,
  neighbourhoods.
- **Residents per address**, 2011 census, published by Sofiaplan and listed on
  the same portal as `population-data`. The page states no licence, so the
  portal's default applies, CC BY 4.0. Used for accessibility only.
- **Street network** from OpenStreetMap, the Bulgaria extract by Geofabrik,
  ODbL 1.0. Used for accessibility only.
- **Urban centre boundary** from Eurostat's GISCO, the 2011 high-density
  clusters (`HDENS_CLST_2011`), for non-commercial use with acknowledgement.
  Used for accessibility only.

I enter nothing by hand, and I assume no schedule or network fact that a
feed has not confirmed.

## Licence of the source feeds

The feeds behind this project do not share one licence, and for the first
four weeks of publication I said they did. Everything below is read from the
portal's own pages, dated 2026-09-22.

The platform's terms (Общи условия, version 1.1, in force from 2026-09-02)
set CC BY 4.0 as the default in §5.1, "unless expressly stated otherwise".
Three of the four transit feeds state otherwise. The dataset pages for the
static GTFS feed, for trip updates and for service notices each carry a
`rel="dc:rights"` link to the Open Definition entry for Creative Commons
Attribution-ShareAlike. The vehicle-positions page states no licence, so it
takes the §5.1 default.

| Feed | Licence | Where it comes from |
|---|---|---|
| GTFS-RT vehicle positions | CC BY 4.0 | portal default, §5.1 |
| GTFS Static | CC BY-SA 4.0 | stated on the dataset page |
| GTFS-RT trip updates | CC BY-SA 4.0 | stated on the dataset page |
| GTFS-RT service notices | CC BY-SA 4.0 | stated on the dataset page |

The version is the part to check before you rely on it. The portal links an
unversioned Open Definition entry and names no version itself. I read it as
4.0 because that entry gives its domain of application as "Content, Data
(latter 4.0 only)" and links the 4.0 deed for its overview, and because only
4.0 carries the sui generis database clause a data licence needs in the EU.
That is my reading of the page the publisher chose, not a statement by the
publisher. A written answer from ЦГМ would settle it, and until one arrives
this paragraph is the whole of the evidence.

What follows from it: the schedule feed reaches everything derived from it.
Segment geometry comes from `shapes.txt`, segment keys are hashes of that
geometry, and the typical-weekday medians are keyed by those segments. So
the published web export and the figures in the reports are share-alike, and
the realtime positions on their own are not. The dataset record carries both
licences rather than one, and names which file is under which.

The machine-readable version of all of this is the `attribution` block in
[`cities/sofia.json`](cities/sofia.json), which states a licence per feed
with no default: a city profile that names one feed's terms and stays silent
about another is rejected when it loads. The export manifest carries the
same per-feed map, narrowed to the feeds the export actually read, and the
published page prints it.

## Collection method

- Polling interval: 30–60 seconds, continuous. Every poll writes a
  heartbeat line whether or not it returned vehicle records, and the line
  says which of three things happened: a fetch error, an empty response, or
  a feed that answered with no vehicles to report. Without that line, a
  dead collector and a quiet feed leave the same trace in the archive.
- **Bounding-box filter.** GTFS-RT feeds emit coordinate "teleports" from
  time to time, a vehicle position far outside any plausible network.
  Records outside a bounding box are dropped at collection time.
  `scripts/derive_bbox.py` derives the box from the static feed's
  `stops.txt` and `shapes.txt`, and sizes it to hold the full extent of the
  network's routes and stops. A box that clips real outlying routes turns
  them into what a reader sees as a data gap, with nothing in the output to
  say otherwise, so the derivation has to be re-run against each refreshed
  static feed and the box re-checked against it.
- Speed between consecutive snapshots is my own figure, interpolated from
  position and elapsed time. The feed's own speed field is a separate
  reading, published next to it (see Known limitations).

## Preprocessing

Two scripts stand between the raw archive and anything a reader sees.
`scripts/segment_speeds.py` turns vehicle positions into speed samples
attached to a piece of network; `scripts/export_web.py` turns the aggregate
into the files a map fetches. Every threshold named below is written into
the output itself (`thresholds` in `typical_weekday.json`,
`preprocessing_thresholds` in the web export's `manifest.json`), so the
figures you check come out of the run rather than out of this document.

**Pairing.** Records are grouped by `(vehicle_id, trip_id)` and sorted by
`snapshot_ts`. A speed sample always comes from two consecutive positions
within one such group, never from two vehicles and never across two
separate runs of the same vehicle over the same road.

**Projection.** `trips.txt` maps `trip_id` to a `shape_id`, and `shapes.txt`
gives that shape as an ordered polyline carrying the cumulative haversine
distance at every vertex. A raw position is projected onto the nearest
polyline segment and recorded as a distance along the shape. That
nearest-segment search runs in a local equirectangular projection, because
projecting a point onto a line segment needs planar geometry. Every distance
that reaches the output is the cumulative haversine value, so the planar
approximation decides which segment is closest and nothing more; how far a
vehicle travelled never passes through it.

**Sliding window.** The search is confined to the vertices around the
previous match: from 350 m behind it (a 50 m backward tolerance plus a 300 m
margin) to `100 km/h × dt` ahead of it plus the same margin, located by
binary search over the cumulative distances. The window is anchored on
distance rather than on a count of vertices, because vertex spacing in this
feed is uneven: a median of 12.7 m and a 99th percentile of 174.6 m in the
2026-08-27 snapshot. A fixed vertex count would be too wide on the dense
stretches and too narrow to contain a plausible match on the sparse ones.

The window exists for cost. The 2026-08-27 snapshot carries 785,972 shape
points across 1,868 shapes, a median of 316 points per shape, and a position
with no previous match to search around has to be tested against its own
shape end to end. Measured over 200,000 positions from 2026-08-31 projected
against the 2026-08-31 snapshot, the full scan cost 180 µs per position
against 28 µs for the windowed search on the same records, a factor of 6.5.
The full scan still runs where a window is unavailable or meaningless: at
the first position of a group, on a pair whose timestamps do not advance,
and on a pair separated by more than the maximum gap.

**Sample.** Speed is the change in along-shape distance divided by the
change in timestamp. The sample is attributed to the 200 m bin the later of
the two positions falls in (`distance // 200`), and to the 15-minute
local-time slot of the later timestamp. Every accepted sample is written to
`segment_speeds_<date>.jsonl` with both timestamps, the distance and the
elapsed time behind it, so you can recompute the number instead of taking
mine.

**Rejections.** Seven named counters, reported per day and in total in
`typical_weekday.json`. No record is discarded without one of them moving:

| Counter | Meaning |
|---|---|
| `trip_not_in_static` | the record's `trip_id` has no row in the matched snapshot's `trips.txt` |
| `shape_not_found` | the trip resolves, but its shape has fewer than two usable points |
| `non_positive_time_delta` | duplicate or out-of-order timestamps inside one group |
| `gap_too_short` | less than half the city's poll interval between the two positions (22.5 s in Sofia); the later position is skipped |
| `gap_too_large` | more than 600 s between the two positions |
| `moved_backward` | along-shape distance fell by more than 50 m |
| `speed_too_high` | derived speed above 100 km/h |

The first two count records, the other five count consecutive pairs. The
600 s gap cutoff is several times the 45 s poll interval, far enough out
that a straight line drawn across it would more likely hide a layover or a
missed run of polls than describe a slow stretch. The 50 m backward
tolerance absorbs GPS wobble and a position snapping onto the wrong branch
near a shape self-crossing, while a larger reversal is treated as a failed
match. 100 km/h is a wide margin over anything this network runs.

The short-gap cutoff catches collector restarts. A restarted collector polls
the feed at once, seconds after the previous poll and before the feed has
refreshed: on 2026-10-16 two polls landed 1 s apart, and 569 of 681 vehicles
carried the same `vehicle_ts` in both. A distance divided by one or two
seconds gives a zero or an inflated speed, so the pipeline skips the later
position and measures the next pair from the earlier one, across a full poll
interval plus the gap. Ordinary gaps in the archive to 2026-10-16 run 41 to
46 s, and nine restarts left gaps of 1 to 38 s. Half the cadence catches seven
of the nine. The restarts at 38 s (2026-09-23) and 33 s (2026-09-25) fall
above the cutoff and stay in as ordinary pairs. Until 2026-10-16 the pipeline
had no such cutoff. Re-running the archive with it changed five of 50 days
(27 August, 5, 8, 11 and 30 September), removed 2,582 samples and changed
3,026 typical-weekday bins in three of the six schedule periods, with a
median shift of 0.3 to 1.6 km/h per period among the bins that moved. No
number quoted in a published report moved.

I keep the two denominators apart: totalling the seven counters against one of
them would misstate every rate in the table. The run on record covers seven
days and 4,273,952 records, of which 2,578 (0.060%) were rejected as
`trip_not_in_static` and none as `shape_not_found`. It yielded 4,189,084
consecutive pairs, of which 4,179,036 became samples and 10,048 (0.240%) were
rejected: `moved_backward` 8,014, `speed_too_high` 989, `gap_too_large` 536,
`gap_too_short` 509, `non_positive_time_delta` none. All 509 short gaps come
from one restart on 2026-08-27 at 13:31 UTC. Before the short-gap cutoff
(2026-10-16) the same seven days gave 4,179,545 samples and 9,539 (0.228%)
rejections.

The distribution matters more than the total. All 2,578 unmatched trips fall
on 2026-08-29, 2026-08-30 and 2026-08-31, and every one of them belongs to a
single bus route, `A75` (short name 10): 1,266 and 1,248 records on the two
weekend days, plus 64 on the 31st. The other four days contribute none. A
stale snapshot surfaces as one day's counter climbing, which is why the
per-day breakdown sits next to the total instead of being averaged into it.

Before 2026-09-03 the counter for those same three days read 7,348, and the
extra 4,770 belonged to a second route, `A109` (short name 30): 2,367
records on 2026-08-29 and 2,403 on 2026-08-30, over 48 distinct `trip_id`s,
100% of that route's records on both days. They spread across the service
day at about 200 records an hour from 05:00 to 23:00 local, so the pattern
looked nothing like a peak-hour or a school-hour addition. Those identifiers
all appear in the 2026-08-31 snapshot, and the pipeline now resolves them
against it (see Known limitations). `A75`'s do not appear in any snapshot
this archive holds, so they stay unmatched.

The mechanism is the agency's `trip_id` format. A `trip_id` reads
`<route_id>-<shape_id>-<direction>-<sequence>-<service_id>`, so renumbering
a `service_id` renames every trip that uses it, and the agency renumbers
service identifiers between its nightly rebuilds when it re-plans a route.
Both routes were being re-planned that week: their `route_long_name` differs
across all three snapshots held. For `A109` the change is visible end to end.
Its weekend service is `3059595690` in the 2026-08-27 snapshot and
`30231557250` from the 2026-08-31 snapshot onward, both covering 20260829 and
20260830, and all 48 `trip_id`s the real-time feed broadcast on those two
days appear verbatim in the 2026-08-31 and 2026-09-01 snapshots. For `A75`
I cannot trace it the same way: the identifier it broadcast, `21012561760`,
appears in no snapshot this archive holds. In the 2026-08-27 snapshot that
route's weekend service is `22609987460` covering both days; by the
2026-08-31 snapshot the same identifier begins on 20260905 instead. The
build that carried `21012561760` was one of 2026-08-28, 2026-08-29 or
2026-08-30, none of which was captured (see Known limitations), so which one
introduced it cannot be recovered.

Weekday service identifiers for the same two routes, `34695955721` and
`41453276541`, are identical in all three snapshots, which is why 2026-08-27
and 2026-08-28 reject nothing while the two weekend days reject 0.271% and
0.269%. So the counter measures the age of my snapshots. The feed was
internally consistent with the static build in force on each of those days,
and this archive is missing that build. Route 30 is recovered from the
2026-08-31 snapshot, which holds its identifiers verbatim; read route 10 as
absent from the processed output for 2026-08-29 and 2026-08-30, with no
claim about the speed it ran at. Both days are weekends and fall outside the
Monday to Friday median in any case.

**Export.** `scripts/export_web.py` writes segment geometry once and
references it by index from one file per 15-minute slot, so a timeline
scrubs without downloading the whole corpus. Bins below the `--min-samples`
threshold (default 2, the smallest count at which a median aggregates
anything at all) are dropped, per schedule period: on the current archive
that retains 287,024 of 572,109 bins in the two-day period and 672,019 of
837,130 in the five-day one. `n_samples` ships with every surviving bin.
Speed ships as an integer km/h for map colouring, with the float m/s and
every sample behind it left in `segment_speeds_<date>.jsonl` and
`typical_weekday.json`. The drawn geometry of a segment is the shape's own
polyline inside the 200 m bin, simplified with the Douglas-Peucker algorithm
at a 5 m tolerance applied in the local metric plane, not in degrees. Every
`shapes.txt` vertex the simplification drops lies within 5 m of the line
drawn in its place, so a turn or a roundabout inside a segment is drawn
rather than cut across, but not to the last metre. Earlier versions of this
export drew the straight chord between the bin's two endpoints instead,
which put the line a median of 3.3 m from the true path, 90.6 m away at
worst, and more than 5 m away on 43.9% of the 27,138 segments the current
schedule period held when this was last measured, on 2026-09-08. Keeping
every vertex is what the page-load budget rules out: at 10.55 points per bin
`geometry.json` alone gzips to 1,203,512 B, past the 1 MB budgeted for a
first load, against 345,488 B for the simplified file and 251,598 B for the
same segments drawn as chords in the same layout. The chord release served
them from four endpoint arrays carrying no `point_offset`, a layout in which
they would be 269,539 B, so a figure quoted from that release is not a
like-for-like measure of what the simplification costs. `web/index.json`
lists the day bundles and names the current schedule period, since a static
site cannot list a directory.

## Aggregation

- A "typical weekday" is the median value per network segment and time
  slot, computed across Monday–Friday observations. I take the median
  because a mean follows every feed dropout and one-off anomaly.
- A segment is a fixed 200 m bin of distance travelled along a trip's GTFS
  Static shape. Two shapes running down the same street are two different
  segments. Each raw vehicle position is projected onto its trip's shape
  polyline, and segment identity is that shape plus `distance along it //
  200 m`. A time slot is a 15-minute local-time bin. `direction_id` is
  empty for every trip in this feed, so `shape_id`, distinct per direction
  and route variant, is what separates two directions of the same route.
- For aggregation I address a shape by its content alone: the key is the
  first 16 hex characters of a SHA256 over its ordered points, with no
  `shape_id` in it. The publisher's identifiers move in both directions and
  neither direction is safe to key on. The agency republished GTFS Static on
  2026-08-31 with 32 `shape_id`s keeping their identifier while the geometry
  underneath them changed, and again on 2026-09-02 keeping the geometry and
  changing the identifier, shipping `A4500`–`A4503` as byte-identical copies
  of `A1192`, `A3949`, `A1221` and `A2710` while leaving the originals in
  the feed (see Known limitations). Keying on the bare `shape_id` would pool
  speed samples from two different stretches of road into one median; keying
  on `shape_id` plus the hash, which is what this pipeline did until
  2026-09-03, splits one unchanged stretch of road into two series that
  never merge again the moment the agency renumbers it. A bare geometry hash
  survives both: shapes whose points are unchanged between feed versions
  produce the same key and keep pooling samples across them (1,836 of the
  1,868 shapes in the 2026-08-27 snapshot, 98.3%, hash identically to their
  counterpart in the 2026-08-31 one), and a renumbered shape keeps the key
  it already had. Both movements are counted in `typical_weekday.json`:
  `multi_geometry_shape_id_count` is how many `shape_id`s appeared under
  more than one geometry across the feeds loaded in a run, and
  `multi_id_geometry_count` how many geometries appeared under more than one
  `shape_id`. On the run of record, 52 and 19.
- The median is split by schedule period, so days running different
  timetables never pool into one number. On 2026-09-04 the agency published
  its autumn timetable: bus routes 191 and 192 appear with 100 trips a day
  each, route 10's 58 daily trips move onto a new route 190 running the same
  four shapes, and tram 8 goes from 261 trips a day to 213. The
  weekend pattern takes over on 5 September and runs through Monday
  7 September, a public holiday; the new weekday pattern starts on
  8 September. One Monday-to-Friday median would average the old service and
  the new one together and label the result typical.
- Each archived day is signed by what its own snapshot schedules for it: the
  sorted list of (route id, trip count) pairs over the services GTFS Static
  says run on that date, hashed to the first 16 hex characters of a SHA256.
  The signature is content-addressed for the same reason the shape key is.
  The agency renumbers trip ids and service ids between nightly rebuilds, and
  a key built from those identifiers would announce a new timetable every
  time it did, while route ids and per-route trip counts sit still through a
  renumbering. Reading each day from the snapshot in force on that day also
  means a later snapshot cannot rewrite which timetable a past day ran, and
  that matters: this feed quietly drops calendar rows for dates once they
  have passed (1,281 services on 2026-08-27 as the 08-27 snapshot has it,
  1,271 as the 09-04 one does).
- Signatures are not compared for equality. A weekday shares a period while
  the trips separating it from the day that opened that period stay under
  0.5% of that day's total. The difference is counted per route and summed
  as absolute values, so one route appearing and another disappearing cannot
  cancel out. Comparing against the opening day rather than yesterday stops a
  slow drift from walking a period away from the timetable its key names,
  one tolerated step at a time. A day past that limit is then compared with
  the opening day of every earlier period. If one or more fall within their
  own 0.5%, the day rejoins the closest, and that period becomes the one the
  following days are compared with; a tie goes to the period opened later.
  Only a day no earlier timetable accounts for opens a new period. A period
  can therefore hold days that are not contiguous: 8, 9 and 12 October rejoin
  14 September to 2 October and leave 5 to 7 October to the variant that
  ran in between. Each period lists its days, and its first and last dates
  bound it without filling it. Where the archive puts 0.5% between the
  smallest step inside a period and the smallest boundary between two is
  measured under Known limitations.
- Which snapshot answers for a past date matters as well. Reading the 267
  weekdays from 27 August 2026 to 4 September 2027 out of the 2026-09-04
  snapshot alone adds two boundaries, 9.42% at the end of August and 0.60%
  between 2 and 3 September, and both are artefacts of the archive rather than
  timetable changes: the agency erodes calendar rows for dates already past,
  so that snapshot no longer carries 1,066 of the trips 27 August ran or 89 of
  2 September's, all 89 of them on route A53, while both days' own snapshots
  still carry them. A pipeline reading history out of the newest feed would
  see a 0.60% step between two days that ran the same timetable, and a 0.5%
  threshold would split them. This one reads each day against the feed it
  started under.
- A weekday scheduling less than 80% of the median weekday's trips leaves the
  median rather than opening a period of its own. Sofia runs a weekend
  timetable on public holidays: Monday 7 September 2026 schedules 10,149
  trips where the Thursday before schedules 14,907, a 35% difference against
  the 2 to 12% of the timetable changes on record. Eleven weekdays in the
  year the 2026-09-04 snapshot publishes forward look like this, and their
  dates line up with Bulgarian public holidays. A holiday is not a typical weekday, and
  a single day is not enough to take a median over.
- Aggregation groups on (schedule period, segment, time slot), and the web
  export writes one bundle per period under
  `web/typical_weekday/<period_key>/`, with an index at
  `web/typical_weekday/manifest.json` naming every period and which one is
  current. Days the median leaves out keep both their signature and the
  reason they were left out in `typical_weekday.json`, so a reader can still
  see which schedule was in force on a date the median skips.
- The archive of record holds two weekday periods, not one. 27 and 28 August
  ran 133 routes and 14,608 trips; from 31 August it is 135 routes and 14,907
  trips. Reading both dates out of the single 2026-08-27 snapshot reproduces
  the split, so it is a timetable change rather than an artifact of comparing
  two feed versions: read that way, route A145's service ends on 30 August
  (148 trips) while TM58 and TM24 each gain one, 151 trips of churn against
  14,608, 1.03%. The pipeline's own comparison is larger, because it reads
  each day against the snapshot in force on it and the 08-27 feed does not
  yet know the three tram routes that start on 31 August: 595 trips, 4.07%
  (TM40 +173, TM34 +167, TM33 +104, A145 -148, TM24 +2, TM58 +1). Either way
  the boundary is real and clears the threshold. The two medians are
  published side by side; neither is folded into the other.
- Every median ships with the number of samples it was computed from
  (`n_samples`), in `typical_weekday.json` and in the web export alike. A
  median of two observations and a median of two hundred are otherwise
  indistinguishable once rendered as one coloured line.
- Each schedule-period bundle also publishes `typical_kmh`, one baseline per
  segment: the median of that segment's own per-slot medians, in the same
  integer km/h the timeslot files carry, so a reader recomputes it from the
  published files instead of taking it on trust. It exists because the map
  colours speed on an absolute scale, which answers "is this street slow" and
  not "is this street slower than it usually is": of the 1,209 segments under
  10 km/h at 08:00 in the current period, 55.4% are still under it at 19:00
  and 48.1% at 22:00, so one colour was carrying both questions. The map marks
  a segment on top of its absolute colour, never instead of it, when the slot
  shown is at or below 0.70 of that segment's `typical_kmh` and at least
  4 km/h under it — 7.1% of the segments drawn at 08:00, 10.6% at the 17:15
  peak, none at night. Of the three numbers the data picks one: separation
  peaks at 4 km/h in eight of the nine configurations measured. 0.70 is
  insurance, bounded from above by day-to-day spread — a single day sits below
  0.80 of its own across-day median in 20.2% of (segment, slot) cells — and
  bounded from below by nothing in the data, the same way the 0.5% churn
  threshold is. The 15-slot gate is where the baseline stops being made of
  night: at 1 to 4 filled slots, 19.8% of them are night slots; at 15 or more,
  none are. A segment under the gate carries `typical_kmh: null` and is never
  marked. Day bundles carry no baseline at all: a day has no period to be
  typical of, and these thresholds were measured on period medians.
- I publish the raw daily observations next to the median, so the real
  day-to-day variability stays visible.

## Accessibility by scheduled public transport

This section went out before the first run, and every run has to match it. I
have not published a result yet.

The question: how many residents can you reach from your home by public
transport and on foot within 30 and 45 minutes on a weekday morning, and how
does that compare with how many live nearby?

I follow the method of the European Commission's regional policy department:
Poelman H., Dijkstra L., Ackermans L. (2020), *How many people can you reach
by public transport, bicycle or on foot in European cities? Measuring urban
accessibility for low-carbon modes*, Working Paper WP 01/2020,
[doi:10.2776/021137](https://doi.org/10.2776/021137). They computed it for 42
cities. Sofia is not among them.

**Measures.** For every origin:

- *Accessibility* is the number of residents you can reach within 30 or 45
  minutes.
- *Proximity* is the number of residents living within a straight-line
  distance of the origin that 15 km/h covers in the same time: 7.5 km for 30
  minutes, 11.25 km for 45. The distance runs from the edge of the origin's
  hexagon, and the hexagon's own residents count.
- *Performance* is accessibility divided by proximity, times 100. I do not
  cap it at 100.

**Origins and destinations.** I group residential addresses into a grid of
hexagons, 250 m from side to side. Each hexagon is represented by the
population-weighted centre of its addresses. A hexagon without residents is
left out. Every hexagon is both an origin and a destination, and the trip to
itself takes zero minutes.

**Population.** Resident counts per address come from the 2011 census,
published by Sofiaplan. An address whose count is missing adds nobody.

**Two areas.** I report the whole municipality (the union of its 24 districts)
and the urban centre on its own. The urban centre is Sofia's cluster in
Eurostat's GISCO layer of high-density clusters, built on the 2011 population
grid; of all clusters I take the one that overlaps the municipality the most.
Within an area, origins, destinations and proximity are all limited to that
area. The urban centre figure is the one to hold against the 42 cities.

**Day.** From the newest GTFS Static snapshot I take the weekday with the most
scheduled departures among the first 28 days of the feed's validity, and the
earliest one on a tie. A departure is a row of `stop_times.txt` for a trip
running that day. The rule is mine: for routing, the working paper says only
that it set the date case by case. For its separate count of departures per
stop it does take the busiest day, out of the whole validity period. Sofia's
feed declares a full year ahead, so that search could land on a day many
months away, hence the 28 days. On the snapshot of 2026-12-12 the choice
hardly matters: the rule picks 2026-12-14 with 379,860 departures, and the
busiest day of the whole year, 2027-03-24, has 379,896.

**Time of day.** Nine departures, every 15 minutes from 07:00 to 09:00 local
time. The working paper sets the two-hour morning peak and the 15-minute step;
it does not name the hours, so those are my choice. The travel time of a pair
is the mean of the nine, and each one counts everything from the moment of
departure: the walk to the stop, the wait, the rides, the transfers and the
walk at the end. If even one of the nine departures cannot cover a pair within
60 minutes, I treat the pair as out of reach.

**Routing.** The R5 engine through r5py, over the GTFS Static snapshot and the
OpenStreetMap street network. Every mode in the feed counts: buses,
trolleybuses, trams and the metro. Suburban trains are not in the feed. A trip
made on foot alone counts where it is faster. Walking speed is 4.788 km/h
(1.33 m/s), a trip takes at most 60 minutes and 8 rides. R5 lets you board
only if you reach the stop at least one minute before departure, at the first
stop and at every transfer. Between two stops you walk along the streets; the
feed's own `transfers.txt` is not used.

R5 also limits walking by distance, and these limits are fixed in its code: at
most 2,000 m from the last stop to the destination and 1,000 m between two
stops. Only the 60 minutes limit the walk to the first stop. At 4.788 km/h,
2,000 m take 25 minutes, so a trip that ends with a longer walk is missing
even where it would fit into 45 minutes. The working paper used one walking
limit of 5,000 m.

R5 moves each hexagon's point to the nearest street within 1,600 m and does
not count that distance. The manifest gives the longest move and the share of
residents in hexagons moved by more than 100 m.

R5 refuses a stop without a name. GTFS allows that for generic nodes and
boarding areas inside stations, and Sofia's feed leaves them unnamed. R5
therefore reads a copy of the feed without those entries and without
`pathways.txt`, which refers to them. The timetable and the stops you board at
stay as published. The manifest says how many entries were left out.

R5 returns whole minutes and drops the seconds, so a trip of 30 minutes and 59
seconds comes back as 30. Left alone, that would let trips over the limit into
the count. I add the half minute that is lost on average to the mean of the
nine before comparing it with the threshold. For the percentiles below, which
are single readings, I count a trip as within 30 minutes only when R5 reports
29 or less, and as within 45 only at 44 or less.

**Hexagons R5 cannot connect.** If R5 finds no street within 1,600 m of a
hexagon's point, I do not look for another point. The hexagon stays in
proximity, because people live there, but it has no accessibility of its own,
nobody reaches it, and it leaves the city average. The run stops if such
hexagons hold more than 1% of the residents of either area, and otherwise the
result names their number.

**City figure.** The average over origins, weighted by their residents. The
working paper's wording allows two readings for performance: the mean of the
ratios, or the ratio of the means. I use the first as the main figure and
publish the second next to it.

**Spread.** A mean of nine departures hides how much depends on when you leave
the house. So I also run every minute from 07:00 to 08:59 and report
accessibility at the 25th, 50th and 75th percentile of travel time. These are
additions of mine and are not comparable with the 42 cities.

**Where this differs from the working paper.**

| | Working paper | Here |
|---|---|---|
| Engine | OpenTripPlanner | R5 |
| Units | inhabited Urban Atlas blocks | 250 m hexagons |
| Timetables | 2018 | the snapshot named with the result |
| Peak hours | not named | 07:00 to 09:00 |
| Day | set case by case | busiest weekday of the feed's first 28 days |
| Walking limits | 5,000 m | 2,000 m after the last stop, 1,000 m between stops |
| Trains | rail timetables added where a city's feed lacked them | none |

The two can be compared as methods. A gap of a few points between Sofia and
another city may come from any row of this table, among other things.

Every run writes a manifest with the SHA-256, source address, licence and date
of each input, the GTFS snapshot included, the chosen day, all parameters, the
engine's fixed limits, the versions and the commit of the code.

## Accessibility with observed running times

This section went out before any accessibility figure with observed running
times was computed. The runs that follow it have to match it.

The question: the run above assumes every bus keeps to its timetable. How many
residents can you reach when one line runs as it does on the street instead?

**What changes.** One route at a time. Everything else stays as in the
scheduled run: the snapshot, the day, the hexagons, the nine departures and
the minute-by-minute window, the engine and its limits. R5 reads a copy of the
feed in which only the stop times of that route's trips are replaced. Other
routes keep their timetable, even where they share a street with it, so the
difference covers one line and understates what traffic does to the whole
corridor.

**Passage times.** They come from the vehicle positions archive described
above. A trip is the run of one vehicle under one `trip_id` within one day's
file, with the time of each fix taken from `vehicle_ts`. I project each fix
onto the trip's shape from the static feed and drop fixes more than 60 m from
it. The distance along the shape may slip back by up to 30 m, which I read as
GPS noise; a fix further back, or more than 2,500 m ahead of the last one, is
dropped. Stops sit on the shape in their order. For each stop I take the
first point after the previous stop where the shape comes within 60 m of it,
and then the point closest to the stop within the next 200 m of shape. A bus
passes a stop when its distance along the
shape reaches the stop's; I interpolate the time linearly between the two
fixes on either side, and only if they are at most 180 seconds apart. At the
first stop I use a point 40 m past it, so that waiting at the terminal does
not count as running. A trip needs at least five fixes and passage times at
three stops or more.

**Link times.** A link is the stretch between two consecutive stops of a
shape. For each link and each local clock hour, its time is the median over
weekday trips of the gap between passing its two stops, with the hour taken at
the first one. It includes the time the bus spends at stops. A link and hour
with fewer than 20 trips keeps the timetable's time for that stretch.

**Three variants of the line.**

- *Observed.* Every trip leaves its first stop at the scheduled time. It
  reaches each next stop after the median time of that link in the hour when
  it starts the link, counted on its own clock as it moves: a trip that leaves
  at 07:50 crosses links after 08:00 at 08:00 medians. The bus arrives and
  departs at the same second.
- *Uncongested.* The same, except that every link always takes its fastest
  hourly median between 06:00 and 22:59. It shows the line as if each stretch
  moved as it does in its quietest hour. A link with no hour of 20 trips or
  more keeps the timetable.
- *Replay.* Trips run at the times observed on one real day. A trip of the
  service day takes the observed trip of the replay day that has the same
  shape and the same scheduled departure from the first stop in that day's
  snapshot; if two observed trips match, the one with more passage times. A
  stop without a passage time gets one by interpolation along the
  shape between the nearest stops that have one; before the first and after
  the last of them, the timetable's link times carry it. A trip that was not
  observed, or has passage times at fewer than half of its stops, keeps its
  timetable. Unlike the other two, this one carries late departures and buses
  running in pairs. Each replay day is its own run.

In every variant a stop's time is never earlier than the previous stop's.

**First application.** Bus line 94 (`route_id` A57 in the feed), on the
scheduled run of snapshot 2026-12-13 for 2026-12-14. Link times come from the
30 weekdays from 2 November to 11 December 2026. 8 December, Students' Day in
Bulgaria, falls inside and stays. Replay days are the five
weekdays of the last full week in that window, 7 to 11 December 2026. I chose
line 94 after looking at its running times and at how often its buses come in
pairs, in the same archive. Those running-time figures existed before this
section; accessibility figures with observed times did not.

**What I report.** For every hexagon, the change in accessibility at 30 and
45 minutes, for the mean of nine departures and for the three percentiles,
and for each area the change in the resident-weighted average and the number
of residents in hexagons that lose or gain. Three differences answer three
questions:

- Observed minus scheduled: how far the timetable is from the street.
- Uncongested minus observed: what congestion on this line costs.
- Replay minus observed: what irregular departures and pairs add on top.

Each variant's feed copy comes with a note naming the route, the variant, the
observation window, the replay day if any, and the SHA-256 of every archive
file it was built from.

**Limits of this comparison.**

- A link time includes stops, so a slow link can mean traffic or a long
  boarding. The positions alone cannot tell the two apart.
- Positions arrive every 45 seconds, and a passage time is an interpolation
  between them.
- The observed and uncongested variants keep scheduled departures from the
  terminal and even gaps between buses. Only the replay shows what late
  departures and pairs do.
- The nine core departures are 15 minutes apart, which is coarse for buses
  running in pairs. For the replay, the percentiles over every minute are the
  better reading.
- The window is the morning, 07:00 to 09:00. The evening peak is outside it.
- The engine works in whole minutes, as in the scheduled run.

## Accessibility in the evening window

This section went out before any evening accessibility figure was computed,
scheduled or observed. The runs that follow it have to match it.

I did not write it blind. The morning runs of the section above were finished,
and I had seen their results. From the archive I also knew that line 94 is
slow around 17:00 in both directions, and that its buses come in pairs more
often in the evening than in the morning. That is why I add the evening. This
section fixes how I measure it.

The question: what do congestion and irregular running on one line cost its
passengers between 17:00 and 19:00?

**What changes.** Only the time of day. The nine departures run every 15
minutes from 17:00 to 19:00 local time, and the minute-by-minute window covers
17:00 to 18:59. A trip may take 60 minutes, so buses running until 20:00
count. The snapshot, the service day, the hexagons, the population, the
engine, its limits and the rounding stay as in the morning.

**Runs.** Eight, all on line 94 and the service day 2026-12-14: scheduled,
observed, uncongested, and a replay of each weekday from 7 to 11 December
2026. The scheduled run reads the snapshot of 2026-12-13 as the city issued
it. The other seven read the same feed copies as the morning runs, because
each copy already holds the whole day; the SHA-256 in the manifests shows that
they match. The 30 weekdays behind the link times and the threshold of 20
trips stay too.
Between 17:00 and 19:59, every link has 20 trips or more in every hour, except
the last one in each direction, which keeps the timetable.

**Two directions of travel.** In the morning I count the residents you can
reach from your home. In the evening most people are on their way back, so I
count twice, from the same travel times:

- *Outbound*, as in the morning: the residents you can reach from a hexagon.
- *Homeward*: the residents who can reach that hexagon, leaving from their own
  within the same window. It shows how well a home is connected when people
  return to it.

Homeward is the main reading for the evening, and outbound is the one to
compare with the morning. Averaged over a whole area with resident weights,
the two are equal, because both count the same pairs of residents. They differ
only by hexagon and by part of the city. I compute performance for outbound
only, because proximity is defined from the origin.

**What I report.** The three differences of the section above, now between
evening runs only, for 30 and 45 minutes, for the mean of nine departures and
for the three percentiles. I give them for each area and by distance from the
hexagon's point to the nearest stop of line 94 in a straight line: up to 400
m, 400 to 800 m, 800 to 2,000 m, and beyond. The main figure is the
resident-weighted average up to 400 m. Next to it I give the number of
residents in hexagons that lose or gain at least 5%. The bands and the 5% come
from the morning analysis, where I picked them after the runs; here they are
fixed in advance. They cover the municipality; the urban centre gets its
averages only.

I report each replay day on its own and the mean of the five. For the replay,
the percentiles over every minute come first, because departures 15 minutes
apart can miss a pair of buses.

To compare the evening with the morning, I put the same difference from both
windows side by side, each as a percentage of its own baseline. I do not
subtract evening accessibility from morning accessibility and call the result
congestion: the timetable differs between the two windows as well.

**What would count as an answer.** I read one number: homeward, 30 minutes,
the 50th percentile, up to 400 m from the line. If replay minus observed is a
loss there on at least four of the five days and on their mean, I say that
the line ran worse for its passengers on those evenings than usual congestion
explains. Otherwise I say that five days do not show it. Either way I report
all five.

**Limits of the evening window.**

- Replay minus observed mixes two things: irregular departures and pairs, and
  how that day's traffic differed from the median of 30 weekdays. Five days
  cannot separate them. This holds for the morning as well.
- Pairs stay frequent after 19:00. The window catches them only on trips that
  started earlier.
- Homeward trips start where people live, because residents are the only
  population I have. Real evening trips start at jobs, schools and shops,
  which are more concentrated in the centre.
- Other lines keep their timetable. In the evening peak they are slowed too,
  so the difference still understates what traffic does to the corridor, and
  transfers to those lines look more reliable than they are.
- The limits of the two sections above apply here too.

## Commercial speed by mode, scheduled and observed

This section went out before I computed any commercial speed by mode, scheduled
or observed. The run that follows it has to match it.

I did not write it blind. I had already compared the running times of one bus
line, 94, with its timetable, and I had seen the archive's speed map, which you
can filter by mode. To set the rules below I counted, for two days, how many
trips the archive follows from which stop to which. I printed no running time
and no speed from that count.

The question: how fast does the timetable expect a tram, a trolleybus and a bus
to carry you, and how fast do they go?

**Commercial speed** is distance divided by time, with the time at stops
included and the wait at the terminal left out.

**The measured stretch.** I measure each trip from its second stop to its
next-to-last one. The archive cannot time whole trips. On 18 November 2026 it
gave a passage time at the last stop for none of 3,484 tram runs, 1 of 2,647
trolleybus runs and 273 of 8,912 bus runs. At the first stop, it gave one for
60% to 78% of runs, depending on the mode, and a vehicle waiting there can look
like a slow one. The stretch between the second stop and the next-to-last holds
90% of the distance between the first and last stops for trams and 93% for
trolleybuses and buses.

**Observed trips.** Passage times follow the rules under "Accessibility with
observed running times", with the 60 m, 30 m, 2,500 m and 180 s limits and the
minimum of five fixes unchanged, now for every route. A trip counts as fully
observed if it has a passage time at every stop of the stretch. Trips with
fewer than four stops are out. If two vehicles report the same trip on the same
day and both qualify, I keep the one with more fixes. A trip that crosses local
midnight is split between two day files and drops out.

**Scheduled trips.** For each fully observed trip I take the timetable of the
same `trip_id` from that day's static snapshot, over the same two stops. An
identifier missing from it is looked up in the next snapshot, as under
Preprocessing. Both speeds therefore cover the same trips and the same metres,
and an error in the distance changes both by the same percentage.

**Days.** The 21 weekdays of November 2026, 2 to 30 November. None ran a reduced
timetable, each has its own static snapshot, and the raw files are public as
version 4 of the dataset (doi:10.5281/zenodo.25096648). All hours of the day
count.

**Modes.** `route_type` in `routes.txt`: 0 for trams, 11 for trolleybuses, 3
for buses. The metro is in the timetable but not in the vehicle positions, so
it has no observed speed and stays out.

**The figure for a mode.** I add up the metres of all its fully observed trips
over the 21 days and divide by the sum of their times, once with scheduled
times and once with observed ones. Long and frequent routes weigh more, as they
do in the kilometres the network runs. The gap is observed minus scheduled, in
km/h and as a percentage of scheduled.

**What I report.** One chart: two points per mode, scheduled and observed, on
an axis that starts at zero. Next to it, a table with, for each mode:

- both speeds, the gap, and the lowest and highest daily gap of the 21 days;
- the number of fully observed trips and their share of scheduled trips;
- the median over trips of each trip's own gap, to show whether a few very slow
  trips make the result;
- the scheduled speed of all scheduled trips on the same stretch, observed or
  not, to show whether the observed ones are typical;
- both speeds for trips that pass their second stop, by the timetable, at
  07:00 to 08:59, 11:00 to 12:59 and 17:00 to 18:59.

**What would count as an answer.** I say that a mode runs slower or faster than
its timetable if the daily gap has the same sign on at least 17 of the 21 days
and the median trip gap has that sign too. Otherwise I say that November does
not show a difference. I report all three modes either way. If fewer than 80%
of a mode's scheduled trips are fully observed, I print its share beside its
name on the chart.

**Limits.**

- Modes run on different streets, with different stop spacing, and the feeds do
  not say where a vehicle has its own lane or track. A difference between modes
  describes the lines they serve and does not show what would happen if you
  swapped one vehicle for another.
- This is speed, not punctuality. A tram that leaves ten minutes late and keeps
  its running time shows no gap.
- A trip nobody observed is missing. On 4 and 18 November the rules above kept
  96% to 98% of scheduled tram trips, 87% to 88% of trolleybus trips and 92% to
  93% of bus trips. The archive cannot tell a cancelled trip from one whose
  tracker was off.
- Time at stops is part of both speeds. The timetable gives one time per stop,
  so I cannot separate boarding from driving. A driver who waits at a stop to
  get back on schedule lowers the observed speed.
- Timetable times are mostly whole minutes: 96% of the stop times on
  18 November. One trip can be off by up to a minute. I expect the rounding to
  cancel out over thousands of trips.
- Positions arrive every 45 seconds, and a passage time is an interpolation
  between two of them.
- The first and last links are missing, and with them the streets around the
  terminals.
- The mode is that of the route. If a bus replaces a tram under the tram's
  `trip_id`, it counts as a tram.
- One month, weekdays only. It says nothing about weekends or other seasons.

**Added after the first run, 24 December 2026.** Once I had the November
figures I found three things the text above leaves out. No rule changed, and
neither did a figure.

- A trip that starts after midnight counts on the date it ran, although it
  belongs to the timetable of the day before. On a Monday that is Sunday's
  timetable, so the trip counts as observed without being among Monday's
  scheduled trips. Of 291,508 fully observed trips over the 21 days, 187 are
  not in their date's timetable, 186 of them on the five Mondays.
- Where a position fits several places on the route, I take the one nearest to
  the previous fix. On 18 November that put a fix behind the closest point of
  the route by a median of 10 m for trams, 39 m for trolleybuses and 40 m for
  buses. The lag applies at both ends of the stretch, so I expect most of it to
  cancel out. I have not measured what is left.
- On 13 November the archive has no positions for 186 seconds, from 09:22:46 to
  09:25:52 UTC. A trip that passed a stop of its stretch in that gap drops out.

**Added after a review of the report, 24 December 2026.** Three more points. No
rule changed, and neither did a figure.

- The feed sets `timepoint` to 0 on every row of `stop_times.txt`, in all 30
  November snapshots. In GTFS that marks the times as approximate, and they may
  be interpolated between other stops. I compare vehicles with the times as
  published.
- The 96% of whole-minute times above includes the metro. For trams,
  trolleybuses and buses all stop times are whole minutes, in all 30 November
  snapshots.
- I reran 18 November and took the closest point of the route where a position
  fits several places. The gaps went from -0.98 to -1.00 km/h for trams, from
  -1.72 to -1.71 for trolleybuses, and stayed at -1.82 for buses. The published
  figures keep the rule above.

## Integrity and provenance

Each day's archive file ships with a manifest (`scripts/generate_manifest.py`)
carrying SHA256 checksums of the data and heartbeat files, a breakdown of
successful, empty and failed polls, and a gap analysis. With it you can check
that a published file matches what the collector wrote, and see where
coverage is incomplete and why, instead of taking completeness on trust.

## Known limitations

I would rather name these myself than leave you to find them:

- A "typical weekday" is only as deep as the schedule period it sits in, and
  the periods are far from equal. The aggregation run on 2026-10-10 holds 30
  weekdays across five periods:

  | Period | Weekdays | (segment, timeslot) bins | On one observation | On three or more | Segments, aggregation | Segments, map |
  |---|---:|---:|---:|---:|---:|---:|
  | 27 to 28 Aug | 2 | 572,109 | 49.83% | 21.13% | 24,365 | 18,499 |
  | 31 Aug to 4 Sep | 5 | 837,130 | 19.72% | 62.37% | 28,872 | 27,138 |
  | 8 to 11 Sep | 4 | 788,481 | 21.85% | 57.47% | 26,664 | 25,426 |
  | 14 Sep to 2 Oct, 8 to 9 Oct | 16 | 1,196,808 | 10.44% | 81.05% | 35,511 | 35,078 |
  | 5 to 7 Oct | 3 | 780,628 | 27.35% | 48.26% | 26,686 | 25,103 |

  The map column counts what survives the web export's two-sample threshold,
  which drops every single-observation bin. Splitting by period buys medians
  that mean something at the cost of thinner ones: each timetable change
  starts a period from nothing, and it fills only for as long as the
  timetable holds. The period from 14 September is the first with a base
  worth the name, and the first that is not one run of dates: the feed left
  its timetable for a three-day variant from 5 to 7 October and returned to
  it on the 8th, and the second bullet below explains how those days found
  their way back. Every figure in the table moves as the archive grows; the
  per-period counts ship in `typical_weekday.json`.
  The first day of the archive, 2026-08-27, covers 52.45% of its calendar
  day, because collection began at 11:07 local. The web export's own
  `manifest.json` flags it as incomplete, so a reader meets the caveat there
  too. Days still being collected stay out of the aggregate: their local copy
  reaches only as far as the last pull, so folding one in would give a median
  that changes under a reader who re-runs the pipeline an hour later.
  The first three periods fall inside the school summer holiday. Bulgaria's
  school year opened on 15 September 2026, and the feed's weekday timetable
  stepped from 14,991 scheduled trips to 16,628 the Monday before. Compare a
  summer period with an autumn one as two timetables, not as one network on
  two dates.
- The 0.5% and 80% thresholds rest on one feed, and the archive now bounds
  both from both sides. Every day below is read against the snapshot in
  force on it, as the pipeline reads it.
  The 80% one has room. Against a median of 16,662 scheduled trips over the
  32 archived weekdays, the two reduced-service days reach 60.85% (7
  September, 10,138 trips) and 63.84% (22 September, 10,637), and the
  lightest ordinary weekday 87.67% (27 August, 14,608). Any threshold
  between 63.84% and 87.67% excludes the same two days. Both line up with
  Bulgarian public holidays: Independence Day on 22 September, and
  Unification Day, which fell on Sunday 6 September.
  The 0.5% one sits on its lower edge. Through September the agency adjusted
  the school timetable in small steps, and against 14 September, the
  period's first day, later weekdays moved by 34 to 82 trips. 18 September
  reached 82 of 16,628, 0.49%, against a limit of 83.1 trips. Any threshold
  below 0.49% splits that period on 18 September, and exact signatures would
  cut it into seven. Every boundary between periods sits at 2.18% or above,
  each measured against the outgoing period's first day: 2.18% on 5 October,
  3.01% on 8 September, 4.07% on 31 August and 11.52% on 14 September. The
  return on 8 October bounds the threshold from above as well. It moved
  1.94% against the variant's first day, so a threshold of 1.94% or more
  keeps it in the variant's period and never hands it back to 14 September.
  The evidence puts the threshold between 0.49% and 1.94%, and
  0.5% clears the lower edge by about one trip. I set 0.5% before September
  supplied that edge, when no day inside a period had moved at all, and I
  have not moved it since seeing where the edge fell. An agency adjusting
  its timetable in steps this size, this often, needs a different rule, not
  a different number. Both thresholds are recorded in `typical_weekday.json`
  next to the results they produced.
- A timetable that comes back rejoins its period, so a period's first and
  last dates do not tell you which days it holds. From 5 to 7 October the
  feed ran a three-day variant: route A117 appears with 192 trips, TM22
  drops from 377 trips to 342 and TM56 from 98 to none. On 8 October every
  route's trip count returned to what it was on 29 September, down to the
  same signature key, `97e87337807c86bd`, 37 trips (0.22%) from the
  14 September reference. Until 2026-10-10 the pipeline compared each day
  only with the first day of the period it was in, so the run of 2026-10-08
  gave 8 October a period of its own: one weekday and 12,778 drawn segments,
  against fourteen weekdays and 34,303 segments for the same timetable a
  period earlier. The rule above now hands 8, 9 and 12 October back to the
  14 September period, which spans 14 September to 12 October and holds 17
  weekdays, 35,319 segments on the map. The three variant days inside that
  span belong to their own period. Take a period's days from
  `days_in_median_mon_fri` in `typical_weekday.json`, not from its first and
  last dates; the map's period menu gives the span next to the number of
  weekdays for the same reason.
- The schedule period key cannot see a pure retiming. Two timetables that
  move departure times around while leaving every route's trip count
  unchanged hash to the same key, so their days would pool into one median
  the way every day did before the split existed. Catching that needs
  `stop_times.txt`, 45.8 MB unpacked against `trips.txt`'s 3.2 MB, re-read for
  every archived day on every scheduled fetch, an order of magnitude more
  work than the `trips.txt` read the current key costs. I have not observed
  a retiming-only change in this feed. If one turns up, the key gets
  extended; until then this is the boundary of what the split detects.
- The GTFS-RT feed carries no metro, so findings from this archive describe
  surface transport.
- Interpolated speed carries uncertainty proportional to the polling
  interval. A short, sharp speed change between two snapshots is lost.
- The feed has gaps from time to time (dropped connections, empty
  responses). I log them and leave them as gaps, with nothing filled in or
  estimated over.
- The bounding-box filter can lose data at its edges by construction, even
  with the box derived from the network's own extent. Each day's manifest
  publishes the observed drop-out-of-bbox rate, so the loss is a number you
  can read. So far that number is zero: of the 28,845,105 vehicle positions
  the feed reported between the corrected box coming into force
  (2026-08-28 17:04 local) and the end of 2026-10-08, not one fell outside
  it. The
  filter is insurance against a documented failure mode of GTFS-RT feeds,
  and on this feed it has not yet had anything to catch.
- That risk was realised at the start of the archive. The box in force
  until 2026-08-28 17:04 local time was hand-picked and narrower than the
  network on all four sides: checked against the 2026-08-27 static
  snapshot, it excluded 281 of the feed's 4,468 stops (6.29%) and 83,664 of
  its 785,972 shape points (10.64%), so vehicles serving the outlying
  settlements were discarded as the teleport artifact the filter exists to
  catch. The filter drops a record before it reaches disk, so nothing
  survives to reconstruct: 2026-08-27, and 2026-08-28 up to that hour, are
  incomplete at the edges of the network and cannot be repaired. The box in
  use since (lat 42.45 to 42.90, lon 23.03 to 23.66) contains every stop and
  shape point in that snapshot, whose own extent is lat 42.4788 to 42.8546,
  lon 23.0778 to 23.6075.
  The bias does not stop at those two raw days, but where it reaches the
  median it reaches only the period those days sit in. In the 27-28 August
  export, 223 of 18,499 segments (1.21%) have at least one endpoint outside
  the old box, and they could only be sampled after 17:04 on 28 August: 621
  bins, 0.22% of that period's 287,024, at a mean n_samples of 2.20 against
  2.91 for segments inside the old box. The five-day period (2026-08-31 to
  2026-09-04) was collected under the corrected box from its first minute, so
  the old one thins nothing in it. Its peripheral segments are thinner all
  the same: 2,236 of 27,138 (8.24%) reach outside the old bounds and average
  3.45 samples per bin against 5.17 inside. The same five weekdays stand
  behind both figures, so that second gap measures how much traffic the
  periphery carries, not what the filter removed. Reading it as bbox damage
  would be answering a question about one object with a number taken off
  another. The per-bin `n_samples` field has always let a reader see either
  one.
- Coverage is measured against calendar-day boundaries in local time,
  using the collector's configured poll interval as the denominator rather
  than the interval observed in the data. An earlier version measured from
  the first record to the last one and derived its own baseline interval,
  which inflated coverage on days where collection started late and could
  not have detected a collector polling at half its configured rate.
- The feed reports vehicle speed in km/h, in a field that GTFS-RT specifies
  as metres per second. Over the 29,762,446 records archived from
  2026-08-27 to 2026-10-08 the values have a median of 17 and a p99 of 57,
  which as m/s would put a city bus at a 61 km/h median. The maximum, 211,
  is one report from a bus on route A46 on 28 August, served in two
  consecutive polls under the same vehicle timestamp; 29 records exceed 100.
  Every value was a whole number through 30 September. In October the only
  exceptions are 1,520 records from one vehicle, `A2080`, on 1, 2, 3 and 5
  October, which carry one decimal place. Published figures treat the
  field as km/h. That reading comes from the data; the feed publisher has
  stated nothing about it.
- Speed derived from consecutive positions and the feed's own speed reading
  disagree by a median of 9.14 km/h over 29.1 million paired readings, with
  14.7% of samples differing by more than 20 km/h, as of the run on
  2026-10-08. The figure is recomputed over the whole archive on every run
  and published in `validation_vs_feed_speed_ms`, so it moves as the archive
  grows: it read 9.3 when the archive held twelve days and 9.19 at 15.0
  million readings. The two measure different things, an average over the
  polling interval against an instantaneous reading, so the archive
  publishes both and reconciles neither.
- The feed populates no bearing field at all, in none of the 29,762,446
  records to 2026-10-08, so direction of travel comes from the trip's
  shape_id in GTFS Static. direction_id, the usual field for this, is empty
  for every trip in the feed.
- The agency rebuilds GTFS Static every day. The member timestamps inside
  the zip put the build at 03:33 local time, identical to the second in the
  snapshots dated 2026-08-27, 2026-08-31 and 2026-09-01, and each
  snapshot's `feed_start_date` equals its own build date. The contents
  differ from one day to the next well past the dates: between 2026-08-31
  and 2026-09-01, `trips.txt`, `stop_times.txt`, `shapes.txt`, `routes.txt`,
  `stops.txt` and `calendar_dates.txt` all changed, while `agency.txt`,
  `transfers.txt`, `translations.txt`, `pathways.txt`, `levels.txt` and
  `fare_attributes.txt` were byte-identical. `feed_version` reads `1.0` in
  all 41 snapshots collected to 2026-10-09, which makes it useless for
  telling one version from another. Each processed day is matched to the latest static
  snapshot dated on or before it, and where that date is the day's own and
  holds several captures, to the first of them — the feed the day started
  under, with the later captures reachable as the fallback described below.
  That date reflects when this archive observed the agency serving the feed,
  and the publisher's own `feed_start_date` is recorded alongside it so the
  two can be checked against each other. No single snapshot fits the whole archive: processing
  2026-08-31 against the snapshot dated 2026-08-27 rejects 26,289 records
  (7.013%) as unmatched to any known trip; against the snapshot dated
  2026-08-31 itself, 64 records (0.017%). Both figures come from the same
  copy of that day's file, taken while collection for the day was still
  running, so the percentages are of a partial day. Against that same
  2026-08-31 snapshot, 2026-08-27 and 2026-08-28, both complete days,
  together lose 2.342%.
  Of the 32 `shape_id`s the 2026-08-31 republish changed underneath (see
  Aggregation), 20 were observed under two distinct geometries in the median
  built from 2026-08-27, 2026-08-28 and 2026-08-31. The edge case is already
  here in the days collected so far. Per-day reject counts are kept in the
  output next to the archive-wide total, so a stale snapshot shows up as one
  day's count climbing instead of being averaged away against every other
  day.
- Snapshots are captured on a schedule from 2026-09-01
  (`scripts/archive_static_feed.py`, hourly since 2026-09-03 and daily at
  05:00 UTC before that), saving a dated copy only when the contents
  changed, so the runs between midnight and the agency's 03:33 build write
  nothing. Before that I
  took snapshots by hand, and the archive holds none for 2026-08-28,
  2026-08-29 or 2026-08-30. The agency serves the current build and keeps no
  history, so those three cannot be recovered: each of those days is
  processed against the snapshot dated 2026-08-27, and any geometry or
  schedule change the agency made inside that window is attributed to the
  older shape. Of the 32 `shape_id`s whose geometry differs between the
  2026-08-27 and 2026-08-31 snapshots, an unknown share changed during those
  three unobserved days rather than on the 31st. The gap costs more than
  geometry: the records rejected on 2026-08-29 and 2026-08-30 carry trip
  identifiers minted by a build in that window. Where the next snapshot on
  record turned out to hold them after all, they now resolve against it
  (see the next bullet), which recovers route 30; route 10's identifiers
  appear in no snapshot this archive holds and it stays absent from the
  processed output for both days (see Preprocessing for the full trace).
- A feed republished in the middle of a day is not in that day's own
  snapshot. On 2026-09-02 the agency renumbered 157 trips of four routes at
  around 11:00 local, hours after that day's capture, and the real-time
  stream switched to the new identifiers at once: 10,166 records, 1.4% of
  the day, matched no trip in the feed the day is scored against. For trip
  identifiers the day's own snapshot does not know, the pipeline now falls
  back to the next snapshot chronologically, and only for those; wherever
  the day's own feed has an answer, that answer stands. The day breakdown
  in `typical_weekday.json` records which snapshot was used as the fallback
  and how many trips and records came from it, so a day resolved partly
  against a later feed says so. This does not make the fallback feed the
  right one for that day — it is the nearest evidence of a build this
  archive never captured, and a renumbering it does not carry stays
  unresolved. To 2026-10-08 the fallback has fired on four days: 48 trips
  each on 2026-08-29 and 2026-08-30, 157 on 2026-09-02, and 60 trips with
  3,258 records on 2026-10-07.
- A slower-than-usual mark describes the network at peak, not one segment.
  Splitting the 31 August to 4 September period in half and computing each
  half's baseline on its own, a single mark reproduced in 36.9% of cases. I
  have not re-measured that on a longer period. Read the marks in
  aggregate — which corridors light up, in which slots — and not as evidence
  about the segment under the cursor. They are also denser where the archive
  is denser: 18,993 of the 34,303 drawn segments of the 14 September to 2
  October period clear the 15-slot gate, the rest carry no baseline and can never be marked, so an unmarked
  segment may mean "not slower than usual" or "not enough observations to
  say".
- Accessibility describes the timetable, not the service as it ran. A late or
  cancelled bus does not show in it.
- Its population figures are from the 2011 census. Neighbourhoods built since
  then are undercounted, and 21,273 of the 90,897 address records carry no
  count at all; the source does not say why. I found no newer counts per
  building under an open licence.
- It covers one weekday and the morning peak only, and its only destinations
  are other residents: not jobs, schools or hospitals.
- Suburban trains are missing, because the city's feed does not carry them.
  Areas with a train stop may come out worse than they are.
- The engine drops trips that end with a walk of more than 2,000 m from the
  last stop, which lowers the 45-minute figure where stops are far apart.
- Walking follows OpenStreetMap as of the download date and ignores slopes. It
  also ignores the stairs and passages of metro stations, so a metro trip
  comes out somewhat faster than it is.
- At the edge of the urban centre, a hexagon belongs inside or outside as a
  whole by its centre point, while proximity counts address by address.
- The urban centre boundary comes from Eurostat under terms that allow
  non-commercial use with acknowledgement: "Data source population grid
  information: Eurostat, EFGS."

## Versioning

Archive releases run on a fixed cadence, decoupled from findings: a first
release covering 27 August to 2 September 2026, then one per calendar month,
starting with 3 to 30 September. Each version holds only its own days, so a
result that spans two months cites two versions. Each is versioned and
citable on its own, apart from whatever analysis cites it.
