# Zenodo dataset record, v4: form fields and description

v4 goes up as a new version of v3 (`10.5281/zenodo.24986360`, published
2026-12-08). It is the first version in which all four feeds cover the whole month.
Diff against `docs/zenodo-dataset-v3.md` for what else changed and why.

Artifacts come from:

    python3 scripts/package_dataset.py data/sofia data/sofia/static \
        2026-11-01 2026-11-30 data/zenodo-v4

Every number in the description was read on 2026-12-08 from the four zips in
`data/zenodo-v4`. None was carried over from v3. On 2026-12-10 the package
was rebuilt so that the trip updates zip carries the archiver's failure log.
Every member of the first build is in the rebuilt zips with the same CRC-32
and size, and the log, 8 lines, equals `data/sofia/tripupdates/runs.ndjson`. Three statements rest on
other evidence: the cause of the 13 November stall, the restarts of 14 and 26
November and the run cut off on 18 November come from the collection server's
journal, and the hash comparisons with the server from `JOURNAL.md`
(2026-11-07 and 2026-12-08) and the day manifests.

Published 2026-12-11 at 19:44 EET on Stas's word: **`10.5281/zenodo.25096648`**,
version 4.0.0, publication date 2026-12-11. The draft was opened the same
day at 18:07 EET as a new version of v3. The public record holds the seven
files of `data/zenodo-v4`, 2 626 285 919 B, and the md5 and size of each, read
without a token, equal the local copy. The description equals the HTML block
below; the licences, keywords and related identifiers came over from v3. The
concept DOI `10.5281/zenodo.22285128` resolves to v4. Checklist steps 1 to 8
are done except revoking `ZENODO_TOKEN`, which Stas does in the Zenodo
account settings.

## Form fields

| Field | Value |
|---|---|
| Upload type | Dataset |
| Title | Sofia public transport: raw GTFS-Realtime feeds and static feed snapshots, 2026-11-01 to 2026-11-30 |
| Authors | Suslov, Stanislav · ORCID `0009-0001-8916-0822` · Independent researcher |
| Description | the HTML block below |
| License | Two, as on v3: Creative Commons Attribution 4.0 International (CC BY 4.0) for `sofia-rt_*.zip`; Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) for `sofia-gtfs-static_*.zip`, `sofia-tripupdates_*.zip` and `sofia-alerts_*.zip` |
| Access right | Open |
| Version | 4.0.0 |
| Language | English |
| Publication date | date of upload |
| Dates | Collected: 2026-11-01 to 2026-11-30 |
| Keywords | public transport, GTFS, GTFS-RT, open data, urban mobility, transit data, vehicle positions, trip updates, service alerts, Sofia, Bulgaria |

The title follows v3 with the dates changed. If the v3 title changes before
it is published, change this one with it.

### Related identifiers

Same pair as v1 to v3. The new-version draft copies them from v3; check that
they survived the copy.

| Identifier | Relation |
|---|---|
| `10.5281/zenodo.22256653` (code and methodology, concept DOI) | is documented by |
| `https://github.com/StasSuslov/sofia-pt-data` | is compiled by |

## Description

```html
<p>Raw GTFS-Realtime feeds for Sofia's surface public transport between 2026-11-01 and 2026-11-30: vehicle positions polled every 45 seconds with a per-poll heartbeat log, trip updates fetched every 45 seconds, and service alerts checked every five minutes. The static GTFS feed snapshots observed over the same days come with them. Collection is continuous. Version 1.0.0 holds 2026-08-27 to 2026-09-02, version 2.0.0 the rest of September, version 3.0.0 October, and each later version holds one calendar month. Versions do not overlap, so a result that spans two of them cites both.</p>

<p>A day is a calendar day in Sofia (Europe/Sofia). The trip updates and alerts files are named in UTC and belong to the local day their timestamp falls in. The trip updates therefore start with the hours <code>tu_2026-10-31T22Z</code> and <code>tu_2026-10-31T23Z</code>, which are the first two hours of 1 November in Sofia, and the hours <code>tu_2026-11-30T22Z</code> and <code>tu_2026-11-30T23Z</code> go to the next version.</p>

<p><strong>Limitations, before the contents</strong></p>
<ul>
<li>On 13 November the collection server ran out of memory and stalled for three minutes. The vehicle positions have no poll between 09:22:46 and 09:25:52 UTC (11:22 to 11:25 local time), a gap of 186 seconds where three polls are missing. The trip updates miss the four polls from 09:22:30 to 09:24:45 UTC, and two alerts runs are 353 seconds apart instead of 300. The cause was the server, not the feed. Nothing was filled in.</li>
<li>On 21 November, from 02:09:53 to 02:18:53 UTC (04:09 to 04:18 local time), the feed answered 13 consecutive polls with no vehicles. The six polls before and the seven after held between 1 and 9. On 20 and 22 November no poll between 02:00 and 05:00 local time came back empty; the fewest vehicles in one of them were 5 and 6. The heartbeat log and the manifest count these polls as empty responses.</li>
<li>The collector restarted twice. A restarted collector polls at once, so one poll came 25 seconds after the previous one on 14 November (07:01:33 UTC) and one 37 seconds after it on 26 November (06:48:03 UTC). No poll was lost.</li>
<li>Trip updates miss 13 of the 57,600 polls in the range, the four of 13 November above among them. The contents below list the rest.</li>
<li>The feed reports <code>speed_ms</code> in kilometres per hour, not metres per second as the GTFS-RT specification requires. Across the 21,963,577 records in this range the median is 17 and the p99 56; read as m/s the median would be 61 km/h for a city bus. The maximum is 184, and 5 records exceed 100. No record lacks the field, and every value is a whole number. The raw files keep the field under the name the feed uses, since renaming it after the fact would misrepresent what was received. The unit is a conclusion drawn from the data, not a statement by the feed's publisher.</li>
<li><code>bearing</code> is absent from 100% of records.</li>
<li>Sofia's metro is not present in the GTFS-RT feeds. Findings from this archive describe surface transport only.</li>
<li>Feed gaps (dropped connections, empty responses) are logged in each day's heartbeat file and counted in its manifest. They are not filled in or estimated over. The range holds 33 failed fetches and 13 empty responses out of 57,597 polls; all 13 empty responses fall in the night of 21 November above.</li>
<li>No weekday in the range ran a reduced timetable. The weekday timetable still changes inside the month: 16,371 scheduled trips on 2 November, 16,379 from 3 to 5 November, 16,473 on 6 November, 16,385 from 9 to 13 November, 16,353 from 16 to 20 November, 16,184 on 23 November, 16,337 on 24 November, and 16,262 from 25 to 27 November and on 30 November. Weekends run between 10,211 and 10,960. Each count is read from the static snapshot in force on that day. Compare weeks against the snapshot in force on each day, not against one another.</li>
</ul>

<p><strong>Contents</strong></p>
<ul>
<li><code>sofia-rt_2026-11-01_2026-11-30.zip</code>: 30 daily <code>&lt;date&gt;.jsonl</code> files of vehicle positions, each with its <code>&lt;date&gt;.polls.jsonl</code> heartbeat log and <code>&lt;date&gt;.manifest.json</code>. Every day file is stored uncompressed inside the zip, so an extracted file hashes to exactly what its manifest declares. The archive is 804 MB and extracts to 8.4 GB.</li>
<li><code>sofia-gtfs-static_2026-11-01_2026-11-30.zip</code>: 30 static GTFS snapshots with their manifests, stored without recompression, 578 MB. A snapshot is archived only when the feed's contents change, and every day of the range has exactly one, <code>gtfs_2026-11-01.zip</code> to <code>gtfs_2026-11-30.zip</code>. The archiver checks every hour and found no second feed published during a day.</li>
<li><code>sofia-tripupdates_2026-11-01_2026-11-30.zip</code>: 720 hourly archives, <code>tu_2026-10-31T22Z.tar.xz</code> to <code>tu_2026-11-30T21Z.tar.xz</code>, one for every hour of the range, stored without recompression, 1.24 GB. Each <code>tar.xz</code> holds the responses of one UTC hour as served, every member a GTFS-RT <code>FeedMessage</code> named <code>tu_&lt;date&gt;T&lt;HHMMSS&gt;Z.pb</code> by the UTC second its request started. A full hour holds 80, and 714 of the 720 are full. The range holds 57,587 responses. The 13 missing polls, in UTC: 09:22:30, 09:23:15, 09:24:00 and 09:24:45 on 13 November, when the server stalled; 05:27:00, 07:34:30, 13:11:15, 13:12:00, 13:13:30, 13:14:15, 13:21:00 and 17:25:30 on 18 November; 17:41:15 on 29 November. <code>runs.ndjson</code> beside the archives is the archiver's failure log for the range, one line for each refused request, with <code>ts</code> (the Unix second of the poll), <code>stage</code> and <code>error</code>. It holds eight of the 13: the one at 07:34:30 on 18 November got an HTTP 522 from the feed's host, and the other seven, the first of 18 November, the five from 13:11:15 to 13:21:00 and the one of 29 November, timed out after 30 seconds. The run at 17:25:30 on 18 November was stopped by its own time limit and, like the four of 13 November, left no line. Count missing polls from the member names on the 45-second grid; the log names only the refusals.</li>
<li><code>sofia-alerts_2026-11-01_2026-11-30.zip</code>: 46 alerts responses, <code>alerts_2026-11-01T000003Z.pb.gz</code> to <code>alerts_2026-11-30T075000Z.pb.gz</code>, each a GTFS-RT <code>FeedMessage</code> gzipped as served and named by the UTC second of its request, stored without recompression, 1.6 MB with the run log. A response is kept only when the alerts in it changed; the comparison leaves out the entity ids, which ЦГМ regenerates on every request. For the first two hours of the range the alerts in force are therefore those of <code>alerts_2026-10-31T074500Z.pb.gz</code>, the last file of version 3.0.0. <code>runs.ndjson</code> beside them logs every run in the range, kept or not: 8,640 runs, all of them successful, at most 353 seconds apart, each line with <code>ts</code> (Unix seconds), <code>ok</code>, <code>entities</code> (alerts in the response, between 6 and 32 here), <code>hash</code> (the content digest the comparison uses) and <code>saved</code> (the file written, or null). It tells a stretch with no new file from a stretch with no runs.</li>
<li><code>METHODOLOGY.md</code>, <code>README.md</code>, <code>SHA256SUMS.txt</code>.</li>
</ul>

<p><strong>Record schema</strong></p>
<p>Vehicle positions: one JSON object per line. Every record carries the same 14 keys: <code>snapshot_ts</code>, <code>vehicle_id</code>, <code>route_id</code>, <code>trip_id</code>, <code>lat</code>, <code>lon</code>, <code>bearing</code>, <code>speed_ms</code>, <code>vehicle_ts</code>, <code>stop_id</code>, <code>current_status</code>, <code>occupancy_status</code>, <code>congestion_level</code> and <code>schedule_relationship</code>, with enums written by name. The last five are the fields version 3.0.0 gains on 10 October; here they are present from the first record. A <code>null</code> in one of the five would mean the feed left the field out or sent a value gtfs-realtime-bindings 2.0.0 does not know. No record in this range holds a <code>null</code> in any of them or an empty <code>stop_id</code>. A value is not always a reading: <code>congestion_level</code> is <code>UNKNOWN_CONGESTION_LEVEL</code> on 3,886,451 records and <code>occupancy_status</code> is <code>NO_DATA_AVAILABLE</code> on 520,747. <code>current_status</code> is <code>IN_TRANSIT_TO</code> on every record, so it carries no information here. <code>schedule_relationship</code> is <code>SCHEDULED</code> on all but 5,247, which are <code>ADDED</code>: 3,526 on route <code>A56</code> on 6 and 7 November, 1,690 on route <code>TB41</code> on 4 and 9 November, and 31 on routes <code>A224</code> to <code>A227</code>. <code>occupancy_status</code> and <code>congestion_level</code> are ЦГМ's own readings, and the archive does not say how ЦГМ derives either.</p>
<p>A single <code>snapshot_ts</code> is stamped once per poll, so all records from one poll share it. Positions outside the network's bounding box (lat 42.45 to 42.90, lon 23.03 to 23.66) are dropped at collection; the filter dropped no record in this range.</p>
<p>Trip updates and alerts: GTFS-RT protocol buffers, kept byte for byte as the feed served them, readable with any GTFS-RT bindings.</p>

<p><strong>Per day</strong></p>
<ul>
<li>2026-11-01: 498,830 records, coverage 100%, 0 gaps</li>
<li>2026-11-02: 808,512 records, coverage 100%, 0 gaps, 4 failed fetches</li>
<li>2026-11-03: 839,051 records, coverage 100%, 0 gaps</li>
<li>2026-11-04: 825,741 records, coverage 100%, 0 gaps, 1 failed fetch</li>
<li>2026-11-05: 832,463 records, coverage 100%, 0 gaps</li>
<li>2026-11-06: 836,673 records, coverage 100%, 0 gaps</li>
<li>2026-11-07: 530,988 records, coverage 100%, 0 gaps</li>
<li>2026-11-08: 502,184 records, coverage 100%, 0 gaps, 1 failed fetch</li>
<li>2026-11-09: 829,427 records, coverage 100%, 0 gaps</li>
<li>2026-11-10: 828,024 records, coverage 100%, 0 gaps, 2 failed fetches</li>
<li>2026-11-11: 836,084 records, coverage 100%, 0 gaps, 3 failed fetches</li>
<li>2026-11-12: 841,960 records, coverage 100%, 0 gaps, 1 failed fetch</li>
<li>2026-11-13: 828,780 records, coverage 99.84%, 1 gap of 186 seconds, 1 failed fetch</li>
<li>2026-11-14: 503,390 records, coverage 100%, 0 gaps</li>
<li>2026-11-15: 497,351 records, coverage 100%, 0 gaps</li>
<li>2026-11-16: 827,012 records, coverage 100%, 0 gaps, 7 failed fetches</li>
<li>2026-11-17: 832,633 records, coverage 100%, 0 gaps, 3 failed fetches</li>
<li>2026-11-18: 831,182 records, coverage 100%, 0 gaps, 5 failed fetches</li>
<li>2026-11-19: 833,011 records, coverage 100%, 0 gaps</li>
<li>2026-11-20: 832,886 records, coverage 100%, 0 gaps</li>
<li>2026-11-21: 505,406 records, coverage 100%, 0 gaps, 13 empty responses</li>
<li>2026-11-22: 497,211 records, coverage 100%, 0 gaps</li>
<li>2026-11-23: 821,321 records, coverage 100%, 0 gaps, 1 failed fetch</li>
<li>2026-11-24: 832,450 records, coverage 100%, 0 gaps, 3 failed fetches</li>
<li>2026-11-25: 822,469 records, coverage 100%, 0 gaps</li>
<li>2026-11-26: 823,697 records, coverage 100%, 0 gaps</li>
<li>2026-11-27: 835,941 records, coverage 100%, 0 gaps</li>
<li>2026-11-28: 508,380 records, coverage 100%, 0 gaps</li>
<li>2026-11-29: 500,896 records, coverage 100%, 0 gaps, 1 failed fetch</li>
<li>2026-11-30: 819,624 records, coverage 100%, 0 gaps</li>
</ul>
<p>Coverage is the number of polls the collector logged on the day, failed fetches included, divided by the number expected for its calendar day at the <em>configured</em> polling interval, never at the interval observed in the data. A collector quietly degrading to half rate would otherwise recalibrate its own idea of normal and report full coverage. A 45-second interval fits 1,920 polls into a 24-hour day, and every day in this range has 24 hours. 13 November logged 1,917 polls and reports 99.84%.</p>

<p><strong>Verification</strong></p>
<p>Each day carries a manifest with the SHA256 of its data and heartbeat files, the poll counts behind its coverage figure, and the observed gaps. Manifest hashes describe the uncompressed bytes in every case. <code>SHA256SUMS.txt</code> covers the four archives and both documents, so <code>sha256sum -c SHA256SUMS.txt</code> checks the whole download. No day file or static snapshot was packed without first being checked against its own manifest, and every day's hash was also checked against the collection server's copy before packing. The trip updates and alerts files have no manifests of their own. Each was read to its end before packing, so every gzip CRC, xz integrity check and tar header checksum passed, and every response in them parses as a GTFS-RT <code>FeedMessage</code>. The SHA256 of every alerts file and of 574 of the 720 trip updates archives also matched the collection server's copy. The other 146, <code>tu_2026-11-01T00Z</code> to <code>tu_2026-11-07T01Z</code>, had left the server under its 30-day retention before that comparison was made, so for them the integrity checks inside the files are the only evidence.</p>

<p><strong>Source</strong></p>
<p>Collected from the open data portal of Sofia Municipality (urbandata.sofia.bg), which publishes the feeds of the Centre for Urban Mobility without registration. Feed publisher: Theoremus. The feeds do not share one licence. The realtime vehicle positions state none of their own and take the portal's default CC BY 4.0. The static GTFS feed, the trip updates and the service alerts each state Creative Commons Attribution-ShareAlike, for which the portal names no version and which METHODOLOGY.md reads as 4.0, with the evidence for that reading set out there. This record redistributes each archive under the licence its feed carries and adds the collection timestamps, heartbeat logs, the alerts run log, the trip updates failure log and integrity manifests. <code>sofia-rt_2026-11-01_2026-11-30.zip</code> falls under CC BY 4.0; <code>sofia-gtfs-static_2026-11-01_2026-11-30.zip</code>, <code>sofia-tripupdates_2026-11-01_2026-11-30.zip</code> and <code>sofia-alerts_2026-11-01_2026-11-30.zip</code> under CC BY-SA 4.0.</p>

<p><strong>Code and methodology</strong></p>
<p>The collector, the processing pipeline and the written methodology are archived separately: <a href="https://doi.org/10.5281/zenodo.22256653">10.5281/zenodo.22256653</a>. Cite both when citing a result derived from this data.</p>
```

## Upload checklist

v3 went up through the InvenioRDM API without the web form (`JOURNAL.md`,
2026-12-08). The steps below take the same route; the form remains a
fallback, with the traps listed in `docs/zenodo-dataset-v3.md`.

1. Refresh the documents. The package holds copies of `README.md` and
   `METHODOLOGY.md` as they stood on 2026-12-10. From the repository root:

       for f in README.md METHODOLOGY.md; do cmp $f data/zenodo-v4/$f; done

   If either differs, copy it over, replace its line in `SHA256SUMS.txt` with
   the output of `shasum -a 256 <file>` run inside `data/zenodo-v4`, and
   leave the zips alone.
2. `shasum -a 256 -c SHA256SUMS.txt` in `data/zenodo-v4`: six lines, all OK.
3. Open a new version of v3: POST `/records/24986360/versions`, as v3 did
   from v2. The draft copies v3's metadata and starts with no files. Do not
   import v3's files: versions must not overlap.
4. Upload seven files: four zips, `METHODOLOGY.md`, `README.md`,
   `SHA256SUMS.txt`, with `scripts/zenodo_upload.sh <draft id> <file>` (a
   personal token with `deposit:write` in `.env.local` as `ZENODO_TOKEN`).
   The trip updates zip is 1.24 GB, larger than any file uploaded so far; the
   759 MB positions zip of v3 took 20 minutes. If an upload aborts, delete
   its `Pending` entry before retrying, or the same name is refused.
5. Replace title, version, dates and description in the draft (PUT
   `/draft`), and check the keywords, the two licences and the related
   identifiers. In `rights` send only `id`: the validator rejects the `icon`
   field the API returns. Python 3.14 from python.org needs
   `SSL_CERT_FILE=/etc/ssl/cert.pem` to pass TLS.
6. Publish (POST `/draft/actions/publish`), on Stas's explicit word only.
   After that the files cannot change.
7. Compare each file's md5 on the record page with `md5 -r` on the local copy.
8. Check the concept DOI `10.5281/zenodo.22285128` now resolves to v4, then
   record the v4 DOI here and in `CLAUDE.md` section 8. Revoke `ZENODO_TOKEN`.
9. Deadline: 15 December. Retention on the VPS deletes 2026-11-01 around 17
   December, and trip updates hours up to `tu_2026-11-07T01Z` had already
   left the server by 8 December. All of November has local copies, but only
   a published version makes it public.
