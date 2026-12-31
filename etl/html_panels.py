"""HTML panels on pages 01, P&L Statement (the KPI strip) and 02, Against Plan (how a small miss on
revenue becomes a large one on profit). Templates, stylesheets and the measures that fill them.
Installed by etl/plan_model.py, placed by etl/build_report.py and etl/plan_page.py, and worked out
a second time in pandas by etl/html_panels_preview.py.
"""

from __future__ import annotations

from pathlib import Path

from milestone_html import BASE_CSS, STILL, dax, fmt
from milestone_pbir import add_table_refs, measure as M, measure_table_tmdl, tagger, write_lines

ENTITY = "Panel Metrics"
CARDS_MEASURE, DRAIN_MEASURE = "Landing Cards HTML", "Plan Drain HTML"

# ------------------------------------------------------------------ page 01: the KPI strip

LINE, TOP, BASE = 50, 3, 25    # the small line: width, and its highest and lowest points
CARDS_CSS = BASE_CSS + """
.panel { padding: 3px 16px; }
.kpis { display: flex; gap: 14px; }
.kpi { position: relative; flex: 1; min-width: 0; border-top: 3px solid #000000; padding-top: 3px; }
.kn { font-size: 12px; line-height: 16px; color: #636366; white-space: nowrap; }
.kv { font-size: 21px; line-height: 25px; font-weight: 600; color: #000000; white-space: nowrap; }
.good, .bad, .same { font-size: 12px; line-height: 16px; font-weight: 600; white-space: nowrap; }
.good { color: #1E7A4C; } .bad { color: #B3261E; } .same { color: #3A3A3C; }
.kpi p span { font-weight: 400; color: #636366; }
.sp { position: absolute; right: 0; top: 18px; width: 50px; height: 28px; overflow: hidden; }
.veil { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: #FFFFFF; transform: translateX(100%); animation: wipe 1.4s ease-out backwards; }
@keyframes wipe { from { transform: translateX(0); } }
polyline { fill: none; } .py { stroke: #C7C7CC; stroke-width: 1.5; } .cy { stroke: #FF6A00; stroke-width: 2; }
.panel .key { margin: 3px 0 0; font-size: 11px; line-height: 14px; }
""" + STILL

# name, P&L line, the line it is a percentage of
CARDS = [("Revenue", "Revenue", None), ("EBITDA", "EBITDA", None), ("EBITDA margin", "EBITDA", "Revenue"), ("Net income", "Net Income", None)]

# ------------------------------------------------------------------ page 02: the drain

LINES = [("Revenue", "Revenue"), ("Gross Profit", "Gross profit"), ("EBITDA", "EBITDA"), ("EBIT", "EBIT"), ("Net Income", "Net income")]
TANK, MOST = 120, 1.5    # px, and the most a line can stand above its comparison before the picture stops growing
DRAIN_CSS = BASE_CSS + """
.panel .note { margin-bottom: 4px; }
.cs { display: flex; gap: 14px; } .co { flex: 1; min-width: 0; text-align: center; }
.up, .down { font-size: 18px; line-height: 24px; font-weight: 600; white-space: nowrap; animation: show .4s calc(1s + var(--i) * .35s) backwards; }
.up { color: #1E7A4C; } .down { color: #B3261E; }
.tank { position: relative; height: 120px; margin: 2px 0 6px; }
.tank i { position: absolute; left: 2px; right: 2px; bottom: 0; background: #000000; transform-origin: bottom; animation: fill .9s ease-in-out calc(.5s + var(--i) * .35s) backwards; }
.tank b { position: absolute; left: 0; right: 0; bottom: 0; border: 2px dashed #8E8E93; }
@keyframes fill { from { transform: scaleY(var(--f)); } } @keyframes show { from { opacity: 0; } }
.cn { font-size: 13px; line-height: 1.35; color: #636366; white-space: nowrap; } .cn b { font-size: 14px; color: #000000; }
""" + STILL

T = {
    "cards": "<div class='panel'><div class='kpis'>{cards}{budget}</div><p class='note key'>{key}</p></div>",
    "card": "<div class='kpi'><p class='kn'>{name}, {year}</p><p class='kv'>{value}</p><p class='{tone}'>{change}</p>"
            f"<div class='sp'><svg width='{LINE}' height='28' viewBox='0 0 {LINE} 28'>"
            "<polyline class='py' points='{before}'></polyline><polyline class='cy' points='{now}'></polyline></svg>"
            "<div class='veil'></div></div></div>",
    "budget": "<div class='kpi'><p class='kn'>EBITDA against budget</p><p class='kv'>{value}</p><p class='{tone}'>{change}</p></div>",
    "drain": "<div class='panel'><h2>{title}</h2><p class='note'>Actual against {against}, {period}, $000. Dashed: {dashed}.{cut}</p>"
             "<div class='cs'>{lines}</div></div>",
    "line": "<div class='co' style='--i:{i}'><p class='{tone}'>{gap}</p><div class='tank'>{level}</div>"
            "<p class='cn'><b>{name}</b><br>{actual} {of} {plan}</p></div>",
    "level": "<i style='height:{h}px;--f:{f}'></i><b style='height:{d}px'></b>",
    "none": "<div class='panel'><h2>{title}</h2><p class='note'>{why}</p></div>",
}


def r9(e: str, pattern: str = "0") -> str:
    """FORMAT after settling to nine decimals, so both engines round a tie the same way."""
    return fmt(f"ROUND({e}, 9)", pattern)


def k(e: str) -> str:
    """$000 with its sign, as the statement prints it: 5,893, or -12."""
    return r9(f"{e} / 1000", "#,0;-#,0;0")


def money(e: str) -> str:
    return f'IF(ROUND({e} / 1000, 0) < 0, "-", "") & "$" & {r9(f"ABS({e}) / 1000", "#,0")} & "k"'


def cards_dax() -> str:
    month = "'Date'[Month No]"
    out = ["""
VAR _y = MAX('Date'[Year])
VAR _closed = _y < CALCULATE(MAX('Date'[Year]), REMOVEFILTERS())
VAR _before = CALCULATETABLE(VALUES('Date'[Month No]), REMOVEFILTERS('Date'), 'Date'[Year] = _y - 1)
VAR _months = CALCULATETABLE(VALUES('Date'[Month No]), REMOVEFILTERS('Date'), 'Date'[Year] = _y)"""]

    def figure(line, base, scenario, year, extra=""):
        def one(which):
            return (f"CALCULATE([{scenario}], REMOVEFILTERS('P&L Line'), 'P&L Line'[PL Line] = \"{which}\", "
                    f"REMOVEFILTERS('Date'), 'Date'[Year] = {year}{extra})")
        return f"DIVIDE({one(line)}, {one(base)})" if base else one(line)

    cards = []
    for i, (name, line, base) in enumerate(CARDS, 1):
        at = f", {month} = _m"
        show = (lambda e: f'{r9(f"100 * {e}", "0.0")} & "%"') if base else money
        out.append(f"""
VAR _now{i} = ADDCOLUMNS(_months, "@V", VAR _m = {month} RETURN {figure(line, base, '_Forecast', '_y', at)})
VAR _then{i} = ADDCOLUMNS(_before, "@V", VAR _m = {month} RETURN {figure(line, base, '_Actual', '_y - 1', at)})
VAR _high{i} = MAX(0, MAX(MAXX(_now{i}, [@V]), MAXX(_then{i}, [@V])))
VAR _low{i} = MIN(0, MIN(MINX(_now{i}, [@V]), MINX(_then{i}, [@V])))
VAR _v{i} = {figure(line, base, '_Forecast', '_y')}
VAR _b{i} = {figure(line, base, '_Actual', '_y - 1')}
VAR _d{i} = {f"ROUND(100 * _v{i}, 1) - ROUND(100 * _b{i}, 1)" if base else f"DIVIDE(100 * (_v{i} - _b{i}), ABS(_b{i}))"}
VAR _t{i} = IF(ISBLANK(_v{i}) || ISBLANK(_b{i}) || ROUND(ABS(_d{i}), 1) = 0, "same", IF(_d{i} > 0, "good", "bad"))
VAR _c{i} =
    SWITCH(
        TRUE(),
        ISBLANK(_v{i}), "<span>No forecast</span>",
        ISBLANK(_b{i}), "<span>No year before</span>",
        ROUND(ABS(_d{i}), 1) = 0, "Level <span>with " & {show(f'_b{i}')} & "</span>",
        IF(_d{i} > 0, "▲ ", "▼ ") & IF(ABS(_d{i}) > 999, "over 999", {r9(f"ABS(_d{i})", "0.0")}) & "{' pts' if base else '%'} <span>from " & {show(f'_b{i}')} & "</span>"
    )""")

        def points_of(table):
            y = f"{BASE} - {BASE - TOP} * DIVIDE([@V] - _low{i}, _high{i} - _low{i}, 0)"
            return (f"CONCATENATEX(FILTER({table}, NOT ISBLANK([@V])), {r9(f'2 + {LINE - 4} / 11 * ({month} - 1)', '0.0')} & \",\" & "
                    f"{r9(y, '0.0')}, \" \", {month}, ASC)")
        cards.append(dax(T["card"].replace("{name}", name), year="_y", value=f'IF(ISBLANK(_v{i}), "None", {show(f"_v{i}")})', tone=f"_t{i}",
                         change=f"_c{i}", before=points_of(f"_then{i}"), now=points_of(f"_now{i}")))
    out.append(f"""
VAR _budget = {figure('EBITDA', None, '_Budget', '_y')}
VAR _gap = _v2 - _budget
VAR _share = DIVIDE(100 * _gap, ABS(_budget))
VAR _none = ISBLANK(_v2) || ISBLANK(_budget)
VAR _level = ROUND(_gap / 1000, 0) = 0
VAR _last =
    {dax(T['budget'], value=f'IF(_none, "None", IF(_gap > 0 && NOT _level, "+", "") & {money("_gap")})',
         tone='IF(_none || _level, "same", IF(_gap > 0, "good", "bad"))',
         change=f'IF(_none, "<span>No budget for " & _y & "</span>", IF(_level, "On budget", IF(ABS(_share) > 999, "Over 999", {r9("ABS(_share)", "0.0")}) & "% " & IF(_gap > 0, "over", "under")) & " <span>" & {money("_budget")} & "</span>")')}
VAR _key =
    "Orange: " & _y & " by month" & IF(_closed, "", ", forecast from November") & "."
        & IF(ISBLANK(_b1), "", " Grey: " & (_y - 1) & ".")
VAR _cards =
    """ + "\n    & ".join(cards))
    out.append(f"\nRETURN\n    IF(NOT ISBLANK(_y), {dax(T['cards'], cards='_cards', budget='_last', key='_key')})")
    return "".join(out)


def drain_dax() -> str:
    table = ", ".join(f'({i}, "{line}", "{name}")' for i, (line, name) in enumerate(LINES))
    accounts = ("KEEPFILTERS(TREATAS(CALCULATETABLE(VALUES('PL Bridge'[Account_key]), REMOVEFILTERS('P&L Line'), "
                "'P&L Line'[PL Line] = _line), Account[Account_key]))")
    percent = 'IF(ABS({0}) > 999, "over 999", ' + r9("ABS({0})", "0.0") + ') & "%"'
    return f"""
VAR _budget = [Plan Choice] = "Budget"
VAR _against = [Plan Comparison Label]
VAR _lines =
    ADDCOLUMNS(
        {{{table}}},
        "@A", VAR _line = [Value2] RETURN CALCULATE([_Plan Actual], REMOVEFILTERS(Account), {accounts}),
        "@C", VAR _line = [Value2] RETURN CALCULATE([_Plan Comparison], REMOVEFILTERS(Account), {accounts})
    )
VAR _all = ADDCOLUMNS(_lines, "@P", IF([@C] > 0, 100 * DIVIDE([@A] - [@C], [@C])))
VAR _top = MIN({MOST}, MAX(1, MAXX(_all, IF([@C] > 0, DIVIDE([@A], [@C])))))
VAR _r = MAXX(FILTER(_all, [Value1] = 0), [@P])
VAR _n = MAXX(FILTER(_all, [Value1] = 4), [@P])
VAR _net = MAXX(FILTER(_all, [Value1] = 4), [@A])
VAR _netPlan = MAXX(FILTER(_all, [Value1] = 4), [@C])
VAR _rr = ROUND(_r, 1)
VAR _nn = ROUND(_n, 1)
VAR _rText = {percent.format('_r')}
VAR _nText = {percent.format('_n')}
VAR _said =
    SWITCH(
        TRUE(),
        _rr = 0, IF(_budget, "Revenue matched budget", "Revenue was level with " & _against),
        _rr > 0, IF(_budget, "Revenue beat budget by ", "Revenue rose ") & _rText,
        IF(_budget, "Revenue missed budget by ", "Revenue fell ") & _rText)
VAR _result =
    SWITCH(
        TRUE(),
        _net < 0, "the bottom line was a loss of " & {money('ABS(_net)')},
        ISBLANK(_n), "net income was " & {money('_net')} & " against " & {money('_netPlan')},
        _nn = 0, "net income was level",
        _nn > 0, IF(_budget, "net income beat it by ", "net income rose ") & _nText,
        IF(_budget, "net income missed it by ", "net income fell ") & _nText)
VAR _title =
    IF(_rr < 0 && _net >= 0 && _nn < _rr,
        "A " & _rText & IF(_budget, " miss on revenue became a ", " fall in revenue became a ") & _nText & IF(_budget, " miss on profit", " fall in profit"),
        _said & IF((_rr >= 0) = (_net >= 0 && (ISBLANK(_n) || _nn >= 0)), ", and ", ", but ") & _result)
VAR _first = CALCULATE(MIN('Date'[Date]), KEEPFILTERS('Date'[Is YTD] = 1))
VAR _last = CALCULATE(MAX('Date'[Date]), KEEPFILTERS('Date'[Is YTD] = 1))
VAR _period =
    IF(MONTH(_first) = MONTH(_last), "", {fmt('_first', 'mmmm')} & " to ") & {fmt('_last', 'mmmm yyyy')}
        & IF(ISFILTERED('Business Unit'[Business Unit]) && HASONEVALUE('Business Unit'[Business Unit]), ", " & VALUES('Business Unit'[Business Unit]), "")
VAR _drawn =
    CONCATENATEX(
        _all,
        VAR _a = [@A]
        VAR _c = [@C]
        VAR _p = [@P]
        VAR _i = [Value1]
        VAR _share = MIN(_top, MAX(0, DIVIDE(_a, _c)))
        VAR _good = _a >= _c
        VAR _level =
            IF(_c > 0, {dax(T['level'], h=r9(f'{TANK} * _share / _top', '0.0'), f=r9('IF(_share >= 0.01, DIVIDE(1, _share), 1)', '0.000'), d=r9(f'{TANK} / _top', '0.0'))}, "")
        RETURN
            {dax(T['line'], i='_i', tone='IF(_good, "up", "down")',
                 gap=f'IF(_c > 0, IF(ROUND(_p, 1) = 0, "0.0%", IF(_p > 0, "+", "-") & {percent.format("_p").replace("over 999", "999+")}), IF(_good, "better", "worse"))',
                 level='_level', name='[Value3]', actual=k('_a'), of='IF(_a > 0 && _c > 0, "of", "against")', plan=k('_c'))},
        "",
        [Value1], ASC
    )
RETURN
    SWITCH(
        TRUE(),
        ISBLANK(_last), BLANK(),
        NOT [Plan Comparison Available] || ISBLANK(_r) || ISBLANK(_net), {dax(T['none'], title='"Nothing to compare with " & _against', why='"There is no " & IF(_budget, "budget", "year before") & " for this selection."')},
        {dax(T['drain'], title='_title', against='_against', period='_period', dashed='IF(_budget, "the budget", _against)', cut='IF(MAXX(_all, IF([@C] > 0, DIVIDE([@A], [@C]))) > %s, " Bars stop at 150%%.", "")' % MOST, lines='_drawn')}
    )"""


def measures() -> list[dict]:
    return [
        M(CARDS_MEASURE, cards_dax(), None,
          "Page 01's KPI strip as HTML: where revenue, EBITDA, its margin and net income land for the year, each with the "
          "change on the year before, and EBITDA against budget."),
        M(DRAIN_MEASURE, drain_dax(), None,
          "Page 02's moving chart as HTML: revenue down to net income, each as a share of its own budget or prior year, for "
          "January to the October close. Clicks on the account table do not change it."),
    ]


def install_model(defn: Path) -> int:
    tag = tagger("2f1d5c7a-8e4b-4a3d-9c6e-7b8a1d2e3f40", "html-panels")
    write_lines(defn / "tables" / f"{ENTITY}.tmdl", measure_table_tmdl(
        ENTITY, measures(), tag, "HTML panels on pages 01 and 02. Generated by etl/html_panels.py - edit that, not this."))
    add_table_refs(defn / "model.tmdl", [ENTITY], after="ref table 'Plan Metrics'")
    return len(measures())
