# Seven weeks into the school year, both of Sofia's peaks hold, and October widened them

*Published 2026-11-07. Data: typical weekday over two timetable periods,
2026-09-14 to 2026-10-12 (17 weekdays, "the September period") and
2026-10-13 to 2026-10-30 (14 weekdays, "the October period"). This repeats
[the report of 2026-09-21](2026-09-21-school-week-repeat.en.md), which
measured the first school week and promised the same run once a month of
term weeks was in the archive. Same script, same method.*

**The question.** On a typical Sofia weekday, how much slower does the
surface network run at rush hour than at midday? The first report answered
it on a holiday week, the second on the first five days of term. This one
asks it of the term after it settled.

**The answer.** Over the seventeen weekdays of the September period, the
morning peak runs 0.38 km/h under midday and the evening peak 0.89 km/h
under it. Over the fourteen weekdays of the October period the gaps are 0.50
and 1.11. On the 7,213 segments both periods measure at all three times, the
morning gap went from 0.40 to 0.58 km/h and the evening gap from 0.91 to
1.15. The second report's finding holds with more than three times as many
days behind it: Sofia has a morning peak, and an evening peak more than
twice its size. October made both deeper, and this data cannot say why.

## What this report cannot tell you

The method is published in full and predates this result:
[METHODOLOGY.md](../METHODOLOGY.md). These limits come out of it, and I
would rather you read them before the finding than after.

- **October changed three things at once.** On 13 October the agency
  switched to a timetable of 16,465 to 16,478 trips a weekday, about 1%
  fewer than the 16,626 to 16,710 of the September period, and 138 routes
  on its first day against 137 on the September period's. On 25 October the
  clocks went back. Slots
  are local time, so in the last five of October's fourteen days every slot
  sits an hour later against the sun than in the first nine. And the days
  kept shortening through both periods. Nothing in this data separates the
  three, or any of them from traffic. Read the October column as what
  October did.
- **Neither period is a calendar month.** The pipeline cuts the median where
  the timetable changes, not where the month does. The September period runs
  from 14 September to 12 October with two gaps. 22 September, a public
  holiday, ran fewer than 80% of a weekday's trips and the pipeline dropped
  it. From 5 to 7 October the agency ran 16,722 trips over 139 routes, more
  than the 0.5% tolerance away from the period's reference day, so those
  three days form a median of their own and appear in neither column here.
  Monday 14 September ran term service before the schools opened on the
  15th, so 16 of the September period's 17 days are school days. All
  fourteen October days are. The October period closes on 30 October, the
  last school day before the autumn break of 31 October to 2 November.
- **One period sits on the grouping edge, the other does not.** The
  September period still holds together by 1.1 trips: its largest churn
  against the reference day is 82 trips, against a tolerance of 83.1. In the
  October period the largest churn is 51, against a tolerance of 82.3.
- **Weather, roadworks and everything else on the street are missing from
  this pipeline.** The one control I have is still the pair of holiday weeks
  from the second report: between the week of 31 August and the week of 8
  September, with no school and 84 trips a day between their timetables, the
  same segments moved 0.05 km/h at 08:00, 0.26 at 17:15 and 0.30 at 18:00.
  That is the drift I can see between two weeks with nothing known changing.
  It bounds one pair of weeks, not every pair.
- **The effect is smaller than the error of one measurement.** I derive
  speed from how far a vehicle moved between two position reports, 45
  seconds apart when the feed behaves. Checked against the speed field the
  feed itself sends, the median disagreement is 9.05 km/h over the archive's
  50.1 million paired readings. The second report quoted 9.19 over 15.0
  million; the number moves as the archive grows, which is why it carries
  its population. A difference of half a km/h survives it only because
  thousands of segments and more than a dozen days sit underneath it. Read
  it as a statement about the network, never about your trip this morning.
- **The line in the figure does not compare with the second report's
  line.** A segment enters the profile at a slot once it has two
  observations there, and seventeen days put more segments over that floor
  than five. The September period counted 26,807 segments when the second
  report ran on its first five days, and counts 35,319 now. Its midday
  median moved from 17.96 to 19.05 km/h and its daytime range from 2.92 to
  2.35. The population under the line changed, so the height of the line is
  no evidence about the street. I compare across periods segment by
  segment only, as the tables below do.
- **Most of the network is thin.** The daytime paired comparisons run on
  11,088 to 11,858 of the October period's 31,931 segments and on 12,251 to
  13,066 of the September period's 35,319. The month-over-month rows run on
  9,878 to 10,700 segments per hour, out of the 25,097 the two periods share.
- **The night row is the weakest number here.** It rests on 1,911 segments
  in October and 2,165 in September carrying both a night and a day median,
  out of 24,467 and 26,454 observed during the day.
- **The data sits in three versions of the dataset.**
  [Version 3](https://doi.org/10.5281/zenodo.24986360) covers October: the
  five October days of the September period and the whole October period. It
  came out on 2026-12-08, a month after this report, and until then you could
  not download that part.
  [Version 2](https://doi.org/10.5281/zenodo.23266354) covers 3 to 30
  September. The holiday week of 31 August starts in
  [version 1](https://doi.org/10.5281/zenodo.22285129), which ends on 2
  September.
- **No metro.** Sofia's metro does not appear in the real-time feed at all.
  Everything here is trams, trolleybuses and buses.

## The profile

![Median speed by time of day, 2026-10-13 to 2026-10-30](figures/2026-11-07-daily-profile.svg)

The figure draws the October period. Between 07:00 and 19:00 the median
speed moves between 17.41 and 19.79 km/h, a range of 2.37 km/h. The
September period, through the same script, moves between 17.69 and 20.04,
a range of 2.35. October's slowest quarter hour is 17:30 at 17.41 km/h, with
17:00 and 17:15 at 17.46 just above it. In the September period the slowest
is 17:15.

The morning low comes at 07:45, 17.85 km/h, and the line is back over 19
km/h by 09:00. Midday sits at 19.00. The evening trough lasts longer: under
18.2 km/h from 16:30 to 18:00, back over 19 by 18:45.

## The same segments, at two times of day

A network median at 08:00 and a network median at 12:00 describe different
populations of street, so the difference between them mixes the time of day
with which streets happened to be running. Every comparison below pairs a
segment against itself. A segment reading exactly 0 km/h on either side
drops out, between 6 and 94 of them per row.

Each cell gives the median per-segment difference, the share of segments
slower at the first of the two times, and how many segments carry both.

| Comparison | September period | October period |
|---|---|---|
| 08:00 against 12:00 | 0.38 km/h slower, 54.7%, 12,552 | 0.50 km/h slower, 56.0%, 11,286 |
| 17:15 against 12:00 | 0.89 km/h slower, 60.7%, 12,251 | 1.11 km/h slower, 62.7%, 11,088 |
| 17:15 against 08:00 | 0.45 km/h slower, 55.2%, 13,066 | 0.57 km/h slower, 56.5%, 11,858 |
| Night against day | 1.21 km/h faster at night, 38.2%, 2,165 | 1.42 km/h faster at night, 37.5%, 1,911 |

The holiday week of 31 August gave 0.04 km/h faster at 08:00, on 49.5% of
segments, and 0.39 km/h slower at 17:15. The second report, on the first
five days of the September period, quoted 0.24 and 0.96. Those five days
now sit inside a seventeen-day median over more segments, so 0.24 and 0.38
describe two different objects, and the second number does not correct the
first.

The spread between segments still dwarfs every number in the table. The
middle half of October's morning comparison runs from 3.34 km/h slower to
1.81 km/h faster, and of its evening comparison from 4.33 slower to 1.18
faster. The piece of street tells you more than the time of day.

Each period pairs its own segments, so the 12,552 and the 11,286 are not the
same streets. On the 7,213 segments carrying a non-zero median at 08:00,
12:00 and 17:15 in both periods, the morning gap goes from 0.40 km/h to 0.58
and the evening gap from 0.91 to 1.15. The share slower in the morning goes
from 55.0% to 57.2%, in the evening from 62.0% to 64.1%. October's wider gaps
are on the same streets.

## The same segments, a month apart

Segment keys address geometry by content, so a segment keeps its identity
through a timetable change. The right column runs on the 25,097 segments the
September and October periods share, each row on those carrying a median at
that time in both: 9,878 to 10,700 per hour, 18,312 for the daytime window,
3,101 for the night. The other two columns repeat the second report's
comparisons on today's aggregate. The left is the holiday pair, 7,175 to
7,608 segments per hour, 17,415 for the day, 2,057 for the night. The middle
is term arriving, now with the September period's full seventeen days: 7,631
to 8,045 per hour, 17,370 for the day, 2,106 for the night.

| Time of day | 8 Sep week minus 31 Aug week | September period minus 8 Sep week | October period minus September period |
|---|---|---|---|
| 07:00 | +0.02 | -0.38 | -0.12 |
| 08:00 | -0.05 | -0.42 | -0.09 |
| 09:00 | -0.05 | +0.05 | -0.01 |
| 12:00 | -0.05 | -0.10 | +0.04 |
| 14:00 | -0.14 | -0.29 | -0.02 |
| 17:15 | -0.26 | -0.41 | -0.13 |
| 18:00 | -0.30 | -0.31 | -0.27 |
| 19:00 | +0.03 | -0.22 | -0.31 |
| 07:00 to 18:45 | -0.08 | -0.12 | -0.06 |
| 00:00 to 03:45 | -0.08 | +0.07 | +0.14 |

Values are km/h, and a negative number means the later period is slower.

The middle column is the second report's school-week column with twelve more
days in it, and it kept its shape. 08:00 moved 0.42 km/h where the five-day
week showed 0.44, 17:15 moved 0.41 where it showed 0.48, and midday 0.10.
Term cost the morning and the evening most, and the night nothing.

The right column sets October against the term weeks before it. Through the
morning and midday it moves about as much as the holiday pair did: 0.09 km/h
at 08:00 against 0.05, 0.04 at noon against 0.05. It moves in the evening.
18:00 lost 0.27, the same size as the holiday pair's 0.30 at that hour, and
19:00 lost 0.31, where the holiday pair moved nothing. A later evening rush,
the clock change, shorter days and the weather all fit that shape, and this
data does not tell them apart.

Medians of differences do not add. The right column's 0.09 at 08:00 and
0.04 at noon need not sum to the 0.18 km/h by which October's morning gap
widened on the shared segments: each figure is a median over its own set.

## Slow at eight, slow at noon

If rush hour made the network slow, the slow segments would recover during
the day. Most of them still do not.

| Under this speed at 08:00 | September period | Still under it at 12:00 | October period | Still under it at 12:00 |
|---|---|---|---|---|
| 10 km/h | 2,247 of 12,552 (17.9%) | 55.9% | 2,079 of 11,286 (18.4%) | 54.7% |
| 15 km/h | 4,934 (39.3%) | 74.3% | 4,498 (39.9%) | 73.1% |
| 20 km/h | 7,583 (60.4%) | 84.8% | 6,899 (61.1%) | 85.0% |

Each period's rows run on the same segments as its 08:00 against 12:00 row
above. The two periods give the same answer: close to one segment in five
crawls under 10 km/h at 08:00, and more than half of those are still under
it at noon. In October that is 1,137 of 2,079.

On the 7,213 segments shared by both periods, the share under 10 km/h at
08:00 goes from 18.6% to 19.4%, and the share of those still under it at
noon from 56.1% to 53.8%. A little more of October's morning slowness
belongs to the morning. Most of it still belongs to the street.

## What I am claiming, and what I am not

The second report found a morning peak in the first school week and an
evening peak that had grown. Seven weeks into term both hold. Paired segment
by segment, 08:00 runs 0.38 to 0.50 km/h under midday and 17:15 runs 0.89 to
1.11 under it, depending on the period. On the streets both periods measure,
October deepened each gap by about 0.2 km/h.

The rest holds as well. The network spends its day inside a range under 2.4
km/h, and most streets that are slow at 08:00 are slow at noon. Rush hour
explains a small part of Sofia's slowness, and the street explains most of
it.

I am not claiming to know why October widened the gaps. A timetable 1%
smaller, the end of summer time and shorter days all arrived inside it, and
a GTFS feed separates none of them from traffic.

I am not claiming that school caused the morning peak. The second report
gave the reason: term and a timetable 11% larger arrived in the same days.
Seven weeks later they are still inseparable in this data.

This is the run the second report promised, and it points the way the
second report did on both peaks.

## Check it yourself

The figure and every speed number in this report come from one script,
[`scripts/plot_daily_profile.py`](../scripts/plot_daily_profile.py), which
prints the full 96-slot profile with the segment count behind each point:

```sh
python3 scripts/plot_daily_profile.py \
    data/sofia/processed/typical_weekday.json \
    reports/figures/2026-11-07-daily-profile.svg \
    --period 9a185222fc430b55 --against 89f170ee702a0c81
```

The September period's rows come from `--period 89f170ee702a0c81 --against
2cdbd38d38fe0cd7`, the holiday pair from `--period 2cdbd38d38fe0cd7
--against f67e7128747733b2`, and the holiday week's paired rows from
`--period f67e7128747733b2`.

The script does not print the figures on the 7,213 shared segments. They
come from the same aggregate, read with `load_period()` in
[`scripts/dailyprofile/loader.py`](../scripts/dailyprofile/loader.py): keep
the segments with a non-zero median at 08:00, 12:00 and 17:15 in both
periods, then take the same medians and shares the script takes.

The trip counts per day live in `day_breakdown` in
`data/sofia/processed/typical_weekday.json`, which the pipeline writes from
each day's own static snapshot. Route counts, reference days and the largest
churn per period live in `schedule_periods` in the same file, and the
comparison with the feed's speed field in `validation_vs_feed_speed_ms`.

- **Method:** [METHODOLOGY.md](../METHODOLOGY.md), archived at
  [10.5281/zenodo.22256653](https://doi.org/10.5281/zenodo.22256653)
- **Raw data:** [10.5281/zenodo.22285128](https://doi.org/10.5281/zenodo.22285128),
  CC BY 4.0 for the realtime positions, CC BY-SA 4.0 for the static
  snapshots. Version 2 covers 3 to 30 September, version 3 covers October
- **Map:** https://stassuslov.github.io/sofia-pt-web/

Feed data comes from Sofia's open data portal
([urbandata.sofia.bg](https://urbandata.sofia.bg)), published by Sofia Urban
Mobility Centre. The feeds carry different licences: CC BY 4.0 for the
realtime vehicle positions, CC BY-SA 4.0 for the static schedule and
everything derived from it, this report's figure included. See
[METHODOLOGY.md](../METHODOLOGY.md) for what the portal states. Errors in
this report are mine. If you find one, I would like to know.
