"""
Generate the PBIR report definition for 'PL Performance and Outlook'.

Written as a generator rather than by hand so the 20-odd visual JSON files stay consistent -
one place to change a colour, a font size or the grid, and every visual follows.

Run:  python etl/build_report.py
Then: powerbi-report-author validate "PL Performance and Outlook.Report"
"""

import json
import os
import shutil
import time
from pathlib import Path

import glance_page
import milestone_dictionary
import milestone_pbir as mp
import plan_page
import report_help as rh
from dictionary_config import DICTIONARY

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPORT = os.path.join(ROOT, "PL Performance and Outlook.Report")
DEFN = os.path.join(REPORT, "definition")

SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
V_VISUAL = f"{SCHEMA}/visualContainer/2.5.0/schema.json"
V_PAGE = f"{SCHEMA}/page/2.0.0/schema.json"
V_REPORT = f"{SCHEMA}/report/3.3.0/schema.json"
V_PAGES = f"{SCHEMA}/pagesMetadata/1.0.0/schema.json"
V_VERSION = f"{SCHEMA}/versionMetadata/1.0.0/schema.json"

THEME_FILE = "MilestoneTheme.json"
MARK_FILE = "MilestoneMark.svg"
# KPI strip icons, drawn by etl/build_icons.py: registered name -> file in etl/assets.
KPI_ICONS = {
    "KpiRevenue.svg": "kpi-revenue.svg",
    "KpiEbitda.svg": "kpi-ebitda.svg",
    "KpiMargin.svg": "kpi-margin.svg",
    "KpiBudget.svg": "kpi-budget.svg",
    "KpiNetIncome.svg": "kpi-net-income.svg",
}

# ---------------------------------------------------------------- palette
# milestonebi.com's own tokens, so this reads as the same studio's work as the other three
# reports: black for text and the brand band, orange for the accent, and the site's
# greys for everything that should recede.
PAPER = "#F5F5F7"      # page ground
SURFACE = "#FFFFFF"    # visual backgrounds
RULE = "#E5E5EA"       # hairlines and borders
INK = "#000000"        # headline text, and the brand band
BODY = "#3A3A3C"       # body text
MUTED = "#636366"      # secondary text, axis labels
INK_FILL = "#000000"       # the main fill
ACCENT = "#FF6A00"       # the accent, on both grounds
ACTUAL = "#000000"     # actual series
BUDGET = "#C7C7CC"     # budget series - deliberately recessive
FORECAST = "#FF6A00"   # forecast series
WORDMARK = "#999AA1"   # the "BI" in the wordmark; the logo's dot is the only gold left
GOOD = "#1E7A4C"
BAD = "#B3261E"

CANVAS_W, CANVAS_H = 1440, 900

# ---------------------------------------------------------------- expression helpers


def lit(value):
    return {"expr": {"Literal": {"Value": value}}}


def num(value):
    return lit(f"{value}D")


def integer(value):
    return lit(f"{value}L")


def boolean(value):
    return lit("true" if value else "false")


def text(value):
    return lit(f"'{value}'")


def fill(hex_colour):
    return {"solid": {"color": {"expr": {"Literal": {"Value": f"'{hex_colour}'"}}}}}


def fill_from_measure(entity, prop):
    """Field-driven colour: a measure returning a hex string drives the colour slot."""
    return {"solid": {"color": {"expr": {"Measure": {
        "Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}}}}


def obj(**properties):
    return [{"properties": properties}]


def measure_field(entity, prop, display=None):
    p = {
        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }
    if display:
        p["displayName"] = display
    return p


def column_field(entity, prop, display=None, active=False):
    p = {
        "field": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }
    if display:
        p["displayName"] = display
    if active:
        p["active"] = True
    return p


def sort_by_column(entity, prop, direction="Ascending"):
    return {"sort": [{"field": {"Column": {
        "Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "direction": direction}], "isDefaultSort": True}


def sort_by_measure(entity, prop, direction="Descending"):
    return {"sort": [{"field": {"Measure": {
        "Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "direction": direction}], "isDefaultSort": True}


# ---------------------------------------------------------------- shared chrome

def container(title=None, background=True):
    """Standard card chrome. padding is always declared - omitting it collapses the
    theme's padding cascade to zero and the contents sit flush against the border."""
    vco = {
        "padding": obj(top=num(8), bottom=num(8), left=num(10), right=num(10)),
        "dropShadow": obj(show=boolean(False)),
    }
    if background:
        vco["background"] = obj(show=boolean(True), color=fill(SURFACE), transparency=num(0))
        vco["border"] = obj(show=boolean(True), color=fill(RULE), radius=integer(4))
    if title:
        vco["title"] = obj(
            show=boolean(True), text=text(title), fontSize=num(10.5), bold=boolean(True),
            fontColor=fill(INK), heading=text("Heading3"))
    else:
        vco["title"] = obj(show=boolean(False))
    return vco


def visual(name, x, y, w, h, z, body):
    return {
        "$schema": V_VISUAL,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z},
        "visual": body,
    }


# ---------------------------------------------------------------- visuals

def textbox(name, x, y, w, h, z, runs, align="left", background=None):
    # background and border are declared explicitly in both branches: the theme applies a white
    # card and a hairline to every visual, textboxes included, so leaving them out puts a white
    # box behind the title - and white text on the brand band disappears into it.
    vco = {
        "padding": obj(top=num(0), bottom=num(0), left=num(0), right=num(0)),
        "title": obj(show=boolean(False)),
        "border": obj(show=boolean(False)),
        "dropShadow": obj(show=boolean(False)),
        "background": obj(show=boolean(False)),
    }
    if background:
        vco["background"] = obj(show=boolean(True), color=fill(background), transparency=num(0))
    return visual(name, x, y, w, h, z, {
        "visualType": "textbox",
        "objects": {"general": obj(paragraphs=[{"textRuns": runs, "horizontalTextAlignment": align}])},
        "visualContainerObjects": vco,
    })


def image(name, x, y, w, h, z, resource):
    """A registered image. The file has to be listed in report.json's resourcePackages with
    type Image, and the binding is a ResourcePackageItem expression, not a literal path."""
    return visual(name, x, y, w, h, z, {
        "visualType": "image",
        "objects": {
            "general": obj(imageUrl={"expr": {"ResourcePackageItem": {
                "PackageName": "RegisteredResources", "PackageType": 1, "ItemName": resource}}}),
            "imageScaling": obj(imageScalingType=text("Fit")),
        },
        "visualContainerObjects": {
            "padding": obj(top=num(0), bottom=num(0), left=num(0), right=num(0)),
            "background": obj(show=boolean(False)),
            "border": obj(show=boolean(False)),
            "dropShadow": obj(show=boolean(False)),
            "title": obj(show=boolean(False)),
        },
    })


def slicer(name, x, y, w, h, z, entity, prop, header, mode="Dropdown",
           orientation=0, preselect=None, alias="s", numeric=False):
    general = {"orientation": integer(orientation)}
    if preselect:
        general["filter"] = {"filter": {
            "Version": 2,
            "From": [{"Name": alias, "Entity": entity, "Type": 0}],
            "Where": [{"Condition": {"In": {
                # Inside a Where condition the reference must be the From alias (Source),
                # not the Entity - using Entity here makes the filter silently do nothing.
                "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": alias}},
                                            "Property": prop}}],
                # int64 columns need a type-suffixed literal; strings need single quotes
                "Values": [[{"Literal": {"Value": (f"{v}L" if numeric else f"'{v}'")}}]
                           for v in preselect],
            }}}],
        }}

    vco = container()
    vco["title"] = obj(show=boolean(False))
    return visual(name, x, y, w, h, z, {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [column_field(entity, prop, active=True)]}}},
        "objects": {
            "general": obj(**general),
            "data": obj(mode=text(mode)),
            "header": obj(show=boolean(True), text=text(header), textSize=num(8.5),
                          fontColor=fill(MUTED), bold=boolean(True)),
            "items": obj(fontColor=fill(BODY), textSize=num(9.5), background=fill(SURFACE)),
        },
        "visualContainerObjects": vco,
    })


def kpi_card(name, x, y, w, h, z, entries):
    """One multi-value card rather than a row of single-value cards - cardVisual takes
    several projections natively and keeps the tiles aligned to one grid."""
    return visual(name, x, y, w, h, z, {
        "visualType": "cardVisual",
        "query": {"queryState": {"Data": {"projections": [
            measure_field("Metrics", prop, display) for prop, display, _ in entries]}}},
        # value/label/accentBar all carry a _selectorHint of "default": without the id
        # selector these validate cleanly and then render unchanged.
        "objects": {
            "general": obj(),
            "value": [{"properties": {
                "fontSize": num(17), "bold": boolean(True), "fontColor": fill(INK),
                "fontFamily": text("Segoe UI"), "horizontalAlignment": text("Left"),
                "labelDisplayUnits": text("1")},
                "selector": {"id": "default"}}],
            "label": [{"properties": {
                "show": boolean(True), "fontSize": num(8.5), "fontColor": fill(MUTED),
                "bold": boolean(False), "position": text("belowValue"),
                "horizontalAlignment": text("Left")},
                "selector": {"id": "default"}}],
            "accentBar": [{"properties": {
                "show": boolean(True), "color": fill(ACTUAL), "width": integer(3)},
                "selector": {"id": "default"}}],
            # One icon per tile, to the left of its value. The shared settings sit on the
            # default selector; each tile's picture is set against its own measure.
            "image": [{"properties": {
                "show": boolean(True), "position": text("Left"), "fit": text("Fit"),
                "fixedSize": boolean(True), "size": integer(30), "imageAreaSize": integer(34),
                "padding": integer(6)},
                "selector": {"id": "default"}}] + [
                {"properties": {
                    "imageType": text("image"),
                    "image": {"image": {
                        "name": lit(f"'{icon}'"),
                        "url": {"expr": {"ResourcePackageItem": {
                            "PackageName": "RegisteredResources", "PackageType": 1,
                            "ItemName": icon}}},
                        "scaling": lit("'Fit'")}}},
                 "selector": {"metadata": f"Metrics.{prop}"}}
                for prop, _, icon in entries],
        },
        "visualContainerObjects": container(),
    })


def statement_matrix(name, x, y, w, h, z):
    """The statement itself.

    Rows come from the disconnected P&L Line table and the column headings from the
    disconnected Report View table, with a single measure resolving each cell. One matrix
    answers three different questions, and the headings change with the question.
    """
    return visual(name, x, y, w, h, z, {
        "visualType": "pivotTable",
        "query": {
            "queryState": {
                "Rows": {"projections": [
                    column_field("P&L Line", "PL Line", display="Statement", active=True)]},
                "Columns": {"projections": [column_field("Report View", "Column", active=True)]},
                "Values": {"projections": [measure_field("Metrics", "Cell")]},
            },
            # PL Line is sorted by PL Sort in the model, so an ascending sort on the label
            # lands the statement in statement order rather than alphabetical order.
            "sortDefinition": sort_by_column("P&L Line", "PL Line"),
        },
        "objects": {
            "columnHeaders": obj(
                fontSize=num(9), bold=boolean(True), fontColor=fill(MUTED),
                backColor=fill(SURFACE), alignment=text("Right"),
                autoSizeColumnWidth=boolean(True), columnAdjustment=text("growToFit")),
            "rowHeaders": obj(
                fontSize=num(9.5), fontColor=fill(INK),
                backColor=fill(SURFACE), showExpandCollapseButtons=boolean(False),
                stepped=boolean(False), alignment=text("Left"), wordWrap=boolean(False)),
            "values": [
                {"properties": {
                    "fontSize": num(9.5),
                    "fontColor": fill(BODY),
                    "backColorPrimary": fill(SURFACE),
                    "backColorSecondary": fill(SURFACE),
                }},
                # Favourability colouring. The wildcard selector targets every value column,
                # which is what a field-parameter column set needs - the columns are not
                # known statically, so no single metadata queryRef could name them.
                {"properties": {"fontColor": fill_from_measure("Metrics", "_Cell Colour")},
                 "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}],
                              "metadata": "Metrics.Cell"}},
            ],
            "grid": obj(
                gridVertical=boolean(False), gridHorizontal=boolean(True),
                gridHorizontalColor=fill(RULE), rowPadding=integer(3),
                outlineColor=fill(RULE), outlineWeight=integer(1)),
            "subTotals": obj(rowSubtotals=boolean(False), columnSubtotals=boolean(False)),
        },
        # stylePreset is a container object. Left on the default preset it would repaint the
        # rows and quietly override every colour set above.
        "visualContainerObjects": dict(container(), stylePreset=obj(name=text("None"))),
    })


def monthly_chart(name, x, y, w, h, z):
    """Revenue by month, actual against budget, with the forecast carrying the open months."""
    v = visual(name, x, y, w, h, z, {
        "visualType": "lineChart",
        "query": {
            "queryState": {
                "Category": {"projections": [column_field("Date", "Month", active=True)]},
                "Y": {"projections": [
                    measure_field("Metrics", "Budget (month)", "Budget"),
                    measure_field("Metrics", "Forecast (month)", "Forecast"),
                    measure_field("Metrics", "Actual (month)", "Actual"),
                ]},
            },
            "sortDefinition": sort_by_column("Date", "Month"),
        },
        "objects": {
            "categoryAxis": obj(show=boolean(True), showAxisTitle=boolean(False), fontSize=num(8.5),
                                labelColor=fill(MUTED), gridlineShow=boolean(False)),
            "valueAxis": obj(show=boolean(True), showAxisTitle=boolean(False), fontSize=num(8.5),
                             labelColor=fill(MUTED), gridlineShow=boolean(True),
                             gridlineColor=fill(RULE)),
            "legend": obj(show=boolean(True), position=text("Top"), showTitle=boolean(False),
                          fontSize=num(8.5), labelColor=fill(MUTED)),
            "labels": obj(show=boolean(False)),
            "lineStyles": [
                {"properties": {"strokeWidth": integer(2), "lineStyle": text("solid"),
                                "showMarker": boolean(False)}},
                {"properties": {"lineStyle": text("dashed"), "strokeWidth": integer(2)},
                 "selector": {"metadata": "Metrics.Forecast (month)"}},
                {"properties": {"strokeWidth": integer(3)},
                 "selector": {"metadata": "Metrics.Actual (month)"}},
            ],
            "dataPoint": [
                {"properties": {"fill": fill(ACTUAL)},
                 "selector": {"metadata": "Metrics.Actual (month)"}},
                {"properties": {"fill": fill(BUDGET)},
                 "selector": {"metadata": "Metrics.Budget (month)"}},
                {"properties": {"fill": fill(FORECAST)},
                 "selector": {"metadata": "Metrics.Forecast (month)"}},
            ],
        },
        "visualContainerObjects": container("Revenue by month: actual vs budget vs forecast"),
    })
    # filterConfig is a sibling of "visual" at the root of visual.json, not a property inside
    # it. Pins the chart to the Revenue line so it does not follow the matrix row selection.
    v["filterConfig"] = {"filters": [{
        "name": "fRevenueLine",
        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "P&L Line"}},
                             "Property": "PL Line"}},
        "type": "Categorical",
        "filter": {
            "Version": 2,
            "From": [{"Name": "p", "Entity": "P&L Line", "Type": 0}],
            "Where": [{"Condition": {"In": {
                "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "p"}},
                                            "Property": "PL Line"}}],
                "Values": [[{"Literal": {"Value": "'Revenue'"}}]],
            }}}],
        },
    }]}
    return v


def variance_chart(name, x, y, w, h, z):
    """Where the EBITDA miss actually sits, by business unit."""
    return visual(name, x, y, w, h, z, {
        "visualType": "barChart",
        "query": {
            "queryState": {
                "Category": {"projections": [column_field("Business Unit", "Business Unit", active=True)]},
                "Y": {"projections": [measure_field("Metrics", "KPI EBITDA Var BUD", "EBITDA vs budget")]},
                "Tooltips": {"projections": [
                    measure_field("Metrics", "KPI EBITDA FC", "EBITDA forecast"),
                ]},
            },
            "sortDefinition": sort_by_measure("Metrics", "KPI EBITDA Var BUD", "Ascending"),
        },
        "objects": {
            "categoryAxis": obj(show=boolean(True), showAxisTitle=boolean(False), fontSize=num(8.5),
                                labelColor=fill(BODY), gridlineShow=boolean(False)),
            "valueAxis": obj(show=boolean(True), showAxisTitle=boolean(False), fontSize=num(8.5),
                             labelColor=fill(MUTED), gridlineShow=boolean(True),
                             gridlineColor=fill(RULE)),
            "legend": obj(show=boolean(False)),
            "labels": obj(show=boolean(True), fontSize=num(8.5), color=fill(BODY),
                          labelPosition=text("OutsideEnd")),
            "dataPoint": obj(defaultColor=fill(FORECAST)),
        },
        "visualContainerObjects": container("EBITDA variance to budget by business unit ($000)"),
    })


# ---------------------------------------------------------------- page assembly

def brand_header(names, zs, title, ref):
    """Band, mark, wordmark, page ref and title: page 01's header, shared with About and
    How to use. names and zs are (band, mark, wordmark, ref, title)."""
    band, mark, wordmark, ref_name, title_name = names
    # Brand band. A textbox with a black background rather than a shape - one fewer visual type
    # to get right - with the registered mark and the wordmark sitting on top of it.
    return [
        textbox(band, 0, 0, CANVAS_W, 60, zs[0], [{
            "value": " ", "textStyle": {"fontSize": "6px", "color": INK},
        }], background=INK),
        image(mark, 24, 15, 60, 30, zs[1], MARK_FILE),
        textbox(wordmark, 84, 15, 260, 32, zs[2], [
            {"value": "Milestone ", "textStyle": {"fontFamily": "Segoe UI", "fontSize": "15px",
                                                  "fontWeight": "bold", "color": SURFACE}},
            {"value": "BI", "textStyle": {"fontFamily": "Segoe UI", "fontSize": "15px",
                                          "fontWeight": "bold", "color": WORDMARK}},
        ]),
        textbox(ref_name, 1016, 22, 400, 22, zs[3], [{
            "value": ref,
            "textStyle": {"fontFamily": "Consolas", "fontSize": "8px", "fontWeight": "bold",
                          "color": ACCENT, "letterSpacing": "2px"},
        }], align="right"),
        textbox(title_name, 24, 68, 700, 36, zs[4], [{
            "value": title,
            "textStyle": {"fontFamily": "Segoe UI", "fontSize": "22px", "fontWeight": "600",
                          "color": INK},
        }]),
    ]


def build_page():
    visuals = []
    z = 1000

    def nxt():
        nonlocal z
        z += 1000
        return z

    visuals += brand_header(("vBand0000000001", "vMark0000000001", "vWordmark000001",
                             "vRef0000000001", "vTitle0000000001"),
                            [nxt() for _ in range(5)],
                            "Profit & Loss: Performance & Outlook", "01 / P&L STATEMENT")

    visuals.append(textbox("vBasis00000000001", 24, 104, 760, 24, nxt(), [{
        "value": "FY2020  |  actuals through October + forecast  |  all business units  |  $000",
        "textStyle": {"fontFamily": "Segoe UI", "fontSize": "10px", "color": MUTED},
    }]))

    # Dropdown slicers need at least 76px or the validator errors: header 28 + selector 32 +
    # padding.
    visuals.append(slicer("vYear000000000001", 786, 66, 200, 80, nxt(),
                          "Date", "Year", "FISCAL YEAR", mode="Dropdown",
                          preselect=[2020], alias="d", numeric=True))
    visuals.append(slicer("vRegion0000000001", 996, 66, 200, 80, nxt(),
                          "Business Unit", "Region", "REGION", mode="Dropdown", alias="r"))
    visuals.append(slicer("vBusUnit000000001", 1206, 66, 210, 80, nxt(),
                          "Business Unit", "Business Unit", "BUSINESS UNIT",
                          mode="Dropdown", alias="b"))

    # The three-view switcher. Tiles rather than a dropdown, so all three questions are
    # visible at once and switching between them is a single click.
    visuals.append(slicer("vView000000000001", 24, 152, 560, 96, nxt(),
                          "Report View", "View", "VIEW", mode="Basic", orientation=1,
                          preselect=["Full-Year Landing"], alias="v"))

    # 96px, not less: the card puts its label below the value, and at 84 the labels clip.
    visuals.append(kpi_card("vKpiStrip00000001", 596, 152, 820, 96, nxt(), [
        ("KPI Revenue FC", "Revenue", "KpiRevenue.svg"),
        ("KPI EBITDA FC", "EBITDA", "KpiEbitda.svg"),
        ("KPI EBITDA Margin FC", "EBITDA %", "KpiMargin.svg"),
        ("KPI EBITDA Var BUD", "vs budget", "KpiBudget.svg"),
        ("KPI Net Income FC", "Net income", "KpiNetIncome.svg"),
    ]))

    visuals.append(statement_matrix("vStatement0000001", 24, 260, 884, 624, nxt()))
    visuals.append(monthly_chart("vMonthly000000001", 924, 260, 492, 300, nxt()))
    visuals.append(variance_chart("vVariance00000001", 924, 572, 492, 312, nxt()))

    page = {
        "$schema": V_PAGE,
        "name": "pgPLStatement",
        "displayName": "P&L Statement",
        "displayOption": "FitToPage",
        "height": CANVAS_H,
        "width": CANVAS_W,
        "objects": {
            "background": obj(color=fill(PAPER), transparency=num(0)),
            "displayArea": obj(verticalAlignment=text("Top")),
        },
    }
    return page, visuals


# ---------------------------------------------------------------- theme

def build_theme():
    return {
        "name": THEME_FILE,          # must match the file name exactly, extension included
        "dataColors": [ACTUAL, BUDGET, FORECAST, GOOD, BAD, "#8E8E93", "#C2410C", MUTED],
        "background": PAPER,
        "foreground": BODY,
        "tableAccent": ACTUAL,
        "good": GOOD,
        "neutral": MUTED,
        "bad": BAD,
        "textClasses": {
            "title": {"fontFace": "Segoe UI Semibold", "fontSize": 14, "color": INK},
            "header": {"fontFace": "Segoe UI Semibold", "fontSize": 11, "color": INK},
            "label": {"fontFace": "Segoe UI", "fontSize": 9, "color": BODY},
            "callout": {"fontFace": "Segoe UI", "fontSize": 20, "color": INK},
        },
        "visualStyles": {
            "*": {
                "*": {
                    "background": [{"show": True, "color": {"solid": {"color": SURFACE}}}],
                    "border": [{"show": True, "color": {"solid": {"color": RULE}}, "radius": 4}],
                    "padding": [{"top": 8, "bottom": 8, "left": 10, "right": 10}],
                    "dropShadow": [{"show": False}],
                }
            }
        },
    }


# ---------------------------------------------------------------- About and How to use
# etl/report_help.py builds both pages; everything said about this report is here. The
# interaction notes describe what build_page() and plan_page.py create: when an interaction
# changes, change its line in the same edit.

def help_masthead(slug, title, ref, period_measure=None, period_width=420):
    """report_help's masthead hook: page 01's header, with the coverage line where page 01
    puts its basis line."""
    v = brand_header(tuple(f"v{k}{slug}" for k in ("Band", "Mark", "Wordmark", "Ref", "Title")),
                     [50, 60, 70, 80, 90], title, ref)
    if period_measure:
        # 7.5pt is page 01's 10px basis line
        v.append(mp.dynamic_text(f"vPeriod{slug}", 18, 104, period_width, 24, 92,
                                 mp.Fields("Metrics").expr(period_measure), size=7.5, color=MUTED))
    return v


THEME = rh.Theme(text=INK, muted=MUTED, rule=RULE, card=SURFACE, primary=INK, on_primary=SURFACE,
                 soft=PAPER, good=GOOD, neutral=MUTED, bad=BAD)

HOW_TO = {
    "statement": [
        "Pick a view (YTD Performance, Full-Year Landing or Forecast Revision) to change the "
        "statement's columns and their headings.",
        "The KPI strip is the full-year forecast: revenue, EBITDA, EBITDA margin, EBITDA against "
        "budget and net income.",
        "Hover a business unit's bar for its EBITDA forecast.",
        "Click a business unit's bar to filter the statement, the KPI strip and the monthly chart to it.",
    ],
    "plan": [
        "Fiscal year picks 2019 or 2020; Compare with picks the budget or the prior year. One "
        "button in each is always selected.",
        "Filters opens a panel with Region and Business unit. Done, or a click outside it, closes "
        "it. The line under the button lists what is applied.",
        "Revenue and EBITDA on the line chart switch both monthly charts.",
        "Top and Bottom on the account table show the 8 accounts that helped or cost profit most.",
        "Hover a variance column for the actual and the comparison.",
        "The titles and the summary line rewrite with each choice.",
    ],
    "glance": [
        "Pick a year, a region or a business unit and every sentence, bar and heading rewrites.",
        "Bars to the left cost profit and bars to the right help it, on every line.",
        "The panels do not filter each other when clicked; use the slicers.",
    ],
}

REPORT_INFO = rh.ReportInfo(
    purpose="A P&L statement from a real general ledger: where 2020 stands at the October close, "
            "where it will land, and why it is behind plan.",
    audience="Finance and FP&A teams.",
    data_notes=[
        "Source: the General Ledger (Financial data set) on Kaggle, a real double-entry ledger of "
        "27,909 lines. It is not in the repository.",
        "Actuals are the ledger untouched, Jan 2018 to Dec 2020: 26 P&L accounts across 7 "
        "business units (territories) in 3 regions.",
        "Budget and forecast are generated from the actuals by stated, repeatable rules. There is "
        "no budget or forecast for 2018.",
        "The report is written as at the October close: year to date is Jan to Oct, and the "
        "forecast covers Nov and Dec.",
        "Figures are in $000. Costs print positive on the statement; a margin row's variance is in "
        "percentage points.",
        "Favourable means more income or less cost than the comparison, on every page.",
    ],
    built_from="Generated from Python in etl/: the star schema, the report pages, the theme and the "
               "measure tables for pages 02 and 03. Both were mocked up in HTML first. Page 03 is drawn "
               "by HTML Content Secure, a certified AppSource visual.",
    links=[("Read the case study", "https://www.milestonebi.com/pl-performance-outlook/"),
           ("Read the source", "https://github.com/owilliams84/powerbi-pl-performance-outlook")],
    coverage_measure="About Data Coverage",
    getting_around=[
        "Use the page tabs, or the Open page buttons on About.",
        "Definitions lists every measure with its description, its formula and what it is built "
        "from.",
        "In Power BI Desktop, Ctrl+click a button; in the Service, a plain click.",
        "Hover a bar, point or cell for its details.",
    ],
    filtering=[
        "P&L Statement: Fiscal year, Region and Business unit at the top. The year starts on 2020.",
        "Against Plan: Fiscal year and Compare with at the top; Region and Business unit are in "
        "the Filters panel.",
        "Each page keeps its own choices: a year picked on one page does not carry to the other.",
        "2018 has actuals only, so on the statement its budget, forecast and variance columns are "
        "blank.",
        "The monthly revenue chart on page 01 always shows the Revenue line.",
        "Click a bar, row or month to filter the rest of the page; click it again to clear.",
    ],
    colour_notes=[
        "Statement variances: green is favourable, red adverse, grey nil.",
        "Statement rows: subtotals in black, margin rows in grey.",
        "Monthly chart: actual is the solid black line, budget light grey, forecast dashed orange.",
        "Against Plan: green is ahead of the comparison and red behind; the comparison is the "
        "dashed grey line.",
        "Every variance also carries its sign, so colour is never the only cue.",
    ],
)


def help_pages(statement_visuals, definitions_name):
    """About and How to use, for pages 01 to 03. Definitions is the glossary, so it gets a
    button rather than a card. The visual lists are written here: page 01's matrix, KPI strip
    and slicers have no title, and every title on page 02 is a measure, so chart_titles finds
    only page 01's two chart titles."""
    pages = [
        rh.PageInfo(
            name="pgPLStatement", title="P&L Statement", ref="01",
            question="Where does the year stand, and where will it land?",
            audience="Finance and FP&A teams reviewing the year against budget.",
            visuals=["View switcher: YTD Performance, Full-Year Landing, Forecast Revision",
                     "KPI strip: the full-year forecast and EBITDA against budget",
                     "The statement: 21 P&L lines, Revenue to Net Income"]
                    + rh.chart_titles(statement_visuals)
                    + ["Fiscal year, Region and Business unit slicers"],
            how_to=HOW_TO["statement"]),
        rh.PageInfo(
            name=plan_page.PAGE_NAME, title="Against Plan", ref="02",
            question="Why is the year behind plan, and where is the miss?",
            audience="FP&A and the owners of each business unit's budget.",
            visuals=["A summary line that rewrites with each choice",
                     "Cards: revenue, EBITDA, business units ahead, accounts",
                     "Revenue or EBITDA by month, actual against the comparison",
                     "The monthly variance, actual less comparison",
                     "EBITDA by business unit, sorted by variance",
                     "The 8 accounts that helped or cost profit most",
                     "Fiscal year and Compare with buttons, and a Filters panel"],
            how_to=HOW_TO["plan"]),
        rh.PageInfo(
            name=glance_page.PAGE_NAME, title="At a Glance", ref="03",
            question="What is the short version, in plain English?",
            audience="Anyone who needs the answer without the detail.",
            visuals=["A headline with the EBITDA landing and the gap to budget",
                     "The statement, with a bar for each line's effect on profit",
                     "What makes up the gap, largest first",
                     "One line of plain English for each business unit",
                     "Fiscal year, Region and Business unit slicers"],
            how_to=HOW_TO["glance"]),
    ]
    tables = os.path.join(ROOT, "PL Performance and Outlook.SemanticModel", "definition", "tables")
    measures = rh.measure_docs([Path(tables, "Metrics.tmdl"), Path(tables, "Plan Metrics.tmdl"),
                                Path(tables, "Glance Metrics.tmdl")])
    about = rh.about_page(mp, THEME, help_masthead, "pgAbout", "pgGuide", REPORT_INFO, pages,
                          width=CANVAS_W, definitions_page=definitions_name)
    guide = rh.guide_page(mp, THEME, help_masthead, "pgGuide", REPORT_INFO, pages, measures,
                          width=CANVAS_W, definitions_page=definitions_name)
    return [about, guide]


# ---------------------------------------------------------------- write

def write_json(path, payload):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write("\n")


def main():
    # Wipe the pages tree first. Renamed visuals otherwise linger as stale empty boxes.
    # OneDrive intermittently holds a handle on the folders, so retry, then fall back to
    # clearing the files and leaving the empty directories behind - which is harmless.
    pages_dir = os.path.join(DEFN, "pages")
    for attempt in range(3):
        if not os.path.isdir(pages_dir):
            break
        try:
            shutil.rmtree(pages_dir)
        except PermissionError:
            if attempt == 2:
                shutil.rmtree(pages_dir, ignore_errors=True)
            else:
                time.sleep(0.6)

    write_json(os.path.join(REPORT, ".platform"), {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/"
                   "platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": "PL Performance and Outlook"},
        "config": {"version": "2.0", "logicalId": "c48d1f07-9b25-4e6a-8d13-5f2a70c9e4b6"},
    })

    write_json(os.path.join(REPORT, "definition.pbir"), {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/"
                   "definitionProperties/2.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": "../PL Performance and Outlook.SemanticModel"}},
    })

    write_json(os.path.join(DEFN, "version.json"), {"$schema": V_VERSION, "version": "2.0.0"})

    # The versions Desktop itself writes back on save. Leaving the older set here meant every
    # save produced a diff against the generator, and the generator then undid it on the next run.
    versions = {"visual": "2.12.0", "report": "3.4.0", "page": "2.3.1"}
    write_json(os.path.join(DEFN, "report.json"), {
        "$schema": V_REPORT,
        "themeCollection": {
            "baseTheme": {"name": "CY25SU12", "reportVersionAtImport": versions,
                          "type": "SharedResources"},
            "customTheme": {"name": THEME_FILE, "reportVersionAtImport": versions,
                            "type": "RegisteredResources"},
        },
        "objects": {
            "section": obj(verticalAlignment=text("Top")),
            "outspacePane": obj(expanded=boolean(False)),
        },
        # AppSource visuals the report uses. Desktop and the Service download them when it opens.
        "publicCustomVisuals": [glance_page.HTML_VISUAL],
        # Two packages, not one. The SharedResources entry naming the base theme was missing,
        # and Desktop silently added it back on the first save - so the generated report.json and
        # the saved one disagreed until this matched.
        "resourcePackages": [
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": MARK_FILE, "path": MARK_FILE, "type": "Image"}]
                      + [{"name": n, "path": n, "type": "Image"} for n in KPI_ICONS]
                      + [{"name": THEME_FILE, "path": THEME_FILE, "type": "CustomTheme"}]},
            {"name": "SharedResources", "type": "SharedResources",
             "items": [{"name": "CY25SU12", "path": "BaseThemes/CY25SU12.json",
                        "type": "BaseTheme"}]},
        ],
        "settings": {"useStylableVisualContainerHeader": True},
    })

    resources = os.path.join(REPORT, "StaticResources", "RegisteredResources")
    write_json(os.path.join(resources, THEME_FILE), build_theme())
    shutil.copyfile(os.path.join(HERE, "assets", "milestone-mark.svg"),
                    os.path.join(resources, MARK_FILE))
    for registered, source in KPI_ICONS.items():
        shutil.copyfile(os.path.join(HERE, "assets", source), os.path.join(resources, registered))
    # The report used to ship a theme under its own name; Desktop caches themes by file name, so
    # the old one is removed rather than left to shadow the new palette.
    stale = os.path.join(resources, "PLPerformanceTheme.json")
    if os.path.exists(stale):
        os.remove(stale)

    page, visuals = build_page()
    # Page 02 lives in its own module: it is built from design/plan-mockup.html with the
    # milestone-report-design helpers, and its measures come from etl/plan_model.py.
    plan, plan_visuals, plan_bookmarks = plan_page.build()
    # Page 03 is page 01's story in plain English, drawn by an AppSource visual that renders HTML.
    glance, glance_visuals = glance_page.build()
    # Page 04 is the model's own data dictionary, from etl/milestone_dictionary.py.
    definitions, definitions_visuals = milestone_dictionary.build_page(DICTIONARY)
    # About and How to use come first, and the report opens on About.
    builds = help_pages(visuals, definitions["name"]) + [
        (page, visuals), (plan, plan_visuals), (glance, glance_visuals),
        (definitions, definitions_visuals)]
    write_json(os.path.join(DEFN, "pages", "pages.json"), {
        "$schema": V_PAGES,
        "pageOrder": [pg["name"] for pg, _ in builds],
        "activePageName": builds[0][0]["name"],
    })
    for pg, vs in builds:
        names = [v["name"] for v in vs]
        assert len(names) == len(set(names)), f"duplicate visual names on {pg['displayName']}"
        write_json(os.path.join(DEFN, "pages", pg["name"], "page.json"), pg)
        for v in vs:
            write_json(os.path.join(DEFN, "pages", pg["name"], "visuals", v["name"], "visual.json"), v)

    bookmarks_dir = os.path.join(DEFN, "bookmarks")
    shutil.rmtree(bookmarks_dir, ignore_errors=True)
    for bm in plan_bookmarks:
        write_json(os.path.join(bookmarks_dir, f"{bm['name']}.bookmark.json"), bm)
    write_json(os.path.join(bookmarks_dir, "bookmarks.json"), {
        "$schema": f"{SCHEMA}/bookmarksMetadata/1.0.0/schema.json",
        "items": [{"name": bm["name"]} for bm in plan_bookmarks],
    })

    print(f"Wrote {len(builds)} pages, {sum(len(vs) for _, vs in builds)} visuals, "
          f"{len(plan_bookmarks)} bookmarks to {REPORT}")


if __name__ == "__main__":
    main()
