# Zenodo dataset record, v3: form fields and description

v3 goes up as a new version of the v2 record, through the same web form. It
is the first version to carry the trip updates and service alerts archives
next to the vehicle positions and static snapshots. Diff against
`docs/zenodo-dataset-v2.md` for what else changed and why.

Artifacts come from:

    python3 scripts/package_dataset.py data/sofia data/sofia/static \
        2026-10-01 2026-10-31 data/zenodo-v3

Every number in the description was read on 2026-11-07 from the manifests,
the day files and the feed archives in this range. None was carried over
from v2.

Published on 2026-12-08 as `10.5281/zenodo.24986360`.

## Form fields

| Field | Value |
|---|---|
| Upload type | Dataset |
| Title | Sofia public transport: raw GTFS-Realtime feeds and static feed snapshots, 2026-10-01 to 2026-10-31 |
| Authors | Suslov, Stanislav · ORCID `0009-0001-8916-0822` · Independent researcher |
| Description | the HTML block below |
| License | Two, as on v2: Creative Commons Attribution 4.0 International (CC BY 4.0) for `sofia-rt_*.zip`; Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) for `sofia-gtfs-static_*.zip`, `sofia-tripupdates_*.zip` and `sofia-alerts_*.zip` |
| Access right | Open |
| Version | 3.0.0 |
| Language | English |
| Publication date | date of upload |
| Dates | Collected: 2026-10-01 to 2026-10-31 |
| Keywords | public transport, GTFS, GTFS-RT, open data, urban mobility, transit data, vehicle positions, trip updates, service alerts, Sofia, Bulgaria |

The title drops "vehicle positions" for "feeds" because the record now
holds three realtime feeds. README.md cites the concept record under the
same title without the date range.

### Related identifiers

Same pair as v1 and v2. The new-version draft copies them from v2; check
that they survived the copy.

| Identifier | Relation |
|---|---|
| `10.5281/zenodo.22256653` (code and methodology, concept DOI) | is documented by |
| `https://github.com/StasSuslov/sofia-pt-data` | is compiled by |

## Description

```html
<p>Raw GTFS-Realtime feeds for Sofia's surface public transport between 2026-10-01 and 2026-10-31: vehicle positions polled every 45 seconds with a per-poll heartbeat log for every day, trip updates fetched every 45 seconds from 17 October, and service alerts checked every five minutes from 10 October. The static GTFS feed snapshots observed over the same days come with them. Collection is continuous. Version 1.0.0 holds 2026-08-27 to 2026-09-02, version 2.0.0 the rest of September, and each later version holds one calendar month. Versions do not overlap, so a result that spans two of them cites both.</p>

<p>A day is a calendar day in Sofia (Europe/Sofia). The trip updates and alerts files are named in UTC and belong to the local day their timestamp falls in, so the trip updates hours <code>tu_2026-10-31T22Z</code> and <code>tu_2026-10-31T23Z</code>, which are the first two hours of 1 November in Sofia, go to the next version.</p>

<p><strong>Limitations, before the contents</strong></p>
<ul>
<li>Trip updates and alerts cover part of the month. Alerts start at 2026-10-10 13:53:37 UTC and trip updates at 2026-10-17 15:06 UTC, after one test fetch at 13:54:07 UTC; the hour from 14:00 UTC that day has no trip updates file. Neither feed was archived before these times, and the missing days cannot be recovered.</li>
<li>The vehicle record schema changes inside the month. Records written before <code>snapshot_ts</code> 1791640417 (2026-10-10 13:53:37 UTC) carry nine keys, records from that poll on carry five more. See the record schema below.</li>
<li>25 October lasted 25 hours in Sofia, when the clocks went back from 04:00 EEST to 03:00 EET. Right after the change, from 01:02:17 to 02:18:02 UTC (03:02 to 04:18 local time), the feed answered 102 consecutive polls with no vehicles. On 24 and 26 October no poll between 02:00 and 05:00 local time came back empty; the fewest vehicles in one of them were 6 and 3. The heartbeat log and the manifest count these polls as empty responses. Nothing was filled in.</li>
<li>The feed reports <code>speed_ms</code> in kilometres per hour, not metres per second as the GTFS-RT specification requires. Across the 22,792,919 records in this range the median is 17 and the p99 57; read as m/s the median would be 61 km/h for a city bus. The maximum is 192, and 18 records exceed 100. No record lacks the field. The values are whole numbers except 1,520 records from a single vehicle, <code>A2080</code>, on 1, 2, 3 and 5 October, which carry one decimal place. The raw files keep the field under the name the feed uses, since renaming it after the fact would misrepresent what was received. The unit is a conclusion drawn from the data, not a statement by the feed's publisher.</li>
<li><code>bearing</code> is absent from 100% of records.</li>
<li>Sofia's metro is not present in the GTFS-RT feeds. Findings from this archive describe surface transport only.</li>
<li>Feed gaps (dropped connections, empty responses) are logged in each day's heartbeat file and counted in its manifest. They are not filled in or estimated over. The range holds 36 failed fetches and 103 empty responses out of 59,601 polls; 102 of the empty responses fall in the night of 25 October above.</li>
<li>No weekday in the range ran a reduced timetable. The weekday timetable still changes inside the month: 16,663 scheduled trips on 1 and 2 October, 16,722 from 5 to 7 October, 16,663 again on 8, 9 and 12 October, and between 16,465 and 16,478 from 13 October. Weekends run between 10,327 and 10,591. Each count is read from the static snapshot in force on that day. Compare weeks against the snapshot in force on each day, not against one another.</li>
</ul>

<p><strong>Contents</strong></p>
<ul>
<li><code>sofia-rt_2026-10-01_2026-10-31.zip</code>: 31 daily <code>&lt;date&gt;.jsonl</code> files of vehicle positions, each with its <code>&lt;date&gt;.polls.jsonl</code> heartbeat log and <code>&lt;date&gt;.manifest.json</code>. Every day file is stored uncompressed inside the zip, so an extracted file hashes to exactly what its manifest declares. The archive is 759 MB and extracts to 7.5 GB.</li>
<li><code>sofia-gtfs-static_2026-10-01_2026-10-31.zip</code>: 33 static GTFS snapshots with their manifests, stored without recompression, 627 MB. A snapshot is archived only when the feed's contents change, and every day of the range has one, <code>gtfs_2026-10-01.zip</code> to <code>gtfs_2026-10-31.zip</code>. Two days hold a second snapshot from a feed ЦГМ published during the day: <code>gtfs_2026-10-01T1605.zip</code> (archived 13:05 UTC, feed start date 2026-10-01) and <code>gtfs_2026-10-25T0405.zip</code> (02:05 UTC, feed start date 2026-10-25). The suffix is the local time of archiving.</li>
<li><code>sofia-tripupdates_2026-10-01_2026-10-31.zip</code>: 344 hourly archives, <code>tu_2026-10-17T13Z.tar.xz</code> to <code>tu_2026-10-31T21Z.tar.xz</code>, stored without recompression, 582 MB. Each <code>tar.xz</code> holds the responses of one UTC hour as served, every member a GTFS-RT <code>FeedMessage</code> named <code>tu_&lt;date&gt;T&lt;HHMMSS&gt;Z.pb</code> by the UTC second its request started. A full hour holds 80. The range holds 27,433: every hour from 16:00 UTC on 17 October holds 80, the 15:00 hour holds 72 because the series starts at 15:06, and the 13:00 hour holds the test fetch alone. No fetch was refused in the range; a refusal would have left a line in the archiver's failure log, and that log was never created.</li>
<li><code>sofia-alerts_2026-10-01_2026-10-31.zip</code>: 26 alerts responses, <code>alerts_2026-10-10T135337Z.pb.gz</code> to <code>alerts_2026-10-31T074500Z.pb.gz</code>, each a GTFS-RT <code>FeedMessage</code> gzipped as served and named by the UTC second of its request, stored without recompression, 1.4 MB with the run log. A response is kept only when the alerts in it changed; the comparison leaves out the entity ids, which ЦГМ regenerates on every request. <code>runs.ndjson</code> beside them logs every run in the range, kept or not: 6,146 runs, all of them successful, at most 306 seconds apart, each line with <code>ts</code> (Unix seconds), <code>ok</code>, <code>entities</code> (alerts in the response, between 10 and 58 here), <code>hash</code> (the content digest the comparison uses) and <code>saved</code> (the file written, or null). It tells a stretch with no new file from a stretch with no runs.</li>
<li><code>METHODOLOGY.md</code>, <code>README.md</code>, <code>SHA256SUMS.txt</code>.</li>
</ul>

<p><strong>Record schema</strong></p>
<p>Vehicle positions: one JSON object per line. Every record carries <code>snapshot_ts</code>, <code>vehicle_id</code>, <code>route_id</code>, <code>trip_id</code>, <code>lat</code>, <code>lon</code>, <code>bearing</code>, <code>speed_ms</code>, <code>vehicle_ts</code>. Records from <code>snapshot_ts</code> 1791640417 on add <code>stop_id</code>, <code>current_status</code>, <code>occupancy_status</code>, <code>congestion_level</code> and <code>schedule_relationship</code>, with enums written by name; records before it have no such keys. A <code>null</code> in one of the five would mean the feed left the field out or sent a value gtfs-realtime-bindings 2.0.0 does not know. In this range 15,608,463 records carry the five keys, and none of them holds a <code>null</code> or an empty <code>stop_id</code>. <code>current_status</code> is <code>IN_TRANSIT_TO</code> on every one of them, so it carries no information here. <code>schedule_relationship</code> is <code>SCHEDULED</code> on all but 20, which are <code>ADDED</code>. <code>occupancy_status</code> and <code>congestion_level</code> are ЦГМ's own readings, and the archive does not say how ЦГМ derives either.</p>
<p>A single <code>snapshot_ts</code> is stamped once per poll, so all records from one poll share it. Positions outside the network's bounding box (lat 42.45 to 42.90, lon 23.03 to 23.66) are dropped at collection; the filter dropped no record in this range.</p>
<p>Trip updates and alerts: GTFS-RT protocol buffers, kept byte for byte as the feed served them, readable with any GTFS-RT bindings.</p>

<p><strong>Per day</strong></p>
<ul>
<li>2026-10-01: 841,990 records, coverage 100%, 0 gaps, 1 failed fetch</li>
<li>2026-10-02: 834,141 records, coverage 100%, 0 gaps, 1 failed fetch, 1 empty response</li>
<li>2026-10-03: 504,018 records, coverage 100%, 0 gaps</li>
<li>2026-10-04: 506,901 records, coverage 100%, 0 gaps</li>
<li>2026-10-05: 834,670 records, coverage 100%, 0 gaps</li>
<li>2026-10-06: 833,770 records, coverage 100%, 0 gaps, 1 failed fetch</li>
<li>2026-10-07: 836,642 records, coverage 100%, 0 gaps</li>
<li>2026-10-08: 833,034 records, coverage 100%, 0 gaps, 2 failed fetches</li>
<li>2026-10-09: 831,585 records, coverage 100%, 0 gaps, 1 failed fetch</li>
<li>2026-10-10: 500,980 records, coverage 100%, 0 gaps</li>
<li>2026-10-11: 474,051 records, coverage 100%, 0 gaps</li>
<li>2026-10-12: 835,833 records, coverage 100%, 0 gaps</li>
<li>2026-10-13: 837,946 records, coverage 100%, 0 gaps, 1 failed fetch</li>
<li>2026-10-14: 827,211 records, coverage 100%, 0 gaps</li>
<li>2026-10-15: 829,823 records, coverage 100%, 0 gaps</li>
<li>2026-10-16: 832,353 records, coverage 100.05%, 0 gaps, 3 failed fetches</li>
<li>2026-10-17: 499,794 records, coverage 100%, 0 gaps</li>
<li>2026-10-18: 492,630 records, coverage 100%, 0 gaps</li>
<li>2026-10-19: 825,536 records, coverage 100%, 0 gaps, 1 failed fetch</li>
<li>2026-10-20: 828,956 records, coverage 100%, 0 gaps, 2 failed fetches</li>
<li>2026-10-21: 824,496 records, coverage 100.05%, 0 gaps, 4 failed fetches</li>
<li>2026-10-22: 828,685 records, coverage 99.95%, 0 gaps, 1 failed fetch</li>
<li>2026-10-23: 825,520 records, coverage 100%, 0 gaps, 7 failed fetches</li>
<li>2026-10-24: 508,284 records, coverage 100%, 0 gaps</li>
<li>2026-10-25: 501,153 records, coverage 100%, 0 gaps, 102 empty responses (25-hour day, 2,000 polls expected)</li>
<li>2026-10-26: 821,920 records, coverage 100%, 0 gaps, 4 failed fetches</li>
<li>2026-10-27: 828,775 records, coverage 100%, 0 gaps, 2 failed fetches</li>
<li>2026-10-28: 829,027 records, coverage 100%, 0 gaps, 3 failed fetches</li>
<li>2026-10-29: 835,993 records, coverage 100%, 0 gaps, 1 failed fetch</li>
<li>2026-10-30: 840,961 records, coverage 100%, 0 gaps, 1 failed fetch</li>
<li>2026-10-31: 506,241 records, coverage 100%, 0 gaps</li>
</ul>
<p>Coverage is the number of polls the collector logged on the day, failed fetches included, divided by the number expected for its calendar day at the <em>configured</em> polling interval, never at the interval observed in the data. A collector quietly degrading to half rate would otherwise recalibrate its own idea of normal and report full coverage. A 45-second interval fits 1,920 polls into a 24-hour day and 2,000 into the 25 hours of 25 October. 16 and 21 October logged 1,921 polls and report 100.05%; 22 October logged 1,919 and reports 99.95%.</p>

<p><strong>Verification</strong></p>
<p>Each day carries a manifest with the SHA256 of its data and heartbeat files, the poll counts behind its coverage figure, and the observed gaps. Manifest hashes describe the uncompressed bytes in every case. <code>SHA256SUMS.txt</code> covers the four archives and both documents, so <code>sha256sum -c SHA256SUMS.txt</code> checks the whole download. Nothing in these archives was packed without first being checked against its own manifest, and every day's hash was also checked against the collection server's copy before packing. The trip updates and alerts files have no manifests of their own. Each was read to its end before packing, so every gzip CRC, xz integrity check and tar header checksum passed, and the SHA256 of each matched the collection server's copy.</p>

<p><strong>Source</strong></p>
<p>Collected from the open data portal of Sofia Municipality (urbandata.sofia.bg), which publishes the feeds of the Centre for Urban Mobility without registration. Feed publisher: Theoremus. The feeds do not share one licence. The realtime vehicle positions state none of their own and take the portal's default CC BY 4.0. The static GTFS feed, the trip updates and the service alerts each state Creative Commons Attribution-ShareAlike, for which the portal names no version and which METHODOLOGY.md reads as 4.0, with the evidence for that reading set out there. This record redistributes each archive under the licence its feed carries and adds the collection timestamps, heartbeat logs, run log and integrity manifests. <code>sofia-rt_2026-10-01_2026-10-31.zip</code> falls under CC BY 4.0; <code>sofia-gtfs-static_2026-10-01_2026-10-31.zip</code>, <code>sofia-tripupdates_2026-10-01_2026-10-31.zip</code> and <code>sofia-alerts_2026-10-01_2026-10-31.zip</code> under CC BY-SA 4.0.</p>

<p><strong>Code and methodology</strong></p>
<p>The collector, the processing pipeline and the written methodology are archived separately: <a href="https://doi.org/10.5281/zenodo.22256653">10.5281/zenodo.22256653</a>. Cite both when citing a result derived from this data.</p>
```

## Upload checklist

1. Package, then `shasum -a 256 -c SHA256SUMS.txt` in `data/zenodo-v3`.
2. Open v2 through `https://doi.org/10.5281/zenodo.23266354`, press **New
   version**. The draft copies v2's metadata and starts with no files. Do not
   use **Import files**: that pulls v2's archives into v3, and versions must
   not overlap.
3. Upload seven files: four zips, `METHODOLOGY.md`, `README.md`,
   `SHA256SUMS.txt`. Send the zips with `scripts/zenodo_upload.sh <draft id>
   <zip>` (a personal token with `deposit:write` in `.env.local` as
   `ZENODO_TOKEN`, revoked after publishing). If an upload aborts, delete its
   `Pending` row before retrying, or the same name is refused. Deleting a
   pending row may answer 504 and still succeed; check the file list.
4. Replace title, version, dates, keywords and description, and check the
   two licences. The description field commits only on blur, so click
   outside it before saving. Leave the DOI block on "No, I need one"; after
   any page reload, check it again.
5. Publish. After that the files cannot change.
6. Compare each file's md5 on the record page with `md5 -r` on the local copy.
7. Check the concept DOI `10.5281/zenodo.22285128` now resolves to v3, then
   record the v3 DOI here and in `CLAUDE.md` section 8.
8. Deadline: publish a month by the 15th of the next one. v3 missed it:
   retention had deleted 1 to 22 October from the VPS before v3 came out, and
   the archives were built and checked against the server on 2026-11-07.
