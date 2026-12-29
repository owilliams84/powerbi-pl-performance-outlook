"""Generate the measure table behind page 03, At a Glance.

    python etl/glance_model.py        then etl/plan_model.py and etl/build_report.py

Four of the measures return HTML for the HTML Content Secure visual. The markup and the styling are
in etl/glance_templates.py; this file is the figures and the words. The numbers all come from the
hand-written measures in Metrics, so this page cannot disagree with the statement.

Effect on profit is variance x display sign, the model's existing favourability rule: an overspend
and a sales shortfall both come out negative.
"""

from __future__ import annotations

from pathlib import Path

from glance_templates import dax
from milestone_pbir import add_table_refs, indent, measure as M, measure_table_tmdl, tagger, write_lines

ROOT = Path(__file__).resolve().parents[1]
DEFN = ROOT / "PL Performance and Outlook.SemanticModel" / "definition"
ENTITY = "Glance Metrics"
tag = tagger("2f1d5c7a-8e4b-4a3d-9c6e-7b8a1d2e3f40", "glance")


# en-US is pinned in every FORMAT so a width can never come out as "33,8%" on another locale.
def k(e: str) -> str:            # 1,998
    return f'FORMAT(ROUND(DIVIDE({e}, 1000), 0), "#,0", "en-US")'


def signed(e: str) -> str:       # -530
    return f'FORMAT(ROUND(DIVIDE({e}, 1000), 0), "+#,0;-#,0;0", "en-US")'


def dollars(e: str) -> str:      # $530k, never signed
    return f'"$" & {k(f"ABS({e})")} & "k"'


def pct(e: str) -> str:          # +11.7%
    return f'FORMAT(ROUND({e}, 3), "+0.0%;-0.0%;0.0%", "en-US")'


def width(e: str, scale: str) -> str:
    return f'FORMAT(99 * DIVIDE(ABS({e}), {scale}), "0.0", "en-US")'


def at_line(m: str, sort: int) -> str:
    return f"CALCULATE([{m}], REMOVEFILTERS('P&L Line'), 'P&L Line'[PL Sort] = {sort})"


LINES = """
VAR _lines =
    ADDCOLUMNS(
        FILTER(ALL('P&L Line'), 'P&L Line'[Row Type] <> "Margin"),
        "@Bud", [BUD FY],
        "@Fc", [FC FY]
    )
VAR _effects = ADDCOLUMNS(_lines, "@Eff", ([@Fc] - [@Bud]) * 'P&L Line'[Display Sign])""".strip("\n")

WORDS = ('SWITCH({n}, 1, "one", 2, "two", 3, "three", 4, "four", 5, "five", 6, "six", 7, "seven", '
         'FORMAT({n}, "0"))')


def ready(body: str) -> str:
    return f"IF([_Glance Ready], {body}, {dax('empty')})"


def measures() -> list[dict]:
    bar = (f"IF(\n    _eff > 0,\n    {dax('bar_up', w=width('_eff', '_scale'), effect=signed('_eff'))},\n"
           f"    {dax('bar_down', w=width('_eff', '_scale'), effect=signed('_eff'))}\n)")
    return [
        M("_Glance Budget", at_line("BUD FY", 110), "#,0",
          "Full-year budget EBITDA for the units and year in context. Used by page 03.", hidden=True),
        M("_Glance Landing", at_line("FC FY", 110), "#,0",
          "Full-year landing EBITDA for the units and year in context. Used by page 03.", hidden=True),
        M("_Glance Gap", "[_Glance Landing] - [_Glance Budget]", "#,0",
          "Landing EBITDA less budget EBITDA. Negative means short of budget.", hidden=True),
        M("_Glance Ready", "HASONEVALUE('Date'[Year]) && NOT ISBLANK([_Glance Budget])", None,
          "True when one year with a budget is selected. The page's HTML shows a short message when it is not.", hidden=True),
        M("_Glance Year Closed", "MAX('Date'[Year]) < CALCULATE(MAX('Date'[Year]), REMOVEFILTERS('Date'))", None,
          "True for a year before the latest one: every month is an actual, so the wording is in the past tense.", hidden=True),

        M("Glance Headline HTML", f"""
VAR _fc = [_Glance Landing]
VAR _gap = [_Glance Gap]
VAR _verb = IF([_Glance Year Closed], "finished at ", "is heading for ")
VAR _amount = IF(_fc < 0, "a loss of ", "") & {dollars('_fc')}
VAR _against =
    SWITCH(
        TRUE(),
        ROUND(DIVIDE(_gap, 1000), 0) = 0, "in line with budget",
        _gap < 0, {dollars('_gap')} & " short of budget",
        {dollars('_gap')} & " ahead of budget"
    )
VAR _gp = {at_line('Var BUD', 50)}
VAR _ox = -{at_line('Var BUD', 70)}
VAR _gpFirst = ABS(_gp) >= ABS(_ox)
VAR _gpName = IF(_gp < 0, "Lower gross profit", "Higher gross profit")
VAR _oxName = IF(_ox < 0, "Higher operating costs", "Lower operating costs")
VAR _gpText = {dollars('_gp')}
VAR _oxText = {dollars('_ox')}
VAR _why =
    SWITCH(
        TRUE(),
        _gp < 0 && _ox < 0 && _gpFirst,
            _gpName & " explains " & _gpText & " of the gap. " & _oxName & " explain the other " & _oxText & ".",
        _gp < 0 && _ox < 0,
            _oxName & " explain " & _oxText & " of the gap. " & _gpName & " explains the other " & _gpText & ".",
        _gp >= 0 && _ox >= 0 && _gpFirst,
            _gpName & " adds " & _gpText & ". " & _oxName & " add the other " & _oxText & ".",
        _gp >= 0 && _ox >= 0,
            _oxName & " add " & _oxText & ". " & _gpName & " adds the other " & _gpText & ".",
        _gap < 0 && _gp < 0,
            _gpName & " takes away " & _gpText & ". " & _oxName & " give back " & _oxText & ".",
        _gap < 0,
            _oxName & " take away " & _oxText & ". " & _gpName & " gives back " & _gpText & ".",
        _gp >= 0,
            _gpName & " adds " & _gpText & ". " & _oxName & " take back " & _oxText & ".",
        _oxName & " add " & _oxText & ". " & _gpName & " takes back " & _gpText & "."
    )
VAR _title = "EBITDA " & _verb & _amount & ", " & _against
RETURN
    {ready(dax('headline', title='_title', sub='_why'))}""", None,
          "Page 03's headline as HTML: where EBITDA lands, how far that is from budget, and how much of the "
          "difference is gross profit and how much is operating costs. Rewrites with the slicers."),

        M("Glance Statement HTML", f"""
{LINES}
VAR _scale = MAXX(_effects, ABS([@Eff]))
VAR _revenue = MAXX(FILTER(_effects, 'P&L Line'[PL Sort] = 10), [@Fc])
VAR _rows =
    CONCATENATEX(
        _effects,
        VAR _sort = 'P&L Line'[PL Sort]
        VAR _eff = [@Eff]
        VAR _label = SUBSTITUTE(SUBSTITUTE('P&L Line'[PL Line], UNICHAR(160), ""), "&", "and")
        VAR _name = IF(LEFT(_label, 4) = "EBIT", _label, LEFT(_label, 1) & LOWER(MID(_label, 2, 80)))
        VAR _cls = SWITCH(TRUE(), _sort = 110, "k", 'P&L Line'[Row Type] = "Subtotal", "s", 'P&L Line'[Level] = 2, "d", "x")
        VAR _bar =
{indent(bar, 3)}
        VAR _change = IF([@Bud] <> 0, {pct('DIVIDE([@Fc] - [@Bud], ABS([@Bud]))')}, "")
        VAR _margin = IF(_sort IN {{50, 110, 140, 170, 200}} && _revenue > 0, FORMAT(DIVIDE([@Fc], _revenue), "0.0%", "en-US"), "")
        RETURN
            {dax('row', cls='_cls', name='_name', budget=k('[@Bud]'), landing=k('[@Fc]'), bar='_bar', change='_change', margin='_margin')},
        "",
        'P&L Line'[PL Sort], ASC
    )
VAR _landing = IF([_Glance Year Closed], "Actual", "Landing")
RETURN
    {ready(dax('statement', landing='_landing', rows='_rows'))}""", None,
          "Page 03's statement as an HTML table: budget, landing, a bar for the effect on profit, the change and "
          "the margin for 16 P&L lines. A cost above budget and income below it both draw to the left in red."),

        M("Glance Drivers HTML", f"""
{LINES}
VAR _parts =
    ADDCOLUMNS(
        FILTER(_effects, 'P&L Line'[PL Sort] IN {{10, 40, 80, 90, 100}}),
        "@Name",
            SWITCH('P&L Line'[PL Sort], 10, "Revenue", 40, "Cost of sales", 80, "Indirect labour", 90, "Marketing", 100, "Administration")
    )
VAR _gap = [_Glance Gap]
VAR _scale = MAXX(_parts, ABS([@Eff]))
VAR _allAdverse = ISEMPTY(FILTER(_parts, ROUND(DIVIDE([@Eff], 1000), 0) > 0))
VAR _topCosts = TOPN(2, FILTER(_parts, 'P&L Line'[PL Sort] <> 10 && [@Eff] < 0), [@Eff], ASC, 'P&L Line'[PL Sort], ASC)
VAR _pair = CONCATENATEX(_topCosts, [@Name], " and ", [@Eff], ASC)
VAR _worst = MAXX(TOPN(1, _parts, [@Eff], ASC, 'P&L Line'[PL Sort], ASC), [@Name])
VAR _best = MAXX(TOPN(1, _parts, [@Eff], DESC, 'P&L Line'[PL Sort], ASC), [@Name])
VAR _title =
    SWITCH(
        TRUE(),
        _gap < 0 && _allAdverse && COUNTROWS(_topCosts) = 2 && DIVIDE(SUMX(_topCosts, [@Eff]), _gap) > 0.5,
            LEFT(_pair, 1) & LOWER(MID(_pair, 2, 80)) & " drive over half",
        _gap < 0, _worst & " is the biggest drag",
        _best & " is the biggest help"
    )
VAR _note =
    IF(
        _gap < 0 && _allAdverse,
        "The " & {dollars('_gap')} & " gap: extra cost in black, lost revenue in orange",
        "$000: extra cost black, lost revenue orange, help green"
    )
VAR _rows =
    CONCATENATEX(
        _parts,
        VAR _eff = [@Eff]
        VAR _cls = SWITCH(TRUE(), _eff > 0, "help", 'P&L Line'[PL Sort] = 10, "sales", "cost")
        RETURN
            {dax('driver', name='[@Name]', cls='_cls', w=width('_eff', '_scale'), effect=signed('_eff'))},
        "",
        ABS([@Eff]), DESC,
        'P&L Line'[PL Sort], ASC
    )
RETURN
    {ready(dax('drivers', title='_title', note='_note', rows='_rows'))}""", None,
          "Page 03's breakdown of the EBITDA gap as HTML: revenue, cost of sales, indirect labour, marketing and "
          "administration, largest first. The five add up to the gap, before rounding."),

        M("Glance Units HTML", f"""
VAR _units =
    FILTER(
        ADDCOLUMNS(VALUES('Business Unit'[Business Unit]), "@Bud", [_Glance Budget], "@Fc", [_Glance Landing]),
        NOT ISBLANK([@Bud]) || NOT ISBLANK([@Fc])
    )
VAR _effects = ADDCOLUMNS(_units, "@Eff", [@Fc] - [@Bud])
VAR _n = COUNTROWS(_effects)
VAR _miss = COUNTROWS(FILTER(_effects, [@Eff] < 0)) + 0
VAR _low = MINX(_effects, [@Eff])
VAR _high = MAXX(_effects, [@Eff])
VAR _only = MAXX(_effects, 'Business Unit'[Business Unit])
VAR _nText = {WORDS.format(n='_n')}
VAR _missText = {WORDS.format(n='_miss')}
VAR _title =
    SWITCH(
        TRUE(),
        _n = 1, _only & IF(_miss = 1, " misses budget", " meets or beats budget"),
        _miss = 0, "All " & _nText & " units meet or beat budget",
        _miss = _n, "All " & _nText & " units miss budget",
        UPPER(LEFT(_missText, 1)) & MID(_missText, 2, 20) & " of " & _nText & " units " & IF(_miss = 1, "misses budget", "miss budget")
    )
VAR _rows =
    CONCATENATEX(
        _effects,
        VAR _bud = [@Bud]
        VAR _fc = [@Fc]
        VAR _eff = [@Eff]
        VAR _share = DIVIDE(ABS(_eff), ABS(_bud))
        VAR _shareText = FORMAT(_share, "0%", "en-US")
        VAR _budText = {k('ABS(_bud)')}
        VAR _fcText = {k('ABS(_fc)')}
        VAR _say =
            SWITCH(
                TRUE(),
                _bud = 0, "No budget to compare with",
                _bud < 0 && _fc < 0 && _eff < 0, "Loss grows from " & _budText & " to " & _fcText,
                _bud < 0 && _fc < 0, "Loss narrows from " & _budText & " to " & _fcText,
                _bud < 0, "Budgeted loss of " & _budText & ", now a profit of " & _fcText,
                _fc < 0, "Budgeted " & _budText & ", now a loss of " & _fcText,
                _share < 0.01, "On budget",
                _share < 0.1, "Close to plan, " & _shareText & IF(_eff < 0, " under", " over"),
                _shareText & IF(_eff < 0, " under", " over")
                    & SWITCH(
                        TRUE(),
                        _n > 1 && _eff < 0 && _eff = _low, ", the largest miss",
                        _n > 1 && _eff > 0 && _eff = _high, ", the largest gain",
                        _eff < 0 && _share >= 0.75, ", landing at just " & _fcText,
                        ""
                    )
            )
        VAR _name = SUBSTITUTE('Business Unit'[Business Unit], "&", "&amp;")
        VAR _cls = IF(_eff < 0, "bad", "good")
        RETURN
            {dax('unit', name='_name', say='_say', cls='_cls', effect=signed('_eff'))},
        "",
        [@Eff], ASC,
        'Business Unit'[Business Unit], ASC
    )
RETURN
    {ready(dax('units', title='_title', rows='_rows'))}""", None,
          "Page 03's business units as HTML: one line of plain English and the EBITDA variance for each unit "
          "selected, furthest behind budget first."),

        M("Glance Footnote", """
VAR _y = MAX('Date'[Year])
RETURN
    IF(
        [_Glance Year Closed],
        "Actuals for all of " & _y & " are from a general ledger. The budget was generated for this demo.",
        "Actuals to October " & _y & " are from a general ledger. November and December are forecast. The budget and forecast were generated for this demo."
    ) & " Figures are rounded." """.rstrip(), None,
          "The line at the foot of page 03: which months are actuals, and that the budget and forecast are generated."),
    ]


def main() -> None:
    specs = measures()
    write_lines(DEFN / "tables" / f"{ENTITY}.tmdl", measure_table_tmdl(
        ENTITY, specs, tag, "Measures behind page 03, At a Glance. Generated by etl/glance_model.py - edit that, not this."))
    add_table_refs(DEFN / "model.tmdl", [ENTITY], after="ref table 'Account Ranking'")
    longest = max(len(s["dax"]) for s in specs)
    print(f"{ENTITY}: {len(specs)} measures, longest formula {longest:,} characters")


if __name__ == "__main__":
    main()
