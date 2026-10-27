import type { BundleManifest, Geometry, RenderSegment } from "./types.ts";

const MINUTES_PER_DAY = 24 * 60;

/**
 * What to say about a bundle built on days that were not whole, or undefined
 * when it was built on whole ones.
 *
 * Only the days this bundle draws count: `incomplete_days` is keyed by date,
 * and what a bundle draws is `days_in_median` — its own date for a day
 * bundle, the period's weekdays for the median. A reason keyed to any other
 * date describes a different bundle and must not be reported as this one's.
 *
 * The reason is the exporter's string verbatim; the slot span next to it is
 * counted from this same manifest (the list that drives the slider, against a
 * full day at the manifest's own bin width) so a reader can check both
 * numbers against the file they came from.
 */
export function incompleteNotice(
  manifest: BundleManifest,
): string | undefined {
  const drawn = manifest.days_in_median.filter(
    (d) => manifest.incomplete_days[d] !== undefined,
  );
  if (drawn.length === 0) return undefined;

  const reasons = drawn
    .map((d) => `${d}: ${manifest.incomplete_days[d]}`)
    .join("; ");
  const minutes = manifest.preprocessing_thresholds.timeslot_minutes;
  const slots = manifest.timeslots;
  const span =
    `${slots.length} of ${MINUTES_PER_DAY / minutes} ${minutes}-minute slots, ` +
    `${slots[0]} through ${slots[slots.length - 1]}`;
  return (
    `Incomplete ${drawn.length === 1 ? "day" : "days"} behind this view — ` +
    `${reasons}. This bundle carries ${span}.`
  );
}

/** "08:00" -> "0800": timeslot files drop the colon. */
export function timeslotFile(timeslot: string): string {
  return timeslot.replace(":", "");
}

/** Where the slider lands with nothing else to go on: the morning peak. */
export const PREFERRED_TIMESLOT = "08:00";

/**
 * Index of the slot to show in a bundle. The bundle's own `timeslots` list is
 * the domain — a bundle is not required to carry all 96 — so a slot carried
 * over from another bundle is honoured only if this one has it, then the
 * preferred slot, then the first one that exists.
 */
export function pickTimeslotIndex(
  timeslots: string[],
  carriedOver?: string,
): number {
  for (const want of [carriedOver, PREFERRED_TIMESLOT]) {
    if (want === undefined) continue;
    const i = timeslots.indexOf(want);
    if (i >= 0) return i;
  }
  return 0;
}

// GTFS route_type. Sofia's feed uses 0/3/11 today; the rest are named so a
// value the exporter passes through arrives as a word rather than a number.
const ROUTE_TYPE_LABELS: Record<number, string> = {
  0: "Tram",
  1: "Metro",
  2: "Rail",
  3: "Bus",
  4: "Ferry",
  5: "Cable tram",
  6: "Aerial lift",
  7: "Funicular",
  11: "Trolleybus",
  12: "Monorail",
};

/**
 * Stands in for a null shape_route_type so those segments get their own
 * checkbox instead of disappearing from every filter — a segment that leaves
 * the map without a control saying so is the failure mode to avoid here.
 */
export const UNKNOWN_ROUTE_TYPE = -1;

export function routeTypeLabel(code: number): string {
  if (code === UNKNOWN_ROUTE_TYPE) return "Unknown type";
  return ROUTE_TYPE_LABELS[code] ?? `Type ${code}`;
}

/** Per-segment GTFS route_type, null folded to UNKNOWN_ROUTE_TYPE. */
export function segmentRouteTypes(geometry: Geometry): number[] {
  return geometry.shape_idx.map(
    (shapeIdx) => geometry.shape_route_type[shapeIdx] ?? UNKNOWN_ROUTE_TYPE,
  );
}

/** The route types this geometry actually draws, ascending. */
export function routeTypesPresent(types: number[]): number[] {
  return [...new Set(types)].sort((a, b) => a - b);
}

/** The segments the type filter admits — what actually gets drawn. */
export function filterByRouteType(
  segments: RenderSegment[],
  types: number[],
  enabled: ReadonlySet<number>,
): RenderSegment[] {
  return segments.filter((s) => enabled.has(types[s.segmentIdx]));
}

/**
 * How many of the bundle's segments the filter admits. This is the
 * denominator of the coverage line: with a filter on, "N of M" has to count
 * the same population N was drawn from, or it compares two different objects.
 */
export function countEnabledSegments(
  types: number[],
  enabled: ReadonlySet<number>,
): number {
  let n = 0;
  for (const t of types) if (enabled.has(t)) n++;
  return n;
}

// Thresholds behind highlightedSegments — see JOURNAL.md 2026-09-08 for how
// these were measured. 0.70 catches a relative drop, 4 km/h is an absolute
// floor so a slow segment's own noise doesn't light up; both are required
// because either alone flags too much (ratio alone: noise on segments that
// are always slow; the 4 km/h floor alone: a fast segment's ordinary dip).
export const HIGHLIGHT_RATIO_MAX = 0.7;
export const HIGHLIGHT_ABS_MIN_KMH = 4;

/**
 * Segments notably slower right now than their own typical speed for this
 * timeslot. `typicalKmh` is geometry.json's optional per-segment array
 * (indexed by segment position, i.e. the same index space as segment_idx);
 * `segmentIdx`/`speedKmh` are a timeslot's own parallel arrays. Undefined
 * `typicalKmh` (day bundles never carry it), a null entry (segment below the
 * gate) and a segment_idx past the end of typicalKmh (geometry/timeslot
 * disagree) all resolve the same way: not flagged, never thrown.
 */
export function highlightedSegments(
  typicalKmh: (number | null)[] | undefined,
  segmentIdx: number[],
  speedKmh: number[],
): Set<number> {
  const flagged = new Set<number>();
  if (!typicalKmh) return flagged;
  for (let i = 0; i < segmentIdx.length; i++) {
    const idx = segmentIdx[i];
    const typical = typicalKmh[idx];
    if (typical === null || typical === undefined) continue;
    const slot = speedKmh[i];
    if (
      slot <= HIGHLIGHT_RATIO_MAX * typical &&
      typical - slot >= HIGHLIGHT_ABS_MIN_KMH
    ) {
      flagged.add(idx);
    }
  }
  return flagged;
}

export interface DayOptionGroup {
  label: string;
  options: { value: string; label: string }[];
}

// Names by hand, not Intl: browsers' ICU builds disagree on en-GB ("Sept",
// "Thu, 22 Oct"). UTC getters keep labels off the viewer's timezone.
const WEEKDAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
const MONTHS = [
  "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December",
];

/**
 * Day dropdown content: one group per calendar month, newest first. Sorts by
 * date itself; an excluded day carries its reason after " · ".
 */
export function dayOptionGroups(
  days: { date: string; path: string }[],
  excludedReason: Map<string, string>,
): DayOptionGroup[] {
  const groups: DayOptionGroup[] = [];
  const sorted = [...days].sort((a, b) => b.date.localeCompare(a.date));
  for (const d of sorted) {
    const at = new Date(`${d.date}T00:00:00Z`);
    const month = MONTHS[at.getUTCMonth()];
    const groupLabel = `${month} ${at.getUTCFullYear()}`;
    let group = groups[groups.length - 1];
    if (group?.label !== groupLabel) {
      group = { label: groupLabel, options: [] };
      groups.push(group);
    }
    const day = `${WEEKDAYS[at.getUTCDay()]} ${at.getUTCDate()} ${month.slice(0, 3)}`;
    const reason = excludedReason.get(d.date);
    group.options.push({
      value: d.path,
      label: reason ? `${day} · ${reason.replaceAll("_", " ")}` : day,
    });
  }
  return groups;
}
