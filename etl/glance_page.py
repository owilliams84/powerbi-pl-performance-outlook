"""Page 03, At a Glance - the report half. Called from build_report.py.

Page 01's figures as a story, drawn by the HTML Content Secure visual from AppSource. Page 01 stays
as it is: its matrix still sorts, exports and drills, which an HTML table cannot. Measures come from
etl/glance_model.py; the markup and the stylesheet from etl/glance_templates.py.
"""

from __future__ import annotations

from glance_templates import CSS
from milestone_pbir import (
    CARD, MUTED, RULE, Fields, categorical_filter, colour, dropdown, dynamic_text, in_filter, lit,
    masthead, no_chrome, obj, page, visual,
)

PAGE_NAME = "pgAtAGlance"
# HTML Content Secure (HTML Content (lite) before version 2.0). Certified, free, from AppSource.
HTML_VISUAL = "htmlContent443BE3AD55E043BF878BED274D3A6865"
F = Fields("Glance Metrics")
# One line, and no single quotes: the setting is stored as a quoted literal in visual.json.
CSS_LITERAL = " ".join(CSS.split("\n"))
assert "'" not in CSS_LITERAL


def html(name, x, y, w, h, z, measure: str, alt: str, card: bool = True) -> dict:
    chrome = no_chrome()
    if card:
        chrome["background"] = obj(show=lit(True), color=colour(CARD), transparency=lit(0.0))
        chrome["border"] = obj(show=lit(True), color=colour(RULE), radius=lit(4))
    chrome["general"] = obj(altText=lit(alt))
    return visual(
        name, HTML_VISUAL, x, y, w, h, z,
        query={"queryState": {"content": {"projections": [F.m(measure)]}}},
        objects={
            "stylesheet": obj(stylesheet=lit(CSS_LITERAL)),
            "contentFormatting": obj(userSelect=lit(True), noDataMessage=lit("No figures for this selection.")),
            # Without this the visual treats the report as one made in version 1.6 and applies the
            # old version's default styles.
            "compatibility": obj(legacyRendering=lit(False)),
        },
        container=chrome)


def slicer(name, x, w, z, table, col, header) -> dict:
    node = dropdown(name, x, 66, w, 80, z, table, col, header)
    node["visual"]["visualContainerObjects"]["border"] = obj(show=lit(True), color=colour(RULE), radius=lit(4))
    return node


def build() -> tuple[dict, list[dict]]:
    # The masthead without its title: the headline measure is the page's title.
    v = [n for n in masthead("Glance", "", "03 / AT A GLANCE") if n["name"] != "vTitleGlance"]

    year = slicer("vYearGlance", 882, 150, 200, "Date", "Year", "FISCAL YEAR")
    o = year["visual"]["objects"]
    o["general"] = obj(orientation=lit(0), filter={"filter": in_filter("d", "Date", "Year", [2020])})
    o["selection"] = obj(strictSingleSelect=lit(True))
    year["filterConfig"] = {"filters": [categorical_filter("fYearGlance", "Date", "Year", [2019, 2020])]}

    v += [
        html("vHeadGlance", 24, 70, 846, 76, 100, "Glance Headline HTML",
             "Headline: where full-year EBITDA lands against budget, and why", card=False),
        year,
        slicer("vRegionGlance", 1042, 170, 210, "Business Unit", "Region", "REGION"),
        slicer("vUnitGlance", 1222, 194, 220, "Business Unit", "Business Unit", "BUSINESS UNIT"),
        html("vStatementGlance", 24, 160, 916, 690, 300, "Glance Statement HTML",
             "P&L statement: budget, landing and the effect of each line on profit"),
        html("vDriversGlance", 956, 160, 460, 288, 310, "Glance Drivers HTML",
             "What makes up the difference between budget and landing EBITDA"),
        html("vUnitsGlance", 956, 464, 460, 386, 320, "Glance Units HTML",
             "EBITDA against budget for each business unit"),
        dynamic_text("vFootGlance", 18, 856, 1398, 28, 400, F.expr("Glance Footnote"), size=9.0, color=MUTED),
    ]
    return page(PAGE_NAME, "At a Glance"), v
