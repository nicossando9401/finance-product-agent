"""Scores each request on five factors and turns them into one priority score.

Hours and dollars matter, but on their own they favor small automations and
undervalue projects that close control gaps or have a hard deadline. So the
score adds strategic fit, risk reduction, time criticality and reach, then
adjusts for confidence in the estimates and for size.

    Cost of Delay (1-5) = weighted sum of the five factors
    Priority (0-100)    = Cost of Delay x confidence factor / size factor x 20

Every factor comes back with the reason it got its score, so the ranking can
be explained in the meeting.
"""
from .config import as_of, objectives, settings


def _band(value, cutoffs):
    """1 + number of cutoffs the value reaches (so 1..len(cutoffs)+1)."""
    return 1 + sum(value >= c for c in cutoffs)


def annual_value_usd(r):
    return r["manual_hours_per_month"] * 12 * settings()["loaded_hourly_rate"] + r["hard_savings_usd"]


def factor_scores(r):
    s = settings()
    value = annual_value_usd(r)
    fin = _band(value, s["bands"]["financial_value_usd"])
    fin_why = (f"${value:,.0f}/yr: {r['manual_hours_per_month']:g} h/month x 12 x ${s['loaded_hourly_rate']}"
               + (f" + ${r['hard_savings_usd']:,.0f} hard savings" if r["hard_savings_usd"] else ""))

    objs = objectives()
    matched = [o for o in r["objectives"] if o in objs]
    share = sum(objs[o]["weight"] for o in matched) / max(o["weight"] for o in objs.values())
    strat = max(1, min(5, round(1 + share * 2)))
    strat_why = "Supports: " + ("; ".join(objs[o]["name"] for o in matched) or "no stated objective")

    risk = 1 + 2 * r["sox_relevant"] + (1 if r["audit_finding"] else 0) + (1 if r.get("control_gap") else 0)
    risk = min(risk, 5)
    risk_bits = (["SOX-relevant"] if r["sox_relevant"] else []) + (["open audit finding"] if r["audit_finding"] else []) \
        + ([f"control gap: {r['control_gap']}"] if r.get("control_gap") else [])
    risk_why = "; ".join(risk_bits) or "no control or compliance driver"

    if r.get("deadline"):
        days = (r["deadline"] - as_of()).days
        cut = s["bands"]["time_criticality_days"]
        time = 5 if days <= cut[0] else 4 if days <= cut[1] else 3 if days <= cut[2] else 2
        time_why = f"{days} days to {r['deadline']:%b %d, %Y} ({r['deadline_reason']})"
    else:
        time, time_why = 1, "no hard deadline"

    teams = len(r["teams_affected"])
    reach = _band(teams, s["bands"]["reach_teams"])
    reach_why = f"{teams} teams, ~{r['users_affected']:,} users"

    return {
        "financial_value": (fin, fin_why),
        "strategic_alignment": (strat, strat_why),
        "risk_reduction": (risk, risk_why),
        "time_criticality": (time, time_why),
        "reach": (reach, reach_why),
    }


def score(r):
    """Return the request with factor scores, cost of delay and priority added."""
    s = settings()
    factors = factor_scores(r)
    cod = sum(s["weights"][k] * v for k, (v, _) in factors.items())
    priority = cod * s["confidence_factor"][r["confidence"]] / s["size_factor"][r["size"]] * 20
    out = dict(r)
    out.update(
        factors={k: {"score": v, "why": why} for k, (v, why) in factors.items()},
        annual_value_usd=annual_value_usd(r),
        cost_of_delay=round(cod, 2),
        priority=round(priority, 1),
    )
    return out
