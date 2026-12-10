"""Finance product management dashboard (Streamlit).

Run locally:   streamlit run dashboard/app.py

Three views:
  Portfolio review  the ranked pipeline for the exec meeting; execs set the quarter, capacity updates live
  Intake            any request's BRD, architecture, score breakdown and overlaps; score a new request
  Delivery          a committed project's stage gates, approvals, PRD, backlog, UAT and change/go-live docs
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from product_agent import governance  # noqa: E402
from product_agent.brd import brd_markdown  # noqa: E402
from product_agent.diagrams import architecture_graph, process_graph, to_dot, to_mermaid  # noqa: E402
from product_agent.config import OUTPUT, objectives, settings, upcoming_quarters  # noqa: E402
from product_agent.governance import STAGE_QUESTION, STAGES, gate_status, load_approvals  # noqa: E402
from product_agent.intake import enrich  # noqa: E402
from product_agent.main import load_status, run_portfolio  # noqa: E402
from product_agent.scoring import score  # noqa: E402
from product_agent.uat import read_csv  # noqa: E402

BLUE, ORANGE, AQUA, GRAY = "#257de0", "#f47230", "#00b894", "#9a9a9a"
INK, MUTED, GRID = "#191919", "#666666", "#ececec"
STATUS_COLOR = {"Committed": BLUE, "Planned": ORANGE, "Backlog": GRAY, "Merge candidate": "#c9c9c9"}

st.set_page_config(page_title="Finance Product Management", page_icon="📋", layout="wide")


@st.cache_data
def portfolio():
    return run_portfolio()


@st.cache_data
def delivery():
    return json.loads((OUTPUT / "delivery.json").read_text())


def diagram(graph, direction="LR"):
    """Draw with Graphviz (rendered by Streamlit, no internet needed); Mermaid source kept for docs."""
    st.graphviz_chart(to_dot(graph, direction), width="stretch")
    with st.expander("Mermaid source (paste into docs, Confluence or GitHub)"):
        st.code(to_mermaid(graph, direction), language=None)


def axis_cfg(chart):
    return (chart.configure_view(strokeWidth=0)
            .configure_axis(domainColor="#d0d0d0", tickColor="#d0d0d0", labelColor=MUTED, titleColor=MUTED, gridColor=GRID)
            .configure_legend(labelColor=INK, titleColor=MUTED, orient="top"))


pf = portfolio()
projects = pf["projects"]
by_id = {p["id"]: p for p in projects}
quarters = [q["label"] for q in upcoming_quarters()]
cap = pf["capacity_per_quarter"]

st.title("Finance product management: portfolio and delivery")
st.caption(f"{settings()['company']}. Intake agent scores and plans the pipeline; delivery agent runs each project through "
           f"SOX-ready stage gates. Mode: {pf['mode']}. All data is fictional.")
tab_pf, tab_in, tab_dl = st.tabs(["Portfolio review", "Intake", "Delivery"])

# =============================================================== portfolio review
with tab_pf:
    committed = [p for p in projects if p["plan"]["status"] == "Committed"]
    c = st.columns(4)
    c[0].metric("Requests scored", len(projects))
    c[1].metric(f"Recommended for {quarters[0]}", len(committed))
    c[2].metric("Overlaps flagged", len(pf["overlaps"]))
    c[3].metric("Deadline risks", sum(bool(p["plan"].get("deadline_risk")) for p in projects))

    st.subheader("Ranked pipeline")
    st.caption("Priority = cost of delay (value, strategy, risk, urgency, reach) × confidence ÷ size. Hover a bar for the breakdown.")
    df = pd.DataFrame([{
        "label": f"{p['rank']}. {p['id']} · {p['title'] if len(p['title']) <= 52 else p['title'][:50] + '…'}", "priority": p["priority"], "status": p["plan"]["status"],
        "quarter": p["plan"]["quarter"] or "", "size": p["size"], "cod": p["cost_of_delay"],
        **{k: v["score"] for k, v in p["factors"].items()},
    } for p in projects])
    bars = alt.Chart(df).mark_bar(cornerRadiusEnd=4, height=16).encode(
        x=alt.X("priority:Q", title="Priority (0-100)", scale=alt.Scale(domain=[0, 100]), axis=alt.Axis(tickCount=5)),
        y=alt.Y("label:N", sort=None, title=None,
                axis=alt.Axis(labelColor=INK, labelLimit=420, labelFontSize=12, labelOverlap=False, ticks=False, grid=False)),
        color=alt.Color("status:N", title="Recommendation", scale=alt.Scale(domain=list(STATUS_COLOR), range=list(STATUS_COLOR.values()))),
        tooltip=[alt.Tooltip("label:N", title="Project"), alt.Tooltip("priority:Q", title="Priority"),
                 alt.Tooltip("status:N", title="Recommendation"), alt.Tooltip("quarter:N", title="Quarter"),
                 alt.Tooltip("size:N", title="Size"), alt.Tooltip("cod:Q", title="Cost of delay"),
                 alt.Tooltip("financial_value:Q", title="Financial value"), alt.Tooltip("strategic_alignment:Q", title="Strategic fit"),
                 alt.Tooltip("risk_reduction:Q", title="Risk reduction"), alt.Tooltip("time_criticality:Q", title="Time criticality"),
                 alt.Tooltip("reach:Q", title="Reach")])
    vals = alt.Chart(df).mark_text(align="left", dx=4, fontSize=11, color=MUTED).encode(
        x="priority:Q", y=alt.Y("label:N", sort=None), text=alt.Text("priority:Q", format=".0f"))
    st.altair_chart(axis_cfg((bars + vals).properties(height=26 * len(df))), width="stretch")

    st.subheader("Top 10 and quarter plan")
    st.caption("The agent's recommendation is pre-filled. In the meeting, execs change the Decision column; capacity, "
               "dependencies and deadlines are re-checked below.")
    options = quarters + ["Backlog", "Merge"]
    rows = []
    for p in projects:
        rec = p["plan"]["quarter"] or ("Merge" if p["plan"]["status"] == "Merge candidate" else "Backlog")
        rows.append({"Rank": p["rank"], "ID": p["id"], "Project": p["title"], "Size": p["size"], "Hours": p["effort_hours"],
                     "Priority": p["priority"], "Agent recommends": rec, "Decision": rec, "Why": p["plan"]["reason"]})
    show_all = st.toggle("Show all requests", value=False)
    table = pd.DataFrame(rows if show_all else rows[:10])
    edited = st.data_editor(
        table, hide_index=True, width="stretch", disabled=[c for c in table.columns if c != "Decision"],
        column_config={"Decision": st.column_config.SelectboxColumn("Exec decision", options=options, required=True),
                       "Priority": st.column_config.ProgressColumn("Priority", min_value=0, max_value=100, format="%.1f"),
                       "Why": st.column_config.TextColumn("Why", width="medium")}, key="plan_editor")
    decisions = {r["ID"]: r["Decision"] for r in rows}
    decisions.update(dict(zip(edited["ID"], edited["Decision"])))

    # recompute load from decisions
    from product_agent.planning import finish_date, hours_by_quarter
    load = {q: 0.0 for q in quarters}
    issues = []
    for pid, qlabel in decisions.items():
        if qlabel in quarters:
            p = by_id[pid]
            for k, h in hours_by_quarter(p, quarters.index(qlabel)).items():
                if k < len(quarters):
                    load[quarters[k]] += h
            for dep in p.get("depends_on", []):
                dq = decisions.get(dep)
                if dq not in quarters or quarters.index(dq) >= quarters.index(qlabel):
                    issues.append(f"{pid} is scheduled for {qlabel} but depends on {dep} ({dq}).")
            if p.get("deadline"):
                fin = finish_date(p, upcoming_quarters()[quarters.index(qlabel)])
                dl = p["deadline"] if isinstance(p["deadline"], date) else date.fromisoformat(str(p["deadline"]))
                if fin > dl:
                    issues.append(f"{pid} would finish {fin:%b %d} but its deadline is {dl:%b %d} ({p['deadline_reason']}).")
        elif by_id[pid].get("deadline") and qlabel in ("Backlog", "Merge"):
            issues.append(f"{pid} has a hard deadline ({by_id[pid]['deadline_reason']}) but is not scheduled.")
    over = [q for q in quarters if load[q] > cap]
    for q in over:
        issues.append(f"{q} is over capacity: {load[q]:,.0f} of {cap:,} hours.")

    left, right = st.columns([3, 2])
    with left:
        cdf = pd.DataFrame({"quarter": quarters, "hours": [round(load[q]) for q in quarters]})
        bars = alt.Chart(cdf).mark_bar(color=BLUE, cornerRadiusEnd=4, size=38).encode(
            x=alt.X("quarter:N", title=None, sort=quarters, axis=alt.Axis(labelAngle=0, labelColor=INK)),
            y=alt.Y("hours:Q", title="Planned team hours", scale=alt.Scale(domain=[0, max(cap * 1.25, cdf.hours.max() * 1.1)])),
            tooltip=[alt.Tooltip("quarter:N", title="Quarter"), alt.Tooltip("hours:Q", title="Planned hours", format=",")])
        rule = alt.Chart(pd.DataFrame({"cap": [cap]})).mark_rule(color=INK, strokeDash=[5, 4]).encode(y="cap:Q")
        txt = alt.Chart(pd.DataFrame({"cap": [cap], "label": [f"Capacity {cap:,} h"]})).mark_text(
            align="left", dx=4, dy=-7, color=MUTED, fontSize=11).encode(y="cap:Q", x=alt.value(0), text="label:N")
        st.markdown("**Capacity by quarter** (after KTLO and admin)")
        st.altair_chart(axis_cfg((bars + rule + txt).properties(height=260)), width="stretch")
    with right:
        st.markdown("**Checks on this plan**")
        if issues:
            for i in issues:
                st.warning(i)
        else:
            st.success("Within capacity, dependencies in order, deadlines met.")
        plan_csv = pd.DataFrame([{"ID": k, "Project": by_id[k]["title"], "Decision": v,
                                  "Agent recommends": next(r["Agent recommends"] for r in rows if r["ID"] == k)}
                                 for k, v in decisions.items()]).to_csv(index=False)
        st.download_button("Download quarter plan (CSV)", plan_csv, file_name="quarter_plan.csv")

    if pf["overlaps"]:
        st.subheader("Overlapping requests")
        for o in pf["overlaps"]:
            st.info(f"**{o['a']}** ({by_id[o['a']]['title']}) and **{o['b']}** ({by_id[o['b']]['title']}): "
                    f"similarity {o['similarity']}, shared systems {', '.join(o['shared_systems'])}. "
                    "The lower-ranked one is marked as a merge candidate so the work isn't staffed twice.")

# =============================================================== intake
with tab_in:
    pid = st.selectbox("Request", [p["id"] for p in projects], format_func=lambda x: f"{x} · {by_id[x]['title']}")
    p = by_id[pid]
    c = st.columns(5)
    c[0].metric("Rank", p["rank"])
    c[1].metric("Priority", p["priority"])
    c[2].metric(f"Size (~{p['effort_hours']} h, {p['duration_weeks']} wks)", p["size"])
    c[3].metric("Track", p["track"])
    c[4].metric(f"Recommendation ({p['plan']['status']})", p["plan"]["quarter"] or "—")

    left, right = st.columns([2, 3])
    with left:
        st.markdown("**Score breakdown**")
        fdf = pd.DataFrame([{"Factor": k.replace("_", " ").capitalize(), "Score": v["score"],
                             "Weight": settings()["weights"][k], "Why": v["why"]} for k, v in p["factors"].items()])
        st.dataframe(fdf, hide_index=True, width="stretch",
                     column_config={"Score": st.column_config.ProgressColumn("Score", min_value=0, max_value=5, format="%d"),
                                    "Why": st.column_config.TextColumn("Why", width="large")})
        st.caption(f"Cost of delay {p['cost_of_delay']} × confidence ({p['confidence']}) ÷ size ({p['size']}) → priority {p['priority']}")
        if p["overlaps"]:
            for o in p["overlaps"]:
                other = o["b"] if o["a"] == pid else o["a"]
                st.warning(f"Overlaps with {other} ({by_id[other]['title']}), similarity {o['similarity']}.")
        st.markdown("**Architecture (first draft)**")
        diagram(architecture_graph(p), "LR")
    with right:
        st.markdown(brd_markdown(p, p["rank"]).split("## Architecture")[0])

    st.divider()
    st.subheader("Score a new request")
    st.caption("Fill in the form to see where a new request would rank. With an API key, Claude can also read a free-text request.")
    with st.form("new_request"):
        a, b, cc = st.columns(3)
        title = a.text_input("Title", "Vendor payment run automation")
        typ = b.selectbox("Type", ["automation", "integration", "implementation", "enhancement", "reporting"])
        systems = cc.multiselect("Systems", ["NetSuite", "Zip", "Brex", "Okta", "Salesforce", "Workday", "Slack", "Looker"], ["NetSuite"])
        hours = a.number_input("Manual hours per month", 0, 2000, 80)
        savings = b.number_input("Hard savings per year (USD)", 0, 2_000_000, 0, step=5000)
        teams = cc.multiselect("Teams affected", ["Accounts Payable", "Accounting", "FP&A", "Procurement", "Treasury", "Tax", "Legal", "IT"], ["Accounts Payable", "Treasury"])
        objs = a.multiselect("Objectives", list(objectives()), ["scale", "close"], format_func=lambda k: objectives()[k]["name"])
        sox = b.checkbox("SOX-relevant", True)
        audit = b.checkbox("Open audit finding")
        migration = cc.checkbox("Data migration")
        conf = cc.selectbox("Confidence in the numbers", ["high", "medium", "low"], 1)
        deadline = a.date_input("Hard deadline (optional)", value=None)
        submitted = st.form_submit_button("Score it")
    if submitted:
        new = {"id": "NEW", "title": title, "type": typ, "new_system": systems[0] if typ == "implementation" and systems else None,
               "systems": systems or ["NetSuite"], "integrations": [[systems[i], systems[i + 1], "data"] for i in range(len(systems) - 1)],
               "teams_affected": teams or ["Accounting"], "users_affected": 20 * len(teams), "manual_hours_per_month": hours,
               "hard_savings_usd": savings, "sox_relevant": sox, "audit_finding": audit, "control_gap": None,
               "deadline": deadline, "deadline_reason": "stated by requester" if deadline else None, "objectives": objs,
               "data_migration": migration, "confidence": conf, "depends_on": [], "requested_by": "You", "department": "",
               "sponsor": "", "submitted": date.today(), "request_text": ""}
        n = score(enrich(new))
        pos = 1 + sum(x["priority"] > n["priority"] for x in projects)
        st.success(f"Priority **{n['priority']}** (size {n['size']}, {n['track']} track): would rank **#{pos} of {len(projects) + 1}**.")
        st.dataframe(pd.DataFrame([{"Factor": k.replace('_', ' ').capitalize(), "Score": v["score"], "Why": v["why"]}
                                   for k, v in n["factors"].items()]), hide_index=True, width="stretch")

# =============================================================== delivery
with tab_dl:
    dl = delivery()
    status = load_status()
    pid = st.selectbox("Committed project", list(dl["projects"]), format_func=lambda x: f"{x} · {by_id[x]['title']}")
    p, pk = by_id[pid], dl["projects"][pid]
    st.caption(f"Delivery status as of {dl['as_of']} (simulated mid-quarter). Track: **{p['track']}**"
               + (" · broad audience (4+ teams): sponsor sign-offs required" if p["broad_audience"] else ""))

    if "extra_approvals" not in st.session_state:
        st.session_state.extra_approvals = []
    approvals = load_approvals() + st.session_state.extra_approvals
    cases = read_csv(OUTPUT / "projects" / pid / "uat_test_cases.csv")
    cur_i = STAGES.index(pk["current_stage"])

    # chevron tracker
    cells = []
    for i, stage in enumerate(STAGES):
        state = "done" if i < cur_i else "cur" if i == cur_i else "todo"
        bg = {"done": "#cce3fd", "cur": BLUE, "todo": "#f1f1f1"}[state]
        fg = {"done": "#0e3d7e", "cur": "white", "todo": MUTED}[state]
        cells.append(f'<div style="flex:1;background:{bg};color:{fg};padding:10px 6px 10px 18px;margin-right:-10px;'
                     f'clip-path:polygon(0 0,calc(100% - 12px) 0,100% 50%,calc(100% - 12px) 100%,0 100%,12px 50%);'
                     f'font:600 13px sans-serif;text-align:center">{stage}<div style="font:400 11px sans-serif;opacity:.85">'
                     f'{STAGE_QUESTION[stage]}</div></div>')
    st.markdown(f'<div style="display:flex;margin:6px 0 14px 0">{"".join(cells)}</div>', unsafe_allow_html=True)

    left, right = st.columns([3, 2])
    with left:
        st.markdown("**Milestones**")
        mdf = pd.DataFrame([{"Stage": r["stage"], "Start": r["start"], "End": r["end"], "Exit gate": r["milestone"]}
                            for r in pk["release_plan"]])
        st.dataframe(mdf, hide_index=True, width="stretch")
        if pk.get("plan_note"):
            st.info(pk["plan_note"])
    with right:
        stage = pk["current_stage"]
        ev = set(status["projects"][pid].get("evidence", {}).get(stage, []))
        g = gate_status(p, stage, approvals, ev, cases if stage == "Test" else None)
        st.markdown(f"**Current gate: {g['gate']}**")
        if g["can_advance"]:
            st.success("All approvals and evidence are in. The project can move to the next stage.")
        for b in g["blockers"]:
            st.error(b)
        for a in g["approvers_needed"]:
            st.checkbox(f"Approval: {a}", value=a not in g["approvers_missing"], disabled=True, key=f"{pid}-{stage}-a-{a}")
        for e in g["evidence_needed"]:
            st.checkbox(f"Evidence: {e}", value=e not in g["evidence_missing"], disabled=True, key=f"{pid}-{stage}-e-{e}")
        if g["approvers_missing"]:
            with st.form(f"approve-{pid}"):
                role = st.selectbox("Record an approval (demo, not saved)", g["approvers_missing"])
                name = st.text_input("Approver name", "")
                if st.form_submit_button("Approve") and name:
                    st.session_state.extra_approvals.append({"project_id": pid, "stage": stage, "gate": g["gate"],
                                                             "approver_role": role, "approver_name": name, "decision": "Approved",
                                                             "date": date.today().isoformat(), "evidence": "", "comment": "Recorded in dashboard"})
                    st.rerun()

    docs = ["UAT test cases", "PRD", "Backlog", "Change request" if p["track"] == "change" else "Go-live readiness", "BRD", "Audit trail"]
    d_tabs = st.tabs(docs)
    base_dir = OUTPUT / "projects" / pid
    with d_tabs[0]:
        udf = pd.DataFrame(cases)
        counts = udf["Status"].value_counts()
        c = st.columns(4)
        for col, s_ in zip(c, ["Passed", "Failed", "Not Run", "Blocked"]):
            col.metric(s_, int(counts.get(s_, 0)))
        flt = st.multiselect("Status", sorted(udf["Status"].unique()), sorted(udf["Status"].unique()), key=f"flt-{pid}")
        st.dataframe(udf[udf["Status"].isin(flt)], hide_index=True, width="stretch", height=330)
        st.download_button("Download UAT workbook (CSV)", (base_dir / "uat_test_cases.csv").read_text(), file_name=f"{pid}_uat.csv")
    with d_tabs[1]:
        text = (base_dir / "PRD.md").read_text()
        st.markdown(text.split("## Future-state process")[0])
        st.markdown("## Future-state process")
        diagram(process_graph(p), "TD")
    with d_tabs[2]:
        bdf = pd.read_csv(base_dir / "backlog.csv")
        st.dataframe(bdf, hide_index=True, width="stretch")
        st.download_button("Download backlog (Jira CSV)", (base_dir / "backlog.csv").read_text(), file_name=f"{pid}_backlog.csv")
    with d_tabs[3]:
        fname = "change_request.md" if p["track"] == "change" else "go_live_readiness.md"
        st.markdown((base_dir / fname).read_text())
    with d_tabs[4]:
        st.markdown(brd_markdown(p, p["rank"]).split("## Architecture")[0])
    with d_tabs[5]:
        log = pd.DataFrame([a for a in approvals if a["project_id"] == pid])
        st.caption("Every gate approval with who, when and the evidence it was based on. This is what auditors sample.")
        st.dataframe(log, hide_index=True, width="stretch")
        st.download_button("Download audit trail (CSV)", log.to_csv(index=False), file_name=f"{pid}_approvals.csv")
