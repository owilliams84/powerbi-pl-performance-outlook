"""Draw the HTML panels on pages 01 and 02 without Power BI, check them against HTML Content
Secure's published rules, and write the DAX that checks the live model.

    python etl/html_panels_preview.py [statement.html plan.html] [state, such as "2020, Prior year"]

The figures are worked out in pandas from data/, then put through the templates the measures use.
The checks ask the model whether its measures return exactly that text. They are in two files:
etl/verify_html_panels.dax has the whole company and is committed; data/verify_html_panels_units.dax
has the regions and business units, and stays out of the repo with the rest of the ledger's detail.
"""

from __future__ import annotations

import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pandas as pd

import milestone_html as mh
from html_panels import (BASE, CARDS, CARDS_CSS, CARDS_MEASURE, DRAIN_CSS, DRAIN_MEASURE, LINE, LINES, MOST, T, TANK, TOP)
from milestone_html import fill

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def rounded(x: float, places: int = 0) -> str:
    n = Decimal(str(round(float(x), 9))).quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP)
    return str(abs(n) if n == 0 else n)


def k(v: float) -> str:
    return f"{int(rounded(v / 1000)):,}"


def money(v: float) -> str:
    return ("-" if int(rounded(v / 1000)) < 0 else "") + f"${int(rounded(abs(v) / 1000)):,}k"


def percent(p: float, over: str = "over 999") -> str:
    return (over if abs(p) > 999 else rounded(abs(p), 1)) + "%"


def load():
    f = pd.read_csv(DATA / "fact_pl.csv", parse_dates=["Date"]).merge(pd.read_csv(DATA / "dim_business_unit.csv"))
    f["Year"], f["Month"] = f.Date.dt.year, f.Date.dt.month
    lines, bridge = pd.read_csv(DATA / "dim_pl_line.csv"), pd.read_csv(DATA / "bridge_pl_account.csv")
    key = lines.set_index("PL Line")["PL Sort"]
    return f, {n: set(bridge[bridge["PL Sort"] == key[n]].Account_key) for n, _ in LINES}


def total(f, accounts, line, scenario, year, months=range(1, 13)):
    d = f[f.Account_key.isin(accounts[line]) & (f.Scenario == scenario) & (f.Year == year) & f.Month.isin(months)]
    return d.Amount.sum() if len(d) else None


def cards(f, accounts, y) -> str:
    def figure(line, base, scenario, year, months=range(1, 13)):
        v = total(f, accounts, line, scenario, year, months)
        b = total(f, accounts, base, scenario, year, months) if base else None
        return v if not base else v / b if v is not None and b else None

    out, first = [], None
    for name, line, base in CARDS:
        show = (lambda v: rounded(100 * v, 1) + "%") if base else money
        v, b = figure(line, base, "Forecast", y), figure(line, base, "Actual", y - 1)
        first = b if name == "Revenue" else first
        series = [[(m, figure(line, base, s, yr, [m])) for m in range(1, 13)] for s, yr in (("Forecast", y), ("Actual", y - 1))]
        seen = [p for one in series for _, p in one if p is not None]
        high, low = max([0, *seen]), min([0, *seen])
        now, then = (" ".join(f"{rounded(2 + (LINE - 4) / 11 * (m - 1), 1)},{rounded(BASE - (BASE - TOP) * (p - low) / (high - low), 1)}"
                              for m, p in one if p is not None) for one in series)
        tone = "same"
        if v is None:
            change = "<span>No forecast</span>"
        elif b is None:
            change = "<span>No year before</span>"
        else:
            d = float(rounded(100 * v, 1)) - float(rounded(100 * b, 1)) if base else 100 * (v - b) / abs(b)
            if float(rounded(abs(d), 1)) == 0:
                change = f"Level <span>with {show(b)}</span>"
            else:
                tone = "good" if d > 0 else "bad"
                change = (f"{'▲' if d > 0 else '▼'} {'over 999' if abs(d) > 999 else rounded(abs(d), 1)}"
                          f"{' pts' if base else '%'} <span>from {show(b)}</span>")
        out.append(fill(T["card"], name=name, year=y, value="None" if v is None else show(v), tone=tone, change=change, before=then, now=now))
    v, budget = figure("EBITDA", None, "Forecast", y), figure("EBITDA", None, "Budget", y)
    if v is None or budget is None:
        last = fill(T["budget"], value="None", tone="same", change=f"<span>No budget for {y}</span>")
    else:
        gap = v - budget
        level = int(rounded(gap / 1000)) == 0
        share = 100 * gap / abs(budget)
        word = "On budget" if level else f"{percent(share, 'Over 999')} {'over' if gap > 0 else 'under'}"
        last = fill(T["budget"], value=("+" if gap > 0 and not level else "") + money(gap),
                    tone="same" if level else "good" if gap > 0 else "bad", change=f"{word} <span>{money(budget)}</span>")
    key = f"Orange: {y} by month{'' if y < 2020 else ', forecast from November'}." + ("" if first is None else f" Grey: {y - 1}.")
    return fill(T["cards"], cards="".join(out), budget=last, key=key)


def drain(f, accounts, y, prior: bool, months=range(1, 11), unit: str = "") -> str:
    label = str(y - 1) if prior else "budget"
    side = ("Actual", y - 1) if prior else ("Budget", y)
    figures = [(name, total(f, accounts, line, "Actual", y, months), total(f, accounts, line, *side, months)) for line, name in LINES]
    revenue, net = figures[0], figures[4]
    if revenue[2] is None or revenue[2] <= 0 or net[1] is None:
        return fill(T["none"], title=f"Nothing to compare with {label}", why=f"There is no {'year before' if prior else 'budget'} for this selection.")
    figures = [(n, a or 0, c or 0) for n, a, c in figures]
    top = min(MOST, max([1] + [a / c for _, a, c in figures if c > 0]))
    drawn = ""
    for i, (name, a, c) in enumerate(figures):
        p, share = 100 * (a - c) / c if c > 0 else None, min(top, max(0, a / c)) if c else 0
        level = fill(T["level"], h=rounded(TANK * share / top, 1), f=rounded(1 / share if share >= .01 else 1, 3), d=rounded(TANK / top, 1)) if c > 0 else ""
        gap = ("better" if a >= c else "worse") if c <= 0 else "0.0%" if float(rounded(abs(p), 1)) == 0 else ("+" if p > 0 else "-") + percent(p, "999+")
        drawn += fill(T["line"], i=i, tone="up" if a >= c else "down", gap=gap, level=level, name=name, actual=k(a),
                      of="of" if a > 0 and c > 0 else "against", plan=k(c))
    (_, ra, rc), (_, na, nc) = figures[0], figures[4]
    r, n = 100 * (ra - rc) / rc, 100 * (na - nc) / nc if nc > 0 else None
    rr, nn = float(rounded(r, 1)), None if n is None else float(rounded(n, 1))
    if rr < 0 <= na and nn is not None and nn < rr:
        title = (f"A {percent(r)} fall in revenue became a {percent(n)} fall in profit" if prior
                 else f"A {percent(r)} miss on revenue became a {percent(n)} miss on profit")
    else:
        said = ((f"Revenue was level with {label}" if prior else "Revenue matched budget") if rr == 0
                else (f"Revenue {'rose' if rr > 0 else 'fell'} " if prior else f"Revenue {'beat' if rr > 0 else 'missed'} budget by ") + percent(r))
        result = (f"the bottom line was a loss of {money(abs(na))}" if na < 0 else f"net income was {money(na)} against {money(nc)}" if n is None
                  else "net income was level" if nn == 0
                  else (f"net income {'rose' if nn > 0 else 'fell'} " if prior else f"net income {'beat' if nn > 0 else 'missed'} it by ") + percent(n))
        title = said + (", and " if (rr >= 0) == (na >= 0 and (nn is None or nn >= 0)) else ", but ") + result
    first, last = pd.Timestamp(y, min(months), 1), pd.Timestamp(y, max(months), 1)
    period = ("" if first == last else f"{first:%B} to ") + f"{last:%B %Y}" + (f", {unit}" if unit else "")
    return fill(T["drain"], title=title, against=label, period=period, dashed=label if prior else "the budget",
                cut=" Bars stop at 150%." if any(a / c > MOST for _, a, c in figures if c > 0) else "", lines=drawn)


def main() -> None:
    f, accounts = load()
    mh.check_css(CARDS_CSS), mh.check_css(DRAIN_CSS)
    shown, files = {}, {"company": [], "units": []}

    def add(kind, label, measure, where, text):
        mh.check(text)
        shown[label, measure] = text
        files[kind].append((f"{label}: {measure}", f"CALCULATE([{measure}], {', '.join(where)})", text))

    def pages(kind, label, d, where, unit=""):
        for y in (2018, 2019, 2020):
            add(kind, f"{y}{label}", CARDS_MEASURE, [f"'Date'[Year] = {y}", *where], cards(d, accounts, y))
        for y in (2019, 2020):
            for comparison in ("Budget", "Prior year"):
                add(kind, f"{y}, {comparison}{label}", DRAIN_MEASURE,
                    [f"'Date'[Year] = {y}", f"'Plan Comparison'[Comparison] = \"{comparison}\"", *where],
                    drain(d, accounts, y, comparison != "Budget", unit=unit))

    pages("company", "", f, [])
    add("company", "June 2020, Budget", DRAIN_MEASURE, ["'Date'[Year] = 2020", "'Date'[Month No] = 6", "'Plan Comparison'[Comparison] = \"Budget\""],
        drain(f, accounts, 2020, False, [6]))
    add("company", "An account clicked", DRAIN_MEASURE, ["'Date'[Year] = 2020", "'Plan Comparison'[Comparison] = \"Budget\"", "'Account'[Account_key] = 210"],
        shown["2020, Budget", DRAIN_MEASURE])
    for column in ("Region", "Business Unit"):
        for name in sorted(f[column].unique()):
            pages("units", f", {name}", f[f[column] == name], [f"'Business Unit'[{column}] = \"{name}\""], name if column == "Business Unit" else "")
    for path, rows in ((ROOT / "etl" / "verify_html_panels.dax", files["company"]), (DATA / "verify_html_panels_units.dax", files["units"])):
        path.write_text(mh.checks_query(
            "// Pages 01 and 02, the HTML panels: run in Power BI Desktop's DAX query view, after a refresh.\n"
            f"// {len(rows)} checks. Each compares a measure with the text worked out in pandas by etl/html_panels_preview.py,\n"
            "// which wrote this file. Every row should say True.\n", rows), encoding="utf-8", newline="\n")
    print(f"HTML and stylesheets pass the visual's published rules; {len(files['company'])} + {len(files['units'])} checks written")
    if len(sys.argv) > 2:
        import build_report
        import plan_page
        state = sys.argv[3] if len(sys.argv) > 3 else "2020, Budget"
        Path(sys.argv[1]).write_text(mh.preview(build_report.build_page()[1], {CARDS_MEASURE: shown[state[:4], CARDS_MEASURE]}), encoding="utf-8")
        Path(sys.argv[2]).write_text(mh.preview(plan_page.build()[1], {DRAIN_MEASURE: shown[state, DRAIN_MEASURE]}), encoding="utf-8")


if __name__ == "__main__":
    main()
