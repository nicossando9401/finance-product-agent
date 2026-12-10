"""Capacity planning: fits the ranked projects into the next quarters.

Follows the IT EntApps planning backbone:
  1. portfolio of projects   2. prioritization   3. t-shirt sizing
  4. resources and capacity (KTLO + admin taken off first)   5. project commits

Projects with a hard deadline are placed first (in rank order), then everything
else by rank. Each goes into the earliest quarter that has room and starts after
its dependencies finish; a dependency is placed before the project that needs it. Work in the first quarter is "Committed";
later quarters are "Planned"; anything that doesn't fit is "Backlog". The
result is a recommendation for the exec meeting, not a decision.
"""
import math

from .config import settings, upcoming_quarters


def project_capacity_per_quarter():
    t = settings()["team"]
    total = t["members"] * t["hours_per_quarter_each"]
    return round(total * (1 - (t["ktlo_pct"] + t["admin_pct"]) / 100))


def hours_by_quarter(p, start_q):
    """Spread a project's hours evenly over the quarters it runs (13 weeks each)."""
    n = max(1, math.ceil(p["duration_weeks"] / 13))
    return {start_q + i: p["effort_hours"] / n for i in range(n)}


def finish_date(p, quarter):
    from datetime import timedelta
    return quarter["start"] + timedelta(weeks=p["duration_weeks"])


def plan(ranked, merged_ids=frozenset()):
    """Return (assignments by id, load per quarter). `ranked` is best-first."""
    quarters = upcoming_quarters()
    cap = project_capacity_per_quarter()
    load = [0.0] * len(quarters)
    by_id = {p["id"]: p for p in ranked}
    placed = {}
    for pid in merged_ids:
        placed[pid] = {"quarter": None, "quarter_index": None, "end_index": None, "status": "Merge candidate",
                       "reason": "overlaps a higher-ranked request; merge before staffing", "finish": None, "deadline_risk": False}

    def place(p, chain=()):
        if p["id"] in placed:
            return
        if p["id"] in chain:  # circular dependency
            placed[p["id"]] = _backlog("circular dependency")
            return
        deps = [d for d in p.get("depends_on", []) if d in by_id]
        for d in deps:
            place(by_id[d], chain + (p["id"],))
        if any(placed[d]["quarter_index"] is None for d in deps):
            placed[p["id"]] = _backlog("waiting on " + ", ".join(deps))
            return
        earliest = max([placed[d]["end_index"] + 1 for d in deps], default=0)
        for qi in range(earliest, len(quarters)):
            need = hours_by_quarter(p, qi)
            if all(k < len(quarters) and load[k] + h <= cap for k, h in need.items()):
                for k, h in need.items():
                    load[k] += h
                finish = finish_date(p, quarters[qi])
                risk = bool(p.get("deadline") and finish > p["deadline"])
                placed[p["id"]] = {
                    "quarter": quarters[qi]["label"], "quarter_index": qi, "end_index": max(need),
                    "status": "Committed" if qi == 0 else "Planned", "finish": finish, "deadline_risk": risk,
                    "reason": ("fits capacity" + (f" after {', '.join(deps)}" if deps else "")
                               + (f"; finishes {finish:%b %d}, after the {p['deadline']:%b %d} deadline" if risk else "")),
                }
                return
        placed[p["id"]] = _backlog("no capacity in the planning window")

    with_deadline = [p for p in ranked if p.get("deadline") and p["deadline"] <= quarters[-1]["end"]]
    for p in with_deadline + [p for p in ranked if p not in with_deadline]:
        place(p)

    loads = [{"quarter": q["label"], "planned_hours": round(l), "capacity_hours": cap} for q, l in zip(quarters, load)]
    return placed, loads


def _backlog(reason):
    return {"quarter": None, "quarter_index": None, "end_index": None, "status": "Backlog", "reason": reason,
            "finish": None, "deadline_risk": False}
