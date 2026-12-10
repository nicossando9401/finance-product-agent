"""UAT test cases in the standard test template, with columns that adapt to each project.

Base columns follow the template used for multi-system testing (for example
Salesforce -> LogiSense -> NetSuite). For each system in the project, the sheet
gets a Tester, an Expected Result and an Actual Result column, so testers in
each system record what they saw. Evidence Link holds the screenshot proof.

Every story gets a positive test. Critical-path stories also get a negative
test, since controls have to be shown to stop the wrong thing, not just allow the right one.
"""
import csv

BASE_START = ["Test Case ID", "Jira Story #", "Business Process", "Critical Path", "Test Scenario",
              "Preconditions", "Test Steps", "Test Type", "Parent UUID", "Child UUID(s)"]
BASE_END = ["Status", "Test Date", "Evidence Link", "Defect # / Comments"]
STATUSES = ["Not Run", "Passed", "Failed", "Blocked", "Deferred (approved)"]


def testable_systems(p):
    return [s for s in p["systems"] if s not in ("AP inbox", "Bank feeds", "Claude")][:4] or p["systems"][:1]


def columns(p):
    systems = testable_systems(p)
    cols = list(BASE_START)
    first = systems[0]
    cols += [f"Expected Result – {first} Event(s) / Automation", "Acceptance Criteria", f"{first} Tester", f"Actual Result – {first}"]
    for s in systems[1:]:
        cols += [f"{s} Tester", f"Expected Result – {s}", f"Actual Result – {s}"]
    return cols + BASE_END


def _then(ac):
    return ac.split("then", 1)[1].strip().rstrip(".") if "then" in ac else ac


def _steps(ac_list):
    steps = []
    for ac in ac_list:
        given = ac.split("when")[0].replace("Given", "").strip(" ,")
        when = ac.split("when", 1)[1].split("then")[0].strip(" ,") if "when" in ac else ""
        steps.append(f"Set up: {given}" if given else "")
        if when:
            steps.append(f"Do: {when}")
    steps = [s for s in dict.fromkeys(steps) if s]
    steps.append("Capture a screenshot of the result and attach it in Evidence Link")
    return " | ".join(f"{i}. {s}" for i, s in enumerate(steps, 1))


# (scenario, acceptance criterion) for the control test of each kind of story
NEGATIVE = {
    "access": ("A requester tries to approve their own request",
               "Given a requester, when they try to approve their own request, then the system blocks it and logs the attempt"),
    "rules": ("An item that fails a rule is not processed automatically",
              "Given an item that fails a rule, when the rules run, then it is not processed automatically and goes to exceptions with the reason"),
    "intake": ("A duplicate item is not processed twice",
               "Given an item that was already received, when it arrives again, then it is not processed and is flagged as a duplicate"),
    "audit": ("A user tries to edit the audit log",
              "Given a user without admin rights, when they try to edit or delete a log entry, then the change is blocked"),
    "migration": ("A record missing a required field is rejected on load",
                  "Given a record missing a required field, when the load runs, then it is rejected and listed on the exceptions report"),
    "remap": ("A value with no approved mapping is rejected",
              "Given an old value with no approved mapping, when the remap runs, then the record is rejected and listed"),
    "integrations": ("A record with an invalid value is not posted",
                     "Given a record with an invalid value, when the sync runs, then it is not posted and the owner is alerted"),
    "configure": ("An approver below the required level cannot approve",
                  "Given a request above a threshold, when an approver below the required level approves, then the approval is rejected"),
    "dependents": ("A report using retired values is caught before go-live",
                   "Given a report that uses retired values, when regression tests run after the change, then it is flagged before go-live"),
    "tie-out": ("A total that does not tie to the ledger is flagged",
                "Given a total that does not match the general ledger, when the check runs, then a warning is shown"),
    "exception": ("A reviewer outside the queue cannot close an exception",
                  "Given a reviewer outside the assigned queue, when they try to close an exception, then it is blocked"),
    "metrics": ("A shadow-mode difference is logged for review",
                "Given shadow mode, when an automated decision differs from the manual one, then the difference is logged for review"),
}
DEFAULT_NEGATIVE = ("An invalid case is stopped", "Given a case that should be stopped, when it is attempted, then it is blocked and logged")


def negative_case(epic):
    e = epic.lower()
    return next((v for k, v in NEGATIVE.items() if k in e), DEFAULT_NEGATIVE)


def _expected_for(system, story, first=False):
    if system not in story["systems"]:
        if first and not any(s in story["systems"] for s in story.get("_testable", [])):
            return "; ".join(_then(a) for a in story["acceptance_criteria"])
        return "No change expected"
    thens = [_then(a) for a in story["acceptance_criteria"]]
    return "; ".join(thens)


def build_cases(p, stories):
    systems = testable_systems(p)
    cols = columns(p)
    rows, n = [], 0
    used_negatives = set()
    for st in stories:
        variants = [("Positive", st["acceptance_criteria"], "Functional", None)]
        if st["critical"]:
            scenario, neg = negative_case(st["epic"])
            if neg not in used_negatives:  # one control test per control, not one per story
                used_negatives.add(neg)
                variants.append(("Negative", [neg], "Negative / control", scenario))
        for kind, ac, ttype, scenario in variants:
            n += 1
            row = {c: "" for c in cols}
            row.update({
                "Test Case ID": f"{p['id']}-TC{n:03d}",
                "Jira Story #": st["id"],
                "Business Process": st["epic"],
                "Critical Path": "Y" if st["critical"] else "N",
                "Test Scenario": (st["want"][0].upper() + st["want"][1:]) if kind == "Positive" else f"Control check: {scenario}",
                "Preconditions": f"Test users with the right roles in {', '.join(s for s in st['systems'] if s in systems) or systems[0]}; test data prepared",
                "Test Steps": _steps(ac),
                "Test Type": "Integration" if len(st["systems"]) > 1 and ttype == "Functional" else ttype,
                "Acceptance Criteria": " | ".join(ac),
                "Status": "Not Run",
            })
            first = systems[0]
            row[f"Expected Result – {first} Event(s) / Automation"] = _expected_for(
                first, {**st, "acceptance_criteria": ac, "_testable": systems}, first=True)
            for s in systems[1:]:
                row[f"Expected Result – {s}"] = _expected_for(s, {**st, "acceptance_criteria": ac})
            rows.append(row)
    return cols, rows


def write_csv(path, cols, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


def read_csv(path):
    with open(path) as f:
        return list(csv.DictReader(f))
