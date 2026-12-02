"""
Weekend Scheduler — Masteral and Special Programs (DNLI)
Extension of faculty_ga_remar.py (shares all helper functions).

Masteral Mode  : Saturdays only,          8:00 AM – 5:00 PM
Special Mode   : Saturdays and Sundays,   8:00 AM – 5:00 PM

Hours
-----
A weekend class holds its room and its faculty for the whole 8 AM–5 PM span
(9 hours), but the midday lunch hour is not instruction, so 8 hours count:

    8 counted hours/day  x  5 weekend days  =  40 hours per course

Every course therefore needs WEEKEND_MEETINGS_PER_COURSE (5) separate whole
weekend days. Booking is all-or-nothing — a course that cannot get all five is
reported unscheduled rather than partly booked.

Sequencing
----------
A class section takes its courses one after another in course_id order, never
two at once, so each course occupies a run of weekends and the next course
starts the week after the previous one ends. Masteral runs five consecutive
Saturdays per course; Special Program may use both days of a weekend and so
finishes the same five meetings in about half the elapsed weeks.

Meetings are tracked per (week, day), not per weekday name — Saturday of week
3 and Saturday of week 8 are different calendar days and do not conflict.

Core rules
----------
- One course = 5 whole weekend days (no splitting, no day patterns)
- One class per faculty per weekend day (no double-booking)
- Face-to-face only (no online)
- Deterministic: sections in class_id order, courses in course_id order
- No travel-time check — a whole-day class has no next class to travel to
- Weekday helper functions reused unchanged (faculty/room/class/branch checks)

Output
------
Results are written to a standalone weekend_schedule_<mode>.json, kept
entirely separate from the weekday faculty_loading.json. Each run overwrites
its own mode's file, so masteral and special never collide.

Merging into the shared faculty_loading.json is OFF by default — see
MERGE_INTO_FACULTY_LOADING below. When it is switched on, every weekend row
is tagged source = "weekend_<mode>" so re-running replaces its own rows
instead of duplicating them.

Usage:
    python faculty_loading_for_masteral_and_dnli.py masteral
    python faculty_loading_for_masteral_and_dnli.py special
    python faculty_loading_for_masteral_and_dnli.py roadmap  (read-only report)

    Optional: --weeks N   weekends the term provides (default 18). Raise it
                          when a section has more courses than 18 weekends fit.
"""

from faculty_ga_remar import (
    LAB_UNIT_TO_HOUR,
    LECTURE_UNIT_TO_HOUR,
    MAX_LOAD,
    MAIN_BRANCH_ID,
    assign_faculty,
    check_time_overlap,
    compute_load,
    engine,
    fetch_table_data,
    find_suitable_room,
    is_branch_available,
    is_class_available,
    is_faculty_available,
    is_room_available,
    metadata,
    parse_preferred_time,
    update_branch_tracker,
)
import json
import os
import random
import sys
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from sqlalchemy import Table, select, text
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

# Force UTF-8 stdout/stderr so the em-dashes/arrows in print statements below
# don't crash with UnicodeEncodeError on a non-UTF-8 console codepage (e.g.
# a plain Windows terminal). Guarded because not every stream supports
# reconfigure() (e.g. if stdout has already been replaced by something else).
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

# ---------------------------------------------------------------------------
# Reuse all shared helpers from the main scheduler.
# Importing faculty_ga_remar executes its module-level DB setup (safe — uses
# pool_pre_ping, and none of its auto-run code calls create_schedule()).
# ---------------------------------------------------------------------------

# ==============================================================
# PROGRAM CLASSIFICATION
# ==============================================================

MASTERAL_PROGRAM_CODES = {
    "MSTGENSCI",
    "MABE",
    "MAEDELST",
    "MSTBIO",
    "MIT",
    "MSMB",
    "MPA",
    "PHDEDMGT",
    "MSTMATH",
    "PHD SCIED",
    "PHDELST",
    "MAEM",
    "MABE-ET",
    "MFMAQTECH",
    "MFMPROC",
}

DNLI_PROGRAM_CODES = {
    "BSENTREPSPA",
    "BPASPA"
}


def get_program_category(program_code):
    code = str(program_code or "").strip().upper()

    if code in MASTERAL_PROGRAM_CODES:
        return "MASTERAL"

    if code in DNLI_PROGRAM_CODES:
        return "DNLI"

    return "UNCLASSIFIED"
# ==============================================================
# WEEKEND CONSTANTS
# ==============================================================


WEEKEND_START_HOUR = 8       # 8:00 AM
WEEKEND_END_HOUR = 17        # 5:00 PM

# A weekend class occupies the room and the faculty for the whole 8 AM-5 PM
# wall-clock span (9 hours), but the midday lunch hour inside that span is not
# instruction. Only WEEKEND_COUNTED_HOURS_PER_DAY counts toward a course's
# required hours, which is what makes the arithmetic land exactly on 40:
#     8 counted hours/day x 5 weekend days = 40 hours per course
# 8 AM-5 PM, used for conflict checks
WEEKEND_DAY_SPAN_HOURS = 9
WEEKEND_LUNCH_START_HOUR = 12                    # 12:00 NN
# 12:00 NN-1:00 PM, not instruction
WEEKEND_LUNCH_HOURS = 1
WEEKEND_COUNTED_HOURS_PER_DAY = WEEKEND_DAY_SPAN_HOURS - WEEKEND_LUNCH_HOURS   # 8

# instructional hours per course
COURSE_REQUIRED_HOURS = 40
WEEKEND_MEETINGS_PER_COURSE = COURSE_REQUIRED_HOURS // WEEKEND_COUNTED_HOURS_PER_DAY  # 5

# Keep the weekend schedule in its own file instead of mixing it into the
# weekday faculty_loading.json. The standalone weekend_schedule_<mode>.json is
# always written either way; this only controls the merge.
#
# Set to True to restore the old behaviour of appending the weekend rows to
# faculty_loading.json (tagged source = "weekend_<mode>"). Note that the
# backend currently reads faculty_loading.json only, so with this False the
# weekend rows will not reach the API until an endpoint is added for them.
MERGE_INTO_FACULTY_LOADING = False

# How many weekends the term provides. A course consumes
# WEEKEND_MEETINGS_PER_COURSE of them and a section's courses run one after
# another, so this caps how many courses a section can finish in one term.
# Override at the command line with --weeks N.
WEEKEND_WEEKS_HORIZON = 18

# Backwards-compatible alias - older code and reports referred to the
# whole-day block by this name.
WEEKEND_FULL_DAY_DURATION = WEEKEND_DAY_SPAN_HOURS

WEEKEND_TIME_SLOT = "8:00 AM - 5:00 PM"
WEEKEND_LUNCH_SLOT = "12:00 PM - 1:00 PM"

WEEKEND_DAYS_MASTERAL = ["Saturday"]
WEEKEND_DAYS_SPECIAL = ["Saturday", "Sunday"]

# Day order used only for sorting Excel output
_WEEKEND_DAYS_ORDER = ["Saturday", "Sunday",
                       "Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]


# ==============================================================
# INTERNAL HELPERS  (not part of the public API)
# ==============================================================

def _slot_key(day: str, week: int) -> str:
    """
    Composite tracker key naming one concrete meeting day — the weekday plus
    the week it falls in, e.g. "Saturday#W03".

    Why this exists: a course now meets on WEEKEND_MEETINGS_PER_COURSE separate
    weekend days, so "Saturday" alone is no longer a unique slot. Saturday of
    week 3 and Saturday of week 8 are different calendar days and must not
    block each other. The availability helpers imported from
    faculty_ga_remar (is_faculty_available, is_room_available,
    is_class_available) only ever use their `day` argument as an opaque dict
    key, so passing this composite string buys correct per-week conflict
    isolation with those helpers reused completely unchanged.
    """
    return f"{day}#W{week:02d}"


def _try_slot(
    day: str,
    week: int,
    cls: dict,
    rooms: list,
    faculty_id: int,
    schedule_tracker: dict,
    faculty_schedule_tracker: dict,
    class_schedule_tracker: dict,
    week_branch_trackers: dict,
    far_branch_set: set,
) -> Tuple[Optional[dict], Optional[str]]:
    """
    Test whether cls could be booked as a whole-day block on `day` of `week`.

    Read-only: this probes the trackers but never writes to them, so a caller
    can test several candidate slots and commit only once it has found all
    WEEKEND_MEETINGS_PER_COURSE days it needs.

    Returns (room_dict, None) if the slot is bookable, else (None, reason).

    Travel time is deliberately NOT checked. check_travel_time_compatible
    exists to prove a faculty can physically reach their *next* class on the
    same day; a weekend class occupies the entire day by itself, so there is
    never a second class to travel to and the check could only ever produce
    false negatives.
    """
    class_id = cls["class_id"]
    branch_id = cls.get("branch_id")
    start = WEEKEND_START_HOUR
    duration = WEEKEND_DAY_SPAN_HOURS
    slot = _slot_key(day, week)

    if not is_faculty_available(faculty_id, slot, start, duration, faculty_schedule_tracker):
        return None, f"Faculty already teaching {day} of week {week}"

    if not is_class_available(class_id, slot, start, duration, class_schedule_tracker):
        return None, f"Class section already busy {day} of week {week}"

    # The branch rule "max 1 non-Main branch per week" is scoped per week by
    # giving each week its own branch tracker, so is_branch_available's
    # week-wide scan stays inside the week being asked about instead of
    # spanning the whole term.
    branch_tracker = week_branch_trackers.setdefault(week, {})
    if not is_branch_available(faculty_id, day, branch_id, branch_tracker, far_branch_set):
        return None, f"Faculty branch conflict {day} of week {week}"

    room = find_suitable_room(
        rooms, "Lecture",
        cls.get("institute_id"), cls.get("class_size", 30),
        slot, start, duration, schedule_tracker, branch_id,
    )
    if room is None:
        return None, f"No available lecture room {day} of week {week}"

    return room, None


def _commit_slot(
    day: str,
    week: int,
    room: dict,
    cls: dict,
    faculty_id: int,
    schedule_tracker: dict,
    faculty_schedule_tracker: dict,
    class_schedule_tracker: dict,
    week_branch_trackers: dict,
) -> None:
    """Write one booked meeting day into all four trackers."""
    room_id = room["room_id"]
    class_id = cls["class_id"]
    branch_id = cls.get("branch_id")
    start = WEEKEND_START_HOUR
    duration = WEEKEND_DAY_SPAN_HOURS
    slot = _slot_key(day, week)

    # Room tracker
    schedule_tracker.setdefault(room_id, {}).setdefault(slot, []).append({
        "start_hour": start, "duration": duration,
        "class_id": class_id, "course_code": cls["course_code"],
    })

    # Faculty tracker
    faculty_schedule_tracker.setdefault(faculty_id, {}).setdefault(slot, []).append({
        "start_hour":    start,
        "duration":      duration,
        "class_id":      class_id,
        "course_code":   cls["course_code"],
        "building_name": room.get("building_name"),
        "travel_time":   room.get("time_travel", 0),
    })

    # Class section tracker
    class_schedule_tracker.setdefault(class_id, {}).setdefault(slot, []).append({
        "start_hour": start, "duration": duration,
        "faculty_id": faculty_id, "course_code": cls["course_code"],
    })

    # Branch tracker (per week)
    update_branch_tracker(faculty_id, [day], branch_id,
                          week_branch_trackers.setdefault(week, {}))


def _meeting(cls: dict, day: str, week: int, room: dict,
             meeting_index: int, meetings_total: int) -> dict:
    """
    Build one meeting dict — a single whole weekend day of a course.

    start_hour/duration describe the 8 AM-5 PM span the room and faculty are
    tied up for, which is what the conflict checks and every existing consumer
    of faculty_loading.json already read. The instructional hours that count
    toward the course's 40-hour requirement are reported separately as
    counted_hours, since the lunch hour inside that span is not instruction.
    """
    return {
        "class_id":           cls["class_id"],
        "set_name":           cls["set_name"],
        "course_level":       cls["course_level"],
        "course_code":        cls["course_code"],
        "course_id":          cls.get("course_id"),
        "program_id":         cls["program_id"],
        "program_name":       cls.get("program_name", "Unknown"),
        "program_code":       cls.get("program_code", "Unknown"),
        "program_category":   get_program_category(cls.get("program_code")),
        "institute_id":       cls.get("institute_id"),
        "type":               "Lecture",
        "day":                day,
        "week_number":        week,
        "meeting_index":      meeting_index,
        "meetings_total":     meetings_total,
        "start_hour":         WEEKEND_START_HOUR,
        "duration":           WEEKEND_DAY_SPAN_HOURS,
        "time_slot":          WEEKEND_TIME_SLOT,
        "lunch_break":        WEEKEND_LUNCH_SLOT,
        "counted_hours":      WEEKEND_COUNTED_HOURS_PER_DAY,
        "course_total_hours": WEEKEND_COUNTED_HOURS_PER_DAY * meetings_total,
        "room_id":            room["room_id"],
        "room_name":          room.get("room_name", "Unknown"),
        "room_type":          room.get("room_type", "Unknown"),
        "room_capacity":      room.get("room_capacity", 0),
        "class_size":         cls.get("class_size", 30),
        "schedule_type":      "face to face",
    }


def _unscheduled_entry(cls: dict, hours_label: str, reason: str) -> dict:
    """Build the standardised unscheduled-meetings dict used across the project."""
    return {
        "class_id":     cls["class_id"],
        "course_code":  cls["course_code"],
        "course_id":    cls.get("course_id"),
        "institute_id": cls.get("institute_id"),
        "class_size":   cls.get("class_size", 30),
        "faculty_name": cls.get("faculty_name", "Unknown"),
        "program_id":   cls["program_id"],
        "program_name": cls.get("program_name", "Unknown"),
        "program_code": cls.get("program_code", "Unknown"),
        "program_category": get_program_category(cls.get("program_code")),
        "type":         "Lecture",
        "hours":        hours_label,
        "reason":       reason,
    }


# ==============================================================
# COURSE ALLOCATOR
# ==============================================================

def schedule_weekend_course(
    cls: dict,
    rooms: list,
    faculty_id: int,
    days: List[str],
    first_week: int,
    weeks_horizon: int,
    schedule_tracker: dict,
    faculty_schedule_tracker: dict,
    unscheduled_meetings_special: list,
    class_schedule_tracker: dict,
    week_branch_trackers: dict = None,
    far_branch_set: set = None,
    meetings_required: int = None,
) -> Optional[List[dict]]:
    """
    Book one course as `meetings_required` whole weekend days, so it reaches
    its 40-hour requirement (WEEKEND_COUNTED_HOURS_PER_DAY x 5 days = 40 h).

    Allocation walks forward week by week from `first_week`, taking the
    earliest bookable (week, day) slots it finds and trying `days` in order
    within each week:

    - Masteral (days = ["Saturday"]) gives five consecutive Saturdays.
    - Special  (days = ["Saturday", "Sunday"]) can use both days of a weekend,
      so the same five meetings finish in roughly half the elapsed weeks.

    All-or-nothing: if fewer than `meetings_required` slots can be found inside
    `weeks_horizon`, nothing is committed and the course is reported
    unscheduled. A partly booked course would not meet its required hours, so
    a partial booking is never useful.

    Returns the list of meeting dicts on success, else None (appending to
    unscheduled_meetings_special).
    """
    if week_branch_trackers is None:
        week_branch_trackers = {}
    if far_branch_set is None:
        far_branch_set = set()
    if meetings_required is None:
        meetings_required = WEEKEND_MEETINGS_PER_COURSE

    booked: List[Tuple[str, int, dict]] = []   # (day, week, room)
    last_reason = "No weekend slot available"

    for week in range(first_week, weeks_horizon + 1):
        for day in days:
            room, reason = _try_slot(
                day, week, cls, rooms, faculty_id,
                schedule_tracker, faculty_schedule_tracker,
                class_schedule_tracker, week_branch_trackers, far_branch_set,
            )
            if room is not None:
                booked.append((day, week, room))
                if len(booked) >= meetings_required:
                    break
            else:
                last_reason = reason
        if len(booked) >= meetings_required:
            break

    required_hours = WEEKEND_COUNTED_HOURS_PER_DAY * meetings_required

    if len(booked) < meetings_required:
        unscheduled_meetings_special.append(_unscheduled_entry(
            cls,
            f"{required_hours}h ({meetings_required} x "
            f"{WEEKEND_COUNTED_HOURS_PER_DAY}h whole-day meetings)",
            f"Only {len(booked)} of {meetings_required} weekend day(s) bookable "
            f"within weeks {first_week}-{weeks_horizon} - {last_reason}",
        ))
        return None

    meetings = []
    for idx, (day, week, room) in enumerate(booked, start=1):
        _commit_slot(day, week, room, cls, faculty_id,
                     schedule_tracker, faculty_schedule_tracker,
                     class_schedule_tracker, week_branch_trackers)
        meetings.append(_meeting(cls, day, week, room, idx, meetings_required))
    return meetings


def schedule_masteral_class(cls, rooms, faculty_id, employment_type,
                            schedule_tracker, faculty_schedule_tracker,
                            unscheduled_meetings_special, class_schedule_tracker,
                            week_branch_trackers=None, far_branch_set=None,
                            first_week=1, weeks_horizon=None):
    """
    Masteral: Saturdays only. Thin wrapper over schedule_weekend_course.

    NOTE: the branch-tracker argument is now keyed by week
    ({week: {faculty_id: {day: {branch_ids}}}}), not by day.
    """
    return schedule_weekend_course(
        cls, rooms, faculty_id, WEEKEND_DAYS_MASTERAL,
        first_week, weeks_horizon or WEEKEND_WEEKS_HORIZON,
        schedule_tracker, faculty_schedule_tracker,
        unscheduled_meetings_special, class_schedule_tracker,
        week_branch_trackers, far_branch_set,
    )


def schedule_special_program_class(cls, rooms, faculty_id, employment_type,
                                   schedule_tracker, faculty_schedule_tracker,
                                   unscheduled_meetings_special, class_schedule_tracker,
                                   week_branch_trackers=None, far_branch_set=None,
                                   first_week=1, weeks_horizon=None):
    """
    Special Program / DNLI: Saturdays and Sundays. Thin wrapper over
    schedule_weekend_course.

    NOTE: the branch-tracker argument is now keyed by week
    ({week: {faculty_id: {day: {branch_ids}}}}), not by day.
    """
    return schedule_weekend_course(
        cls, rooms, faculty_id, WEEKEND_DAYS_SPECIAL,
        first_week, weeks_horizon or WEEKEND_WEEKS_HORIZON,
        schedule_tracker, faculty_schedule_tracker,
        unscheduled_meetings_special, class_schedule_tracker,
        week_branch_trackers, far_branch_set,
    )


# ==============================================================
# SCHEDULE VALIDATION
# ==============================================================

def validate_weekend_schedule(schedule: list) -> List[str]:
    """
    Check the finished schedule for faculty/room/class double-booking and for
    courses that did not reach their required hours.

    Conflicts are checked per concrete meeting day - (week_number, day) - not
    per weekday name, because the same weekday in two different weeks is two
    different calendar days and is not a conflict.
    """
    conflicts: List[str] = []

    slots: Dict[tuple, list] = {}
    for m in schedule:
        slots.setdefault((m.get("week_number"), m.get("day")), []).append(m)

    for slot_key in sorted(slots, key=lambda k: (k[0] or 0, str(k[1]))):
        week, day = slot_key
        day_meetings = slots[slot_key]
        for key, label in (("class_id", "Class"), ("room_id", "Room"),
                           ("faculty_id", "Faculty")):
            groups: Dict[int, list] = {}
            for m in day_meetings:
                val = m.get(key)
                if val is None:
                    continue
                groups.setdefault(val, []).append(m)

            for val, meetings in groups.items():
                for i in range(len(meetings)):
                    for j in range(i + 1, len(meetings)):
                        m1, m2 = meetings[i], meetings[j]
                        if check_time_overlap(
                                m1["start_hour"], m1["duration"],
                                m2["start_hour"], m2["duration"]):
                            conflicts.append(
                                f"{label} conflict (id={val}) on {day} week {week}: "
                                f"{m1['course_code']} vs {m2['course_code']}"
                            )

    # Hour completeness - a scheduled course must reach its full requirement.
    per_course: Dict[tuple, list] = {}
    for m in schedule:
        per_course.setdefault(
            (m.get("class_id"), m.get("course_code")), []).append(m)

    for key in sorted(per_course, key=lambda k: (k[0] or 0, str(k[1]))):
        meetings = per_course[key]
        got = sum(m.get("counted_hours", 0) for m in meetings)
        need = meetings[0].get("course_total_hours", COURSE_REQUIRED_HOURS)
        if got != need:
            conflicts.append(
                f"Hour shortfall: class {key[0]} {key[1]} has "
                f"{len(meetings)} meeting(s) = {got}h, needs {need}h"
            )

    return conflicts


# ==============================================================
# ORCHESTRATOR
# ==============================================================

def create_weekend_schedule(
    faculty_loads: dict,
    rooms: list,
    mode: str,
    branch_map: dict = None,
    weeks_horizon: int = None,
) -> Tuple[list, list]:
    """
    Create a complete weekend schedule for all faculty loads.

    Each course is booked as WEEKEND_MEETINGS_PER_COURSE whole weekend days
    (40 instructional hours total). A class section takes its courses one after
    another in course_id order - never two at the same time - so the section's
    courses occupy successive runs of weekends across the term.

    Parameters
    ----------
    faculty_loads : dict
        As produced by assign_faculty() -
        {faculty_id: {faculty_name, employment_type, assigned_classes, ...}}
    rooms : list
        Room dicts from the rooms view.
    mode : str
        "masteral" -> Saturdays only
        "special"  -> Saturdays and Sundays
    branch_map : dict, optional
        {college_branch_id: college_branch_name}, for display/reporting.
    weeks_horizon : int, optional
        Weekends the term provides. Defaults to WEEKEND_WEEKS_HORIZON.

    Returns
    -------
    (complete_schedule, unscheduled_meetings_special)
    """
    if mode not in ("masteral", "special"):
        raise ValueError(
            f"Invalid mode '{mode}'. Use 'masteral' or 'special'.")

    if weeks_horizon is None:
        weeks_horizon = WEEKEND_WEEKS_HORIZON

    days = WEEKEND_DAYS_MASTERAL if mode == "masteral" else WEEKEND_DAYS_SPECIAL

    # Fresh trackers per run
    schedule_tracker = {}   # room_id    -> {slot -> [blocks]}
    faculty_schedule_tracker = {}   # faculty_id -> {slot -> [blocks]}
    class_schedule_tracker = {}   # class_id   -> {slot -> [blocks]}
    week_branch_trackers = {}   # week -> {faculty_id -> {day -> {branch_ids}}}
    far_branch_set = set()

    complete_schedule: list = []
    unscheduled_meetings_special: list = []

    mode_label = ("Masteral Program - Saturdays only"
                  if mode == "masteral"
                  else "Special Program / DNLI - Saturdays and Sundays")

    print("\n" + "=" * 80)
    print(f"  WEEKEND SCHEDULING - {mode_label}")
    print("=" * 80)
    print(f"  Block    : {WEEKEND_TIME_SLOT}  "
          f"({WEEKEND_DAY_SPAN_HOURS}h span, lunch {WEEKEND_LUNCH_SLOT} excluded"
          f" = {WEEKEND_COUNTED_HOURS_PER_DAY}h counted)")
    print(f"  Course   : {WEEKEND_MEETINGS_PER_COURSE} whole days x "
          f"{WEEKEND_COUNTED_HOURS_PER_DAY}h = {COURSE_REQUIRED_HOURS}h required")
    print(f"  Term     : {weeks_horizon} weekends available")
    print("  Mode     : Face-to-face only | No patterns | No splitting | "
          "No travel-time check")
    print("=" * 80)

    # assign_faculty() returns a faculty-major structure, but week allocation
    # belongs to the class section: a section's students take their courses one
    # after another, each course occupying a run of whole weekend days, so the
    # sequence has to be built per section.
    sections: Dict[int, list] = {}
    for faculty_id, faculty_info in faculty_loads.items():
        for cls in faculty_info.get("assigned_classes", []):
            sections.setdefault(cls["class_id"], []).append((cls, faculty_id))

    if not sections:
        print("\n  No class sections to schedule - assign_faculty() produced no "
              "assignments.\n" + "=" * 80)
        return complete_schedule, unscheduled_meetings_special

    # Up-front feasibility note: a section needs
    # (courses x WEEKEND_MEETINGS_PER_COURSE) weekends to finish everything.
    worst = max(len(v) for v in sections.values())
    weeks_needed = worst * WEEKEND_MEETINGS_PER_COURSE
    if weeks_needed > weeks_horizon:
        print(f"\n  NOTE: the busiest section has {worst} course(s), needing "
              f"{weeks_needed} weekends, but the term only has {weeks_horizon}.")
        print(f"        Courses past weekend {weeks_horizon} will be reported "
              f"unscheduled. Raise it with --weeks {weeks_needed}.")

    for class_id in sorted(sections):
        items = sections[class_id]

        # Courses in curriculum order: course_id ascending. This is what makes
        # the week sequence meaningful - the section takes course_id 5201
        # first, then 5202, and so on.
        items.sort(key=lambda it: (it[0].get("course_id") or 0))

        first_cls = items[0][0]
        print(f"\n  Section {class_id}: {first_cls.get('program_code', '?')} "
              f"{first_cls.get('set_name', '?')} - {len(items)} course(s)")

        next_week = 1
        for cls, faculty_id in items:
            faculty_info = faculty_loads[faculty_id]
            faculty_name = faculty_info["faculty_name"]
            employment_type = faculty_info.get("employment_type", "full time")

            # Carried so _unscheduled_entry can name who was assigned.
            cls["faculty_name"] = faculty_name

            print(f"    {cls.get('course_id', '?')} {cls['course_code']:<12} "
                  f"{faculty_name[:24]:<24} ", end="", flush=True)

            meetings = schedule_weekend_course(
                cls, rooms, faculty_id, days, next_week, weeks_horizon,
                schedule_tracker, faculty_schedule_tracker,
                unscheduled_meetings_special, class_schedule_tracker,
                week_branch_trackers, far_branch_set,
            )

            if meetings:
                for m in meetings:
                    m["faculty_id"] = faculty_id
                    m["faculty_name"] = faculty_name
                    m["employment_type"] = employment_type
                    m["college_branch_id"] = cls.get("branch_id")
                    m["faculty_load_unit"] = faculty_info.get("load_unit")
                    complete_schedule.append(m)

                booked_weeks = [m["week_number"] for m in meetings]
                span = (f"wk {min(booked_weeks)}-{max(booked_weeks)}"
                        if min(booked_weeks) != max(booked_weeks)
                        else f"wk {booked_weeks[0]}")
                day_names = sorted({m["day"] for m in meetings},
                                   key=_WEEKEND_DAYS_ORDER.index)
                print(f"[OK] {len(meetings)} days  {span}  "
                      f"{'/'.join(d[:3] for d in day_names)}  {WEEKEND_TIME_SLOT}")

                # The next course for this section starts after this one ends -
                # a section never runs two courses at once.
                next_week = max(booked_weeks) + 1
            else:
                print("[FAILED]")

    # Summary
    print("\n" + "=" * 80)
    print(f"  Scheduling complete: {len(complete_schedule)} meeting(s) placed,"
          f" {len(unscheduled_meetings_special)} course(s) unscheduled")
    courses_done = len({(m['class_id'], m['course_code'])
                       for m in complete_schedule})
    print(
        f"  Courses fully booked ({COURSE_REQUIRED_HOURS}h each): {courses_done}")
    print("-" * 80)

    conflicts = validate_weekend_schedule(complete_schedule)
    if conflicts:
        print(f"  WARNING: {len(conflicts)} conflict(s) detected:")
        for c in conflicts[:10]:
            print(f"    - {c}")
        if len(conflicts) > 10:
            print(f"    ... and {len(conflicts) - 10} more")
    else:
        print("  No conflicts detected.")
    print("=" * 80)

    return complete_schedule, unscheduled_meetings_special


# ==============================================================
# EXCEL EXPORT
# ==============================================================

def save_weekend_schedule_to_excel(
    schedule: list,
    unscheduled: list,
    faculty_loads: dict,
    filename: str,
    mode: str,
) -> None:
    """
    Export weekend schedule to Excel.
    Matches the column structure and visual style of the main scheduler's export.

    Sheets:
        1. Schedule by Day
        2. Schedule by Faculty
        3. Faculty Load Summary
        4. Unscheduled Classes  (only if there are any)
    """
    wb = Workbook()
    if "Sheet" in wb.sheetnames:
        wb.remove(wb["Sheet"])

    # ── Shared styles ──────────────────────────────────────────
    h_fill = PatternFill(start_color="366092",
                         end_color="366092", fill_type="solid")
    h_font = Font(bold=True, color="FFFFFF", size=12)
    u_fill = PatternFill(start_color="C00000",
                         end_color="C00000", fill_type="solid")
    border = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'), bottom=Side(style='thin'),
    )
    c_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
    mode_tag = "Masteral" if mode == "masteral" else "Special Program"

    def _header(ws, cols):
        ws.append(cols)
        for col_idx, _ in enumerate(cols, 1):
            c = ws.cell(1, col_idx)
            c.font = h_font
            c.fill = h_fill
            c.alignment = c_align
            c.border = border

    def _sort_day(day_str):
        try:
            return _WEEKEND_DAYS_ORDER.index(day_str)
        except ValueError:
            return 99

    def _apply_border_rows(ws):
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
            for cell in row:
                cell.border = border

    # ── Sheet 1: Schedule by Day ───────────────────────────────
    ws1 = wb.create_sheet(f"{mode_tag} — By Day")
    cols1 = [
        "Week", "Day", "Meeting", "Time", "Counted Hrs", "Course Code", "Type",
        "Faculty", "Employment Type", "Schedule Type", "Room", "Room Type",
        "Capacity", "Class Size", "Program Code", "Program ID", "Institute ID",
        "Class ID",
    ]
    _header(ws1, cols1)

    for entry in sorted(schedule, key=lambda x: (x.get("week_number", 0),
                                                 _sort_day(x["day"]),
                                                 x["start_hour"])):
        fid = entry.get("faculty_id")
        emp = faculty_loads.get(fid, {}).get("employment_type", "full time")
        ws1.append([
            entry.get("week_number"), entry["day"],
            f'{entry.get("meeting_index", 1)} of {entry.get("meetings_total", 1)}',
            entry["time_slot"],
            entry.get("counted_hours", WEEKEND_COUNTED_HOURS_PER_DAY),
            entry["course_code"], entry["type"],
            entry["faculty_name"], emp.title(),
            entry.get("schedule_type", "face to face").title(),
            entry["room_name"], entry["room_type"],
            entry["room_capacity"], entry["class_size"],
            entry.get("program_code", ""), entry["program_id"],
            entry["institute_id"], entry["class_id"],
        ])

    _apply_border_rows(ws1)

    # Colour-code Schedule Type column (col 10)
    for row in ws1.iter_rows(min_row=2, max_row=ws1.max_row):
        stype_cell = row[9]
        if str(stype_cell.value).lower() == "face to face":
            stype_cell.fill = PatternFill(
                start_color="70AD47", end_color="70AD47", fill_type="solid")
            stype_cell.font = Font(bold=True, color="FFFFFF")

    # Colour-code Employment Type column (col 9)
    for row in ws1.iter_rows(min_row=2, max_row=ws1.max_row):
        emp_cell = row[8]
        if str(emp_cell.value).lower() == "full time":
            emp_cell.fill = PatternFill(
                start_color="4472C4", end_color="4472C4", fill_type="solid")
            emp_cell.font = Font(bold=True, color="FFFFFF")
        else:
            emp_cell.fill = PatternFill(
                start_color="ED7D31", end_color="ED7D31", fill_type="solid")
            emp_cell.font = Font(bold=True, color="FFFFFF")

    for col in range(1, len(cols1) + 1):
        ws1.column_dimensions[get_column_letter(col)].width = 15
    ws1.column_dimensions['A'].width = 8   # Week
    ws1.column_dimensions['C'].width = 10  # Meeting
    ws1.column_dimensions['D'].width = 22  # Time
    ws1.column_dimensions['H'].width = 27  # Faculty
    ws1.column_dimensions['I'].width = 18  # Employment Type

    # ── Sheet 2: Schedule by Faculty ──────────────────────────
    ws2 = wb.create_sheet(f"{mode_tag} — By Faculty")
    cols2 = [
        "Faculty Name", "Faculty ID", "Employment Type", "Day", "Time",
        "Course Code", "Type", "Room", "Counted Hrs", "Class ID", "Program Code",
    ]
    _header(ws2, cols2)

    for entry in sorted(
            schedule,
            key=lambda x: (x["faculty_name"], x.get("week_number", 0),
                           _sort_day(x["day"]), x["start_hour"])):
        fid = entry.get("faculty_id")
        emp = faculty_loads.get(fid, {}).get("employment_type", "full time")
        ws2.append([
            entry["faculty_name"], fid, emp.title(),
            f'{entry["day"]} W{entry.get("week_number", "?")}',
            entry["time_slot"], entry["course_code"],
            entry["type"], entry["room_name"],
            entry.get("counted_hours", WEEKEND_COUNTED_HOURS_PER_DAY),
            entry["class_id"], entry.get("program_code", ""),
        ])

    _apply_border_rows(ws2)
    for row in ws2.iter_rows(min_row=2, max_row=ws2.max_row):
        emp_cell = row[2]
        if str(emp_cell.value).lower() == "full time":
            emp_cell.fill = PatternFill(
                start_color="4472C4", end_color="4472C4", fill_type="solid")
            emp_cell.font = Font(bold=True, color="FFFFFF")
        else:
            emp_cell.fill = PatternFill(
                start_color="ED7D31", end_color="ED7D31", fill_type="solid")
            emp_cell.font = Font(bold=True, color="FFFFFF")

    ws2.column_dimensions['A'].width = 27
    ws2.column_dimensions['C'].width = 18
    ws2.column_dimensions['E'].width = 22

    # ── Sheet 3: Faculty Load Summary ─────────────────────────
    ws3 = wb.create_sheet("Faculty Load Summary")
    cols3 = [
        "Faculty Name", "Faculty ID", "Employment Type",
        "Max Load", "Total Courses", "Total Units", "Load Status",
    ]
    _header(ws3, cols3)

    for fid, info in sorted(faculty_loads.items(), key=lambda x: x[1]["faculty_name"]):
        emp = info.get("employment_type", "full time")
        load_unit = info.get("load_unit", MAX_LOAD)
        total_u = info["total_units"]
        status = "FULL" if total_u >= load_unit else (
            "PARTIAL" if total_u > 0 else "NONE")
        ws3.append([
            info["faculty_name"], fid, emp.title(),
            load_unit, len(info["assigned_classes"]), round(
                total_u, 2), status,
        ])

    _apply_border_rows(ws3)
    _STATUS_COLORS = {
        "FULL":    ("00B050", "FFFFFF"),
        "PARTIAL": ("FFC000", "000000"),
        "NONE":    ("FF0000", "FFFFFF"),
    }
    for row in ws3.iter_rows(min_row=2, max_row=ws3.max_row):
        sc = row[6]
        fg, fc = _STATUS_COLORS.get(str(sc.value), ("FFFFFF", "000000"))
        sc.fill = PatternFill(start_color=fg, end_color=fg, fill_type="solid")
        sc.font = Font(bold=True, color=fc)
        for cell in row:
            cell.border = border

    ws3.column_dimensions['A'].width = 27
    ws3.column_dimensions['C'].width = 18

    # ── Sheet 4: Unscheduled Classes ──────────────────────────
    if unscheduled:
        ws4 = wb.create_sheet("Unscheduled Classes")
        cols4 = [
            "Course Code", "Type", "Hours", "Class ID",
            "Faculty", "Program Code", "Reason",
        ]
        ws4.append(cols4)
        for col_idx, _ in enumerate(cols4, 1):
            c = ws4.cell(1, col_idx)
            c.font = h_font
            c.fill = u_fill
            c.alignment = c_align
            c.border = border

        for entry in unscheduled:
            ws4.append([
                entry["course_code"], entry["type"], entry["hours"],
                entry["class_id"], entry.get("faculty_name", "Unknown"),
                entry.get("program_code", "Unknown"), entry["reason"],
            ])
        _apply_border_rows(ws4)
        ws4.column_dimensions['A'].width = 15
        ws4.column_dimensions['G'].width = 45

    wb.save(filename)
    print(f"[INFO] Excel saved to: {filename}")


# ==============================================================
# CURRICULUM ROADMAP  (read-only reference report — no scheduling)
# ==============================================================
# Answers: "what is the chronological order of courses each Masteral/DNLI
# program's students take, and how many hours per week does each need?"
# Purely a reference report built from classess_course_iads — it does not
# assign faculty, place times/rooms, or write anything back to the database.
#
# Chronological order = program_code -> curriculum_start_year -> course_level
# (Year) -> course_id ascending. course_id ordering already matches curriculum
# intent within a year (verified against real data, e.g. FCSCI 601 -> 602 -> 603).
# Hours/week per course reuses the scheduler's own unit->hour conversion.
# ==============================================================

def _curriculum_sort_key(cls: dict) -> tuple:
    """
    Curriculum chronological order for a course: program -> curriculum start
    year -> year level -> course_id ascending (same key build_curriculum_roadmap
    uses). Sorting a faculty's assigned_classes with this gives earlier-sequence
    courses (e.g. 1st Year before 2nd Year) PRIORITY when scheduling — since
    Masteral/Special classes are whole-day blocks and only 1 (Masteral) or 2
    (Special) weekend slots exist per faculty, whichever class is attempted
    first wins the slot when they'd otherwise compete for it.
    """
    return (
        cls.get("program_code") or "",
        cls.get("curriculum_start_year") or 0,
        cls.get("course_level") or 0,
        cls.get("course_id") or 0,
    )


def _ordinal(n: int) -> str:
    """1 -> '1st', 2 -> '2nd', 3 -> '3rd', 4 -> '4th', ..."""
    if 10 <= n % 100 <= 20:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def load_curriculum_courses() -> List[dict]:
    """
    Fetch classess_course_iads and reduce it to one row per distinct
    (program_code, curriculum_start_year, course_id) — the raw table has one
    row per (class, course), and a course only needs to appear once here even
    if multiple class sections (e.g. "1st Year - A", "1st Year - B") share it.
    """
    raw = _load_via_view_or_sql(
        _IADS_CLASS_VIEWS, _IADS_CLASSES_SQL, "Masteral/DNLI curriculum")

    seen = set()
    courses = []
    for row in raw:
        key = (row.get("program_code"), row.get(
            "curriculum_start_year"), row.get("course_id"))
        if key in seen:
            continue
        seen.add(key)
        courses.append(row)
    return courses


def build_curriculum_roadmap(courses: List[dict]) -> List[dict]:
    """
    Group courses into program -> curriculum_start_year -> year_level, each
    sorted by course_id ascending (the chronological order within that year).
    Returns a flat list of rows ready for printing/export.
    """
    groups: Dict[tuple, list] = {}
    for c in courses:
        key = (c.get("program_code", "Unknown"), c.get(
            "curriculum_start_year"), c.get("course_level"))
        groups.setdefault(key, []).append(c)

    flat_rows = []
    for (program_code, start_year, year_level), group in groups.items():
        group.sort(key=lambda c: c.get("course_id", 0))
        for order, c in enumerate(group, start=1):
            lec_units = c.get("course_lec", 0) or 0
            lab_units = c.get("course_lab", 0) or 0
            lec_hours = lec_units * LECTURE_UNIT_TO_HOUR
            lab_hours = lab_units * LAB_UNIT_TO_HOUR
            flat_rows.append({
                "program_code": program_code,
                "program_name": c.get("program_name", "Unknown"),
                "curriculum_start_year": start_year,
                "year_level": year_level,
                "order_in_year": order,
                "course_id": c.get("course_id"),
                "course_code": c.get("course_code"),
                "course_title": (c.get("course_title") or "").strip(),
                "lec_units": lec_units,
                "lab_units": lab_units,
                "lec_hours_per_week": lec_hours,
                "lab_hours_per_week": lab_hours,
                "total_hours_per_week": lec_hours + lab_hours,
            })

    flat_rows.sort(key=lambda r: (
        r["program_code"], r["curriculum_start_year"] or 0, r["year_level"] or 0, r["order_in_year"]))
    return flat_rows


def print_curriculum_roadmap(rows: List[dict]) -> None:
    """Print the roadmap grouped by program -> curriculum year -> year level."""
    print("\n" + "=" * 78)
    print("  MASTERAL / DNLI CURRICULUM ROADMAP  (chronological order + hours/week)")
    print("=" * 78)

    by_program: Dict[tuple, list] = {}
    for r in rows:
        by_program.setdefault(
            (r["program_code"], r["curriculum_start_year"]), []).append(r)

    for (program_code, start_year), prog_rows in sorted(by_program.items()):
        program_name = prog_rows[0]["program_name"]
        print(f"\n{program_code} — {program_name}  (curriculum {start_year})")
        print("-" * 78)
        current_year = None
        year_total = 0.0
        program_total = 0.0
        for r in prog_rows:
            if r["year_level"] != current_year:
                if current_year is not None:
                    print(
                        f"    {'':>4}{'':<40}{'':>10}{'':>8} {year_total:>6.1f}h/wk (year total)")
                current_year = r["year_level"]
                year_total = 0.0
                print(f"  {_ordinal(current_year)} Year")
            print(f"    {r['order_in_year']:>2}. {r['course_code']:<12} {r['course_title'][:38]:<38} "
                  f"lec {r['lec_units']:>2}u/lab {r['lab_units']:>2}u  "
                  f"= {r['total_hours_per_week']:>5.1f}h/wk")
            year_total += r["total_hours_per_week"]
            program_total += r["total_hours_per_week"]
        print(
            f"    {'':>4}{'':<40}{'':>10}{'':>8} {year_total:>6.1f}h/wk (year total)")
        print(f"  {'PROGRAM TOTAL':<66} {program_total:>6.1f}h/wk")

    print("=" * 78)


def save_curriculum_roadmap(rows: List[dict], output_dir: str, timestamp: str) -> None:
    """Export the roadmap to Excel + JSON in output_dir."""
    xlsx_path = os.path.join(
        output_dir, f"curriculum_roadmap_{timestamp}.xlsx")
    json_path = os.path.join(
        output_dir, f"curriculum_roadmap_{timestamp}.json")

    wb = Workbook()
    hdr_fill = PatternFill(start_color="305496",
                           end_color="305496", fill_type="solid")
    hdr_font = Font(bold=True, color="FFFFFF")

    ws = wb.active
    ws.title = "Curriculum Roadmap"
    headers = ["Program Code", "Program Name", "Curriculum Start Year", "Year Level",
               "Order", "Course Code", "Course Title", "Lec Units", "Lab Units",
               "Lec Hours/wk", "Lab Hours/wk", "Total Hours/wk"]
    ws.append(headers)
    for c in ws[1]:
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal='center')

    for r in rows:
        ws.append([
            r["program_code"], r["program_name"], r["curriculum_start_year"], r["year_level"],
            r["order_in_year"], r["course_code"], r["course_title"],
            r["lec_units"], r["lab_units"], r["lec_hours_per_week"],
            r["lab_hours_per_week"], r["total_hours_per_week"],
        ])

    for i, h in enumerate(headers, 1):
        ws.column_dimensions[get_column_letter(
            i)].width = max(12, len(str(h)) + 3)
    ws.column_dimensions['G'].width = 45  # Course Title

    wb.save(xlsx_path)

    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump({"generated_at": timestamp, "roadmap": rows},
                  fh, indent=2, ensure_ascii=False, default=str)

    print(f"[INFO] Excel saved to: {xlsx_path}")
    print(f"[INFO] JSON  saved to: {json_path}")


# ==============================================================
# DATA LOADING
# ==============================================================
# The Masteral/DNLI programs live in institute IADS (institute_id 67). The
# weekday scheduler's own feed view, classes_course, filters them out with an
# explicit `institute_code <> 'IADS'`, so this module needs its own feed.
#
# Historically that feed was a set of dedicated DB views (classess_course_iads
# — note the double "s", which matched the view's actual typo'd name —
# faculty_expertise_courses_iads and rooms_view_mas_sp). Those views do not
# exist in every database this runs against, so each loader below tries the
# view first and falls back to deriving the same rows from the base tables.
# The fallback mirrors classes_course's join exactly, with the IADS filter
# inverted — nothing new is invented, and nothing is written back.
# ==============================================================

IADS_INSTITUTE_CODE = "IADS"

# The class-course view is spelled differently across databases: older ones
# carry the original typo ("classess", double "s"), newer ones the corrected
# spelling. Tried in order.
_IADS_CLASS_VIEWS = ["classes_course_iads", "classess_course_iads"]

# Mirrors classes_course, with `institute_code = 'IADS'` instead of `<> 'IADS'`
# and without that view's hardcoded course_semester filter (weekend terms do
# not line up with the weekday semester numbering).
_IADS_CLASSES_SQL = """
SELECT c.class_id, c.program_id, p.program_name, p.program_code,
       p.institute_id, c.class_size, c.college_branch_id AS branch_id,
       c.set_name, cl.course_id, cl.course_code, cl.course_title,
       cl.course_lab, cl.course_lec, cl.course_level, cl.course_semester,
       curr.curriculum_id, curr.curriculum_start_year, i.institute_code
FROM classes c
JOIN curricula curr
  ON curr.program_id = c.program_id
 AND curr.curriculum_id = (
       SELECT cs.curriculum_id FROM curricula cs
        WHERE cs.program_id = c.program_id
          AND cs.curriculum_start_year <= (YEAR(NOW()) - (CASE
                WHEN c.set_name LIKE '1st Year%' THEN 0
                WHEN c.set_name LIKE '2nd Year%' THEN 1
                WHEN c.set_name LIKE '3rd Year%' THEN 2
                WHEN c.set_name LIKE '4th Year%' THEN 3 END))
        ORDER BY cs.curriculum_start_year DESC LIMIT 1)
JOIN curriculum_courses cc ON cc.curriculum_id = curr.curriculum_id
JOIN courses cl
  ON cl.course_id = cc.course_id
 AND cl.course_level = (CASE
       WHEN c.set_name LIKE '1st Year%' THEN 1
       WHEN c.set_name LIKE '2nd Year%' THEN 2
       WHEN c.set_name LIKE '3rd Year%' THEN 3
       WHEN c.set_name LIKE '4th Year%' THEN 4 END)
LEFT JOIN programs p ON p.program_id = c.program_id
LEFT JOIN institutes i ON i.institute_id = p.institute_id
WHERE c.school_year_id = (
        SELECT school_year_id FROM latest_active_school_year LIMIT 1)
  AND i.institute_code = :iads
ORDER BY c.class_id, cl.course_id
"""

_IADS_FACULTY_SQL = """
SELECT fec.* FROM faculty_expertise_courses fec
JOIN programs p ON p.program_id = fec.program_id
JOIN institutes i ON i.institute_id = p.institute_id
WHERE i.institute_code = :iads
"""


def _load_via_view_or_sql(view_names, sql: str, label: str) -> List[dict]:
    """
    Read the first of `view_names` the database actually has; if none exist,
    run `sql` against the base tables instead. Prints which path was taken so
    a run is never ambiguous about where its data came from.

    `view_names` is a list because the class-course view is spelled
    differently across databases: older ones carry the typo'd
    "classess_course_iads" (double "s"), newer ones the corrected
    "classes_course_iads". Both are tried before falling back.
    """
    if isinstance(view_names, str):
        view_names = [view_names]

    for view_name in view_names:
        try:
            table = Table(view_name, metadata, autoload_with=engine)
        except Exception:
            continue
        rows = fetch_table_data(table)
        print(f"[INFO] {label}: {len(rows)} row(s) from view '{view_name}'")
        return rows

    with engine.connect() as conn:
        rows = [dict(r) for r in
                conn.execute(text(sql), {"iads": IADS_INSTITUTE_CODE}).mappings()]
    print(f"[INFO] {label}: {len(rows)} row(s) from base tables "
          f"(none of {view_names} present)")
    return rows


# ==============================================================
# MERGE INTO faculty_loading.json
# ==============================================================

def merge_into_faculty_loading(
    json_path: str,
    schedule: list,
    unscheduled: list,
    mode: str,
    branch_map: dict,
    weeks_horizon: int,
) -> None:
    """
    Write this run's weekend rows into the shared faculty_loading.json the
    backend reads, keeping the weekday rows already in it.

    Re-runnable by design: every weekend row is tagged with
    source = "weekend_<mode>", and a run first drops all rows carrying its own
    tag before appending the new ones. Running masteral twice replaces the
    masteral rows rather than duplicating them, and leaves the special-program
    rows and the weekday rows untouched.

    CAVEAT worth knowing: faculty_ga_remar.py rewrites this file
    wholesale from its own results, so running the weekday scheduler after
    this one drops the weekend rows. Re-run this script afterwards to put them
    back. The standalone weekend_schedule_<mode>.json written alongside is the
    unmerged copy, so nothing is ever lost.
    """
    tag = f"weekend_{mode}"

    for m in schedule:
        m["source"] = tag
    for u in unscheduled:
        u["source"] = tag

    if os.path.exists(json_path):
        with open(json_path, encoding="utf-8") as fh:
            data = json.load(fh)
        print(f"[INFO] Merging into existing {os.path.basename(json_path)}")
    else:
        data = {"metadata": {}, "scheduled_meetings_special": [],
                "unscheduled_meetings_special": []}
        print(f"[INFO] {os.path.basename(json_path)} not found — creating it")

    def _keep(row):
        # Drop only this mode's previous rows. Rows written before the source
        # tag existed are identified by their weekend day instead.
        src = row.get("source")
        if src == tag:
            return False
        if src is None and row.get("day") in ("Saturday", "Sunday"):
            return False
        return True

    kept_sched = [m for m in data.get(
        "scheduled_meetings_special", []) if _keep(m)]
    kept_unsch = [u for u in data.get("unscheduled_meetings_special", [])
                  if u.get("source") != tag]

    dropped = (len(data.get("scheduled_meetings_special", [])) - len(kept_sched))
    if dropped:
        print(f"[INFO] Replaced {dropped} previous '{tag}' meeting row(s)")

    combined_sched = kept_sched + list(schedule)
    combined_unsch = kept_unsch + list(unscheduled)

    # Rebuild both groupings from the combined list so weekday and weekend
    # entries sit in the same structures the backend already consumes.
    day_order = {d: i for i, d in enumerate(
        ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
         "Saturday", "Sunday"])}

    schedule_by_room: Dict[str, list] = {}
    for e in combined_sched:
        room_name = e.get("room_name", "Online")
        # Weekend rows repeat the same weekday across several weeks, so the
        # week is part of what identifies the booking in a room's timeline.
        wk = e.get("week_number")
        day_time = (f"{e.get('day')} W{wk} {e.get('time_slot')}" if wk
                    else f"{e.get('day')} {e.get('time_slot')}")
        schedule_by_room.setdefault(room_name, []).append({
            "day_time":     day_time,
            "faculty_name": e.get("faculty_name", "Unknown"),
            "class_name":   e.get("set_name", "Unknown"),
            "course_code":  e.get("course_code", "Unknown"),
            "program_code": e.get("program_code", "Unknown"),
            "_w":  wk or 0,
            "_d":  day_order.get(e.get("day", ""), 99),
            "_h":  e.get("start_hour", 0),
        })

    schedule_by_branch: Dict[str, list] = {}
    for e in combined_sched:
        bid = e.get("college_branch_id")
        bname = branch_map.get(bid, f"Branch {bid}") if bid else "Unassigned"
        schedule_by_branch.setdefault(bname, []).append({
            "class_id":      e.get("class_id"),
            "set_name":      e.get("set_name", "Unknown"),
            "course_code":   e.get("course_code", "Unknown"),
            "program_code":  e.get("program_code", "Unknown"),
            "faculty_name":  e.get("faculty_name", "Unknown"),
            "type":          e.get("type", "Unknown"),
            "day":           e.get("day"),
            "week_number":   e.get("week_number"),
            "start_hour":    e.get("start_hour", 0),
            "duration":      e.get("duration", 0),
            "time_slot":     e.get("time_slot", "Unknown"),
            "room_name":     e.get("room_name", "Online"),
            "schedule_type": e.get("schedule_type", "Unknown"),
            "_w": e.get("week_number") or 0,
            "_d": day_order.get(e.get("day", ""), 99),
            "_h": e.get("start_hour", 0),
        })

    for grouping in (schedule_by_room, schedule_by_branch):
        for key in grouping:
            grouping[key].sort(key=lambda x: (x["_w"], x["_d"], x["_h"]))
            for item in grouping[key]:
                del item["_w"], item["_d"], item["_h"]

    # Keep whatever the weekday run recorded, update the shared totals, and
    # add a block describing this weekend run.
    meta = dict(data.get("metadata", {}))
    meta["generated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    meta["total_scheduled"] = len(combined_sched)
    meta["total_unscheduled"] = len(combined_unsch)
    meta["days"] = sorted({e.get("day") for e in combined_sched if e.get("day")},
                          key=lambda d: day_order.get(d, 99))
    meta[f"weekend_{mode}"] = {
        "generated_at":          datetime.now().isoformat(),
        "mode":                  mode,
        "scheduled_meetings_special":    len(schedule),
        "unscheduled_courses":   len(unscheduled),
        "courses_fully_booked":  len({(m["class_id"], m["course_code"])
                                      for m in schedule}),
        "days":                  (WEEKEND_DAYS_MASTERAL if mode == "masteral"
                                  else WEEKEND_DAYS_SPECIAL),
        "start_hour":            WEEKEND_START_HOUR,
        "end_hour":              WEEKEND_END_HOUR,
        "day_span_hours":        WEEKEND_DAY_SPAN_HOURS,
        "lunch_break":           WEEKEND_LUNCH_SLOT,
        "counted_hours_per_day": WEEKEND_COUNTED_HOURS_PER_DAY,
        "meetings_per_course":   WEEKEND_MEETINGS_PER_COURSE,
        "required_hours":        COURSE_REQUIRED_HOURS,
        "weeks_horizon":         weeks_horizon,
    }

    data["metadata"] = meta
    data["scheduled_meetings_special"] = combined_sched
    data["unscheduled_meetings_special"] = combined_unsch
    data["schedule_by_room"] = schedule_by_room
    data["schedule_by_branch"] = schedule_by_branch

    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False, default=str)

    print(f"[INFO] faculty_loading.json updated: {len(combined_sched)} total "
          f"meeting(s) ({len(schedule)} from this weekend run)")
    print(f"[INFO] Path: {json_path}")


# ==============================================================
# MAIN
# ==============================================================

if __name__ == "__main__":

    # Run mode: "masteral" (default) | "special" | "roadmap" (read-only report)
    argv = [a for a in sys.argv[1:]]

    # Optional --weeks N — how many weekends the term provides.
    weeks_horizon = WEEKEND_WEEKS_HORIZON
    if "--weeks" in argv:
        i = argv.index("--weeks")
        try:
            weeks_horizon = int(argv[i + 1])
            if weeks_horizon < 1:
                raise ValueError
        except (IndexError, ValueError):
            print("[ERROR] --weeks needs a positive integer, e.g. --weeks 25")
            sys.exit(1)
        del argv[i:i + 2]

    run_mode = argv[0].lower() if argv else "masteral"
    if run_mode not in ("masteral", "special", "roadmap"):
        print(
            f"[ERROR] Unknown mode '{run_mode}'. Use:  masteral | special | roadmap")
        print("        Optional: --weeks N  (weekends available in the term)")
        sys.exit(1)

    if run_mode == "roadmap":
        # Read-only curriculum reference report — no faculty assignment, no
        # scheduling, nothing written back to the database or to any schedule
        # JSON the backend reads.
        print("[INFO] Curriculum roadmap report starting (read-only)...")
        curriculum_courses = load_curriculum_courses()
        if not curriculum_courses:
            print("[WARNING] No IADS curriculum rows found — nothing to report.")
            sys.exit(0)
        roadmap_rows = build_curriculum_roadmap(curriculum_courses)
        print_curriculum_roadmap(roadmap_rows)

        output_dir = "faculty_loading_output"
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        save_curriculum_roadmap(roadmap_rows, output_dir, timestamp)
        sys.exit(0)

    print(f"[INFO] Weekend Scheduler starting — mode: {run_mode}, "
          f"term: {weeks_horizon} weekends")

    # ----------------------------------------------------------
    # LOAD DATA FROM DATABASE
    # ----------------------------------------------------------
    classes_course = _load_via_view_or_sql(
        _IADS_CLASS_VIEWS, _IADS_CLASSES_SQL, "Masteral/DNLI classes")
    faculty_expertise = _load_via_view_or_sql(
        ["faculty_expertise_courses_iads"], _IADS_FACULTY_SQL, "Masteral/DNLI faculty")

    # Rooms: the dedicated weekend view if present, otherwise the general one.
    # Lecture rooms are open to every institute in
    # filter_rooms_by_type_and_institute, so the general view serves IADS
    # lecture classes correctly; only the branch has to match.
    try:
        rooms = fetch_table_data(
            Table("rooms_view_mas_sp", metadata, autoload_with=engine))
        print(
            f"[INFO] Rooms: {len(rooms)} row(s) from view 'rooms_view_mas_sp'")
    except Exception:
        rooms = fetch_table_data(
            Table("rooms_view", metadata, autoload_with=engine))
        print(f"[INFO] Rooms: {len(rooms)} row(s) from view 'rooms_view' "
              f"(view 'rooms_view_mas_sp' not present)")

    college_branches = fetch_table_data(
        Table("college_branch", metadata, autoload_with=engine))
    branch_map = {b["college_branch_id"]: b["college_branch_name"]
                  for b in college_branches}

    if not classes_course:
        print("[ERROR] No Masteral/DNLI class-course rows found. Check that the "
              "IADS programs have curricula, curriculum_courses and classes "
              "rows for the active school year.")
        sys.exit(1)

    if not faculty_expertise:
        print("[ERROR] No Masteral/DNLI faculty expertise rows found — "
              "assign_faculty() would leave every course unassigned.")
        print("        Populate faculty_expertise / faculty_expertise_courses "
              "for the IADS programs, then re-run.")
        sys.exit(1)

    # Some deployments carry a masteral/special-specific unit cap (sp_mas_unit)
    # separate from the regular weekday load_unit. assign_faculty() always
    # reads "load_unit", so remap it when the column is there.
    for f in faculty_expertise:
        sp_mas_unit = f.get("sp_mas_unit")
        if sp_mas_unit is not None:
            f["load_unit"] = sp_mas_unit
        elif f.get("load_unit") is None:
            f["load_unit"] = MAX_LOAD

    # NOTE: there is still no column distinguishing Masteral from Special
    # Program classes — program_category on the old faculty expertise view
    # mirrored institute_code, not program type. Until such a flag exists both
    # run modes read the same IADS data set and differ only in which weekend
    # days they may use (Saturday vs Saturday+Sunday).

    # ----------------------------------------------------------
    # ASSIGN FACULTY TO CLASSES
    # ----------------------------------------------------------
    faculty_loads, unassigned = assign_faculty(
        classes_course, faculty_expertise)

    if unassigned:
        print(
            f"[WARNING] {len(unassigned)} course(s) had no matching faculty.")

    # ----------------------------------------------------------
    # CREATE WEEKEND SCHEDULE
    # ----------------------------------------------------------
    complete_schedule, unscheduled_meetings_special = create_weekend_schedule(
        faculty_loads, rooms, mode=run_mode, branch_map=branch_map,
        weeks_horizon=weeks_horizon,
    )

    # Append unassigned courses to the unscheduled list
    for course in unassigned:
        bid = course.get("branch_id")
        bname = branch_map.get(bid, f"Branch {bid}") if bid else "Main"
        unscheduled_meetings_special.append({
            "class_id":     course.get("class_id"),
            "course_code":  course.get("course_code", "Unknown"),
            "course_id":    course.get("course_id"),
            "institute_id": course.get("institute_id"),
            "class_size":   course.get("class_size", 0),
            "faculty_name": "Unassigned",
            "program_id":   course.get("program_id"),
            "program_name": course.get("program_name", "Unknown"),
            "program_code": course.get("program_code", "Unknown"),
            "program_category": get_program_category(course.get("program_code")),
            "type":         "Lecture",
            "hours":        f"{COURSE_REQUIRED_HOURS}h required",
            "reason":       f"No qualified faculty — {bname}",
        })

    # ----------------------------------------------------------
    # SAVE OUTPUTS
    # ----------------------------------------------------------
    output_dir = "faculty_loading_output"
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    excel_file = os.path.join(
        output_dir, f"weekend_schedule_{run_mode}_{timestamp}.xlsx"
    )
    save_weekend_schedule_to_excel(
        complete_schedule, unscheduled_meetings_special,
        faculty_loads, excel_file, run_mode,
    )

    json_dir = os.path.join(
        "..", "backend", "src", "generated_scheduled", "json_output"
    )
    os.makedirs(json_dir, exist_ok=True)

    # Standalone copy — the unmerged record of this run, and the safety net if
    # the weekday scheduler later overwrites faculty_loading.json.
    standalone = os.path.join(json_dir, f"weekend_schedule_{run_mode}.json")
    with open(standalone, "w", encoding="utf-8") as f:
        json.dump(
            {
                "metadata": {
                    "generated_at":          datetime.now().isoformat(),
                    "mode":                  run_mode,
                    "total_scheduled":       len(complete_schedule),
                    "total_unscheduled":     len(unscheduled_meetings_special),
                    "start_hour":            WEEKEND_START_HOUR,
                    "end_hour":              WEEKEND_END_HOUR,
                    "day_span_hours":        WEEKEND_DAY_SPAN_HOURS,
                    "lunch_break":           WEEKEND_LUNCH_SLOT,
                    "counted_hours_per_day": WEEKEND_COUNTED_HOURS_PER_DAY,
                    "meetings_per_course":   WEEKEND_MEETINGS_PER_COURSE,
                    "required_hours":        COURSE_REQUIRED_HOURS,
                    "weeks_horizon":         weeks_horizon,
                    "days":                  WEEKEND_DAYS_MASTERAL if run_mode == "masteral"
                    else WEEKEND_DAYS_SPECIAL,
                },
                "scheduled_meetings_special":   complete_schedule,
                "unscheduled_meetings_special": unscheduled_meetings_special,
            },
            f, indent=2, ensure_ascii=False, default=str,
        )
    print(f"[INFO] Standalone JSON saved to: {standalone}")

    # Merge into the shared weekday file — off by default so the weekend
    # schedule stays entirely in its own file (see MERGE_INTO_FACULTY_LOADING).
    if MERGE_INTO_FACULTY_LOADING:
        merge_into_faculty_loading(
            os.path.join(json_dir, "faculty_loading.json"),
            complete_schedule, unscheduled_meetings_special,
            run_mode, branch_map, weeks_horizon,
        )
    else:
        print("[INFO] Weekend schedule kept separate; faculty_loading.json "
              "left untouched.")

    # Final output for NestJS / API consumption (unchanged behaviour).
    print("===JSON_START===")
    print(json.dumps(
        {
            "scheduled_meetings_special":   complete_schedule,
            "unscheduled_meetings_special_special": unscheduled_meetings_special,
        },
        indent=2, default=str,
    ))
    print("===JSON_END===")
