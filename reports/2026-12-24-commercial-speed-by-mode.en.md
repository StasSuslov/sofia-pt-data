# Sofia's trams, trolleybuses and buses all ran slower than their timetable on November weekdays

*Published 2026-12-24. Data: the 21 weekdays from 2026-11-02 to 2026-11-30,
291,508 trips followed from their second stop to their next-to-last one.*

**The question.** How fast does the timetable expect a tram, a trolleybus and
a bus to carry you, and how fast do they go?

**The answer.** All three ran slower than planned, on each of the 21 days.
Trams made 14.96 km/h against 15.92 in the timetable (6.0% slower),
trolleybuses 15.40 against 17.01 (9.5%), buses 19.84 against 21.55 (7.9%). At
those speeds a 5 km ride takes 1.2 minutes longer than planned by tram or bus,
and 1.8 minutes longer by trolleybus. In the evening rush the gap for buses
and trolleybuses is about twice the midday one. For trams it grows by 0.15
km/h.

![Scheduled and observed commercial speed by mode, November 2026](figures/2026-12-24-commercial-speed.svg)

Commercial speed is distance divided by time, with the time at stops included
and the wait at the terminal left out.

## What this report cannot tell you

I published [the
method](../METHODOLOGY.md#commercial-speed-by-mode-scheduled-and-observed)
before I computed any of these speeds. After the run I added dated notes on
details it had left out; no rule and no figure changed. These limits come
first because they decide how far you can take the numbers.

- **Each mode has its own streets.** Trams, trolleybuses and buses run on
  different ones, with different stop spacing, and the feeds do not say where
  a vehicle has its own lane or track. The numbers describe the lines each
  mode serves. They do not tell you what a tram would do on a bus route.
- **This is speed. Punctuality is a separate question.** A tram that leaves
  ten minutes behind and keeps its running time shows no gap here.
- **The gap does not name its cause.** Streets can be too slow for the
  timetable, boarding can take longer than planned, or the timetable can be
  too tight for both. This data shows the size of the gap and does not say
  which of these made it.
- **The timetable calls its own stop times approximate.** The feed sets
  `timepoint` to 0 at every stop, which in GTFS means the time is approximate
  and may be interpolated between other stops. I compare vehicles with the
  times as published.
- **The ends of each line are missing.** The archive rarely times the last
  stop, and a vehicle waiting at the first one can look like a slow one. I
  measure from the second stop to the next-to-last, so do not set these speeds
  beside figures taken from terminal to terminal.
- **Some trips are missing.** I count a trip only if the archive has a time
  for each stop of the stretch: 95.6% of scheduled tram trips, 87.3% of
  trolleybus trips, 92.2% of bus trips. The archive cannot tell a cancelled
  trip from one whose tracker was off. The trips I kept are planned at almost
  the same speed as all scheduled trips, as the first table shows. That does
  not tell you how the missing trips ran.
- **The mode is that of the route.** A bus that replaces a tram under the
  tram's trip number counts as a tram.
- **Stops and driving are one number.** The timetable gives one time per stop,
  so I cannot separate boarding from traffic. A driver who waits at a stop to
  get back on schedule lowers the observed speed.
- **Times are approximate.** Positions arrive every 45 seconds and I
  interpolate between them. The timetable times of all three modes are whole
  minutes. I expect the rounding to cancel out over thousands of trips, but do
  not judge a single trip by this. Where a position fits several places on a
  route, my rule for choosing one puts the vehicle back by a median of 10 m
  for trams and about 40 m for trolleybuses and buses (18 November). Taking
  the closest point instead moved the gaps of that day by at most 0.02 km/h.
- **One month, weekdays only, no metro.** The metro is in the timetable but
  not in the vehicle positions.

## The figures

Speeds are in km/h. A negative gap means slower than the timetable.

| | Trams | Trolleybuses | Buses |
|---|---:|---:|---:|
| Scheduled | 15.92 | 17.01 | 21.55 |
| Observed | 14.96 | 15.40 | 19.84 |
| Gap | -0.96 (-6.0%) | -1.61 (-9.5%) | -1.71 (-7.9%) |
| Smallest daily gap | -0.76 (26 Nov) | -0.99 (2 Nov) | -0.99 (2 Nov) |
| Largest daily gap | -1.62 (30 Nov) | -2.04 (3 Nov) | -2.06 (30 Nov) |
| Median gap of a single trip | -0.76 | -1.15 | -0.94 |
| Trips observed | 70,464 | 48,532 | 172,512 |
| Share of scheduled trips | 95.6% | 87.3% | 92.2% |
| Scheduled speed, all scheduled trips | 15.94 | 17.05 | 21.73 |

The method set the bar in advance: I call a mode slower than its timetable if
the daily gap is negative on at least 17 of the 21 days and the median trip
says the same. Each mode has 21 out of 21, and a negative median.

The median trip loses less than the total does, for buses about half as much.
The total divides all the metres by all the hours, so long trips and slow
trips weigh more in it.

Two dates stand out. On 2 November, the last day of the school autumn break,
trolleybuses and buses came closest to their timetable. On 30 November trams
and buses fell furthest behind it, and trolleybuses came within a hundredth of
their worst day. I do not know what happened on the 30th. The archive also
followed fewer trips that day: 89.9% of the scheduled trams, 83.7% of the
trolleybuses and 86.7% of the buses.

## Rush hour

Trips are grouped by the hour at which the timetable has them pass their
second stop.

| | | Scheduled | Observed | Gap | Trips |
|---|---|---:|---:|---:|---:|
| Trams | 07:00 to 08:59 | 15.67 | 14.67 | -1.01 (-6.4%) | 8,171 |
| | 11:00 to 12:59 | 15.62 | 14.66 | -0.97 (-6.2%) | 8,135 |
| | 17:00 to 18:59 | 15.56 | 14.44 | -1.12 (-7.2%) | 8,170 |
| Trolleybuses | 07:00 to 08:59 | 16.72 | 14.51 | -2.21 (-13.2%) | 5,847 |
| | 11:00 to 12:59 | 16.70 | 15.21 | -1.49 (-8.9%) | 5,577 |
| | 17:00 to 18:59 | 16.51 | 13.79 | -2.72 (-16.5%) | 5,457 |
| Buses | 07:00 to 08:59 | 21.16 | 18.38 | -2.79 (-13.2%) | 21,536 |
| | 11:00 to 12:59 | 21.14 | 19.82 | -1.32 (-6.2%) | 19,219 |
| | 17:00 to 18:59 | 21.16 | 18.19 | -2.98 (-14.1%) | 20,151 |

I took each gap before rounding, so it can differ by 0.01 from the two speeds
beside it.

Read the scheduled column for buses: 21.16, 21.14, 21.16. The timetable plans
the same speed at eight in the morning, at noon and at six in the evening. On
the street buses lose about 1.5 km/h between midday and either rush hour, and
the whole loss goes into the gap.

The three windows could hold different mixes of lines, which would make that
column a coincidence. So I compared like with like on each of the 21 days:
trips over the same route shape with the same stops, planned time in each rush
hour against midday. Over all such trips of a day together the difference
stays under 1% for each mode, morning and evening. Rush-hour trips with no
midday trip to match drop out, at most 3.5% of a mode's trips in one window. I
made this check after the run, and it is not part of the published method.

Trams lose about the same in all three windows. Their own track may be part of
the reason, but the feeds do not mark it, so I cannot test that here.

## What I am claiming, and what I am not

In November 2026, on weekdays, Sofia's trams, trolleybuses and buses took
longer between their second and next-to-last stops than the timetable allows.
For buses and trolleybuses the gap grows at rush hour, when the timetable
allows almost no more time than at midday.

I am not claiming that anyone is at fault, that one mode is better run than
another, or that the timetable should change.

## Check it yourself

One script, [`scripts/commercial_speed.py`](../scripts/commercial_speed.py),
draws the figure and prints every number in both tables:

```sh
python3 scripts/commercial_speed.py data/sofia \
    reports/figures/2026-12-24-commercial-speed.svg \
    --start 2026-11-02 --end 2026-11-30
```

The script needs the November day files in `data/sofia/` and the static
snapshots in `data/sofia/static/`. It does not print the comparison of rush
hour with midday on the same routes. To repeat that one for a day, take the
trips in service from its static snapshot, group them by `shape_id` and stop
sequence, and compare the mean planned time over the measured stretch in each
rush-hour window with the midday mean of the same group, weighting the groups
by their rush-hour trips.

- **Method:**
  [METHODOLOGY.md](../METHODOLOGY.md#commercial-speed-by-mode-scheduled-and-observed),
  section "Commercial speed by mode, scheduled and observed"
- **Raw data:**
  [10.5281/zenodo.25096648](https://doi.org/10.5281/zenodo.25096648), version
  4 of the dataset, November 2026. CC BY 4.0 for the vehicle positions, CC
  BY-SA 4.0 for the static snapshots
- **Map:** https://stassuslov.github.io/sofia-pt-web/

Feed data comes from Sofia's open data portal
([urbandata.sofia.bg](https://urbandata.sofia.bg)), published by Sofia Urban
Mobility Centre. The feeds carry different licences: CC BY 4.0 for the
realtime vehicle positions, CC BY-SA 4.0 for the static schedule and
everything derived from it, this report's figure included. See
[METHODOLOGY.md](../METHODOLOGY.md) for what the portal states. Errors in this
report are mine. If you find one, I would like to know.
