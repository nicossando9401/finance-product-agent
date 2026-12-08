"""Architecture and process diagrams, built once and drawn two ways.

Mermaid goes into the markdown documents (GitHub renders it). Graphviz DOT is
what the dashboard draws, since Streamlit renders it without any internet access.
"""


def _id(name):
    return "".join(ch for ch in name.title() if ch.isalnum()) or "n"


def architecture_graph(p):
    """Return (nodes, edges). node: (id, label, shape, highlight); edge: (src, dst, label, dashed)."""
    nodes, edges = [], []
    users = ", ".join(p["teams_affected"][:3])
    nodes.append(("users", users, "users", False))
    for s in p["systems"]:
        nodes.append((_id(s), s, "box", s == p.get("new_system")))
    entry = p.get("new_system") or p["systems"][0]
    edges.append(("users", _id(entry), "", False))
    flows = p["integrations"]
    if p["type"] in ("automation", "reporting") and flows:
        nodes += [("engine", "Rules + AI engine", "engine", False), ("review", "Reviewer queue", "users", False)]
        src, dst, what = flows[0]
        edges += [(_id(src), "engine", what, False), ("engine", _id(dst), "", False),
                  ("engine", "review", "exceptions with reasons", True)]
        flows = flows[1:]
    edges += [(_id(a), _id(b), what, False) for a, b, what in flows]
    if p["sox_relevant"]:
        nodes.append(("audit", "Audit log", "store", False))
        edges.append((_id(entry), "audit", "", True))
    return nodes, edges


def process_graph(p):
    sysm = p.get("new_system") or p["systems"][0]
    team = next((t for t in p["teams_affected"] if t != "All employees"), p["department"])
    if p["type"] == "automation":
        src = p["integrations"][0][0] if p["integrations"] else sysm
        nodes = [("a", f"{p.get('work_item', 'item').capitalize()} arrives in {src}", "users", False),
                 ("b", "AI reads it", "box", False), ("c", "Passes every rule?", "decision", False),
                 ("d", "Handled automatically", "box", True), ("e", f"Exception queue: {team}", "box", False),
                 ("f", "Reviewer decision", "decision", False), ("g", "Returned with reason", "box", False),
                 ("h", "Audit log", "store", False)]
        edges = [("a", "b", "", False), ("b", "c", "", False), ("c", "d", "yes", False), ("c", "e", "no", False),
                 ("e", "f", "", False), ("f", "d", "approve", False), ("f", "g", "reject", False),
                 ("d", "h", "", False), ("g", "h", "", False)]
    elif p["type"] == "implementation":
        record = "NetSuite" if "NetSuite" in p["systems"] else sysm
        nodes = [("a", f"Employee submits in {sysm}", "users", False), ("b", "Policy checks", "box", False),
                 ("c", "Approvals by amount, department, category", "box", False), ("d", "Approved?", "decision", False),
                 ("e", "Back to requester with reason", "box", False), ("f", f"Record created in {record}", "box", True),
                 ("g", "Audit log", "store", False)]
        edges = [("a", "b", "", False), ("b", "c", "", False), ("c", "d", "", False), ("d", "e", "no", False),
                 ("d", "f", "yes", False), ("f", "g", "", False)]
    else:
        nodes = [("a", "Change designed and approved", "users", False), ("b", "Built in sandbox", "box", False),
                 ("c", "Tested: unit, dependents, UAT", "box", False), ("d", "Change request approved?", "decision", False),
                 ("e", "Deployed to production", "box", True), ("f", "Post-deployment validation", "box", False)]
        edges = [("a", "b", "", False), ("b", "c", "", False), ("c", "d", "", False), ("d", "e", "yes", False),
                 ("d", "b", "no", False), ("e", "f", "", False)]
    return nodes, edges


def to_mermaid(graph, direction="LR"):
    nodes, edges = graph
    shape = {"box": '["{}"]', "users": '(["{}"])', "engine": '{{{{"{}"}}}}', "store": '[("{}")]', "decision": '{{"{}"}}'}
    out = [f"flowchart {direction}"]
    out += [f"  {nid}{shape[s].format(label)}" for nid, label, s, _ in nodes]
    for a, b, label, dashed in edges:
        if dashed:
            out.append(f'  {a} -. "{label}" .-> {b}' if label else f"  {a} -.-> {b}")
        else:
            out.append(f'  {a} -- "{label}" --> {b}' if label else f"  {a} --> {b}")
    out += [f"  style {nid} fill:#dbeafe,stroke:#257de0,stroke-width:2px" for nid, _, _, hi in nodes if hi]
    return "\n".join(out)


def to_dot(graph, direction="LR"):
    nodes, edges = graph
    shape = {"box": "box", "users": "box", "engine": "hexagon", "store": "cylinder", "decision": "diamond"}
    out = [f"digraph G {{ rankdir={direction}; bgcolor=transparent; nodesep=0.35; ranksep=0.5;",
           '  node [fontname="Helvetica", fontsize=11, color="#9a9a9a", fontcolor="#191919", style="rounded,filled", fillcolor="white"];',
           '  edge [fontname="Helvetica", fontsize=9, color="#9a9a9a", fontcolor="#666666"];']
    for nid, label, s, hi in nodes:
        extra = ', fillcolor="#dbeafe", color="#257de0", penwidth=2' if hi else (', fillcolor="#f4f4f4"' if s == "users" else "")
        style = ', style="filled"' if s in ("engine", "store", "decision") else ""
        out.append(f'  {nid} [label="{label}", shape={shape[s]}{style}{extra}];')
    for a, b, label, dashed in edges:
        out.append(f'  {a} -> {b} [label="{label}"{", style=dashed" if dashed else ""}];')
    return "\n".join(out) + "\n}"
