"""The HTML and CSS behind page 03, At a Glance.

One copy, used twice: etl/glance_model.py turns each template into a DAX expression, and
etl/glance_preview.py fills the same template in Python to draw the page without Power BI.

The page is drawn by HTML Content Secure, the certified edition, so there are no scripts, no event
handlers and nothing loaded from outside. Two rules follow from how that visual works:

* The styling lives in the visual's Stylesheet setting, not in the measures. It keeps the measures
  short, and a filled Stylesheet setting is what switches off the visual's own body styling.
* Every attribute is in single quotes, so nothing needs doubling inside a DAX string.
"""

from __future__ import annotations

import re

CSS = """
* { box-sizing: border-box; }
#htmlContent { font-family: "Segoe UI", sans-serif; color: #3A3A3C; }
h1, h2, p { margin: 0; }
h1 { font-size: 26px; line-height: 1.25; font-weight: 600; color: #000000; }
.sub { margin-top: 4px; font-size: 15px; line-height: 1.4; }
.panel { padding: 12px 14px 6px; }
h2 { font-size: 17px; line-height: 1.35; font-weight: 600; color: #000000; }
.note { margin: 1px 0 8px; font-size: 13px; line-height: 1.4; color: #636366; }
table { width: 100%; table-layout: fixed; border-collapse: separate; border-spacing: 0; font-variant-numeric: tabular-nums; }
th, td { padding: 0 10px; border-top: 1px solid #E5E5EA; text-align: right; font-weight: 400; font-size: 14px; }
th:first-child { text-align: left; }
.st { padding: 8px 14px; }
.st th, .st td { height: 39px; }
.st th { white-space: nowrap; }
.st thead th { height: 34px; border-top: 0; font-size: 12px; color: #636366; }
.st thead .mid { text-align: center; }
.st .s th, .st .s td { font-weight: 600; color: #000000; background: #F5F5F7; }
.st .d th { padding-left: 26px; color: #636366; }
.st .k { background: #000000; }
.st .k th, .st .k td { height: 46px; font-weight: 600; color: #FFFFFF; background: #000000; border-top-color: #000000; }
.b { display: grid; grid-template-columns: 1fr 1fr; height: 18px; align-items: center; }
.b i { display: block; height: 14px; }
.b .n { justify-self: end; background: #B3261E; }
.b .p { background: #1E7A4C; }
.k .b .n { background: #F08A80; }
.k .b .p { background: #7CC9A2; }
.b .r { padding-left: 8px; text-align: left; line-height: 18px; }
.b .l { padding-right: 8px; text-align: right; line-height: 18px; }
.dr th, .dr td { height: 43px; }
.un th, .un td { height: 45px; }
.dr i { display: block; height: 14px; }
.cost { background: #000000; }
.sales { background: #FF6A00; }
.help { background: #1E7A4C; }
.un th { color: #000000; }
.un .say { text-align: left; }
.bad { font-weight: 600; color: #B3261E; }
.good { font-weight: 600; color: #1E7A4C; }
""".strip()

T = {
    "headline": "<h1>{title}</h1><p class='sub'>{sub}</p>",
    "statement": (
        "<div class='st'><table><thead><tr><th scope='col' style='width:27%'>Full year, $000</th>"
        "<th scope='col' style='width:10%'>Budget</th><th scope='col' style='width:10%'>{landing}</th>"
        "<th scope='col' class='mid' style='width:31%'>Effect on profit against budget</th>"
        "<th scope='col' style='width:11%'>Change</th><th scope='col' style='width:11%'>Margin</th>"
        "</tr></thead><tbody>{rows}</tbody></table></div>"),
    "row": ("<tr class='{cls}'><th scope='row'>{name}</th><td>{budget}</td><td>{landing}</td>"
            "<td><div class='b'>{bar}</div></td><td>{change}</td><td>{margin}</td></tr>"),
    "bar_down": "<i class='n' style='width:{w}%'></i><span class='r'>{effect}</span>",
    "bar_up": "<span class='l'>{effect}</span><i class='p' style='width:{w}%'></i>",
    "drivers": ("<div class='panel dr'><h2>{title}</h2><p class='note'>{note}</p>"
                "<table><tbody>{rows}</tbody></table></div>"),
    "driver": ("<tr><th scope='row' style='width:34%'>{name}</th><td style='width:50%'>"
               "<i class='{cls}' style='width:{w}%'></i></td><td style='width:16%'>{effect}</td></tr>"),
    "units": ("<div class='panel un'><h2>{title}</h2><p class='note'>EBITDA against budget, $000</p>"
              "<table><tbody>{rows}</tbody></table></div>"),
    "unit": ("<tr><th scope='row' style='width:27%'>{name}</th><td class='say' style='width:56%'>{say}</td>"
             "<td class='{cls}' style='width:17%'>{effect}</td></tr>"),
    "empty": "<div class='panel'><p class='note'>No figures for this selection.</p></div>",
}


def dax(key: str, **expr: str) -> str:
    """The template as one DAX string expression, each {slot} replaced by the DAX given for it."""
    out = []
    for i, part in enumerate(re.split(r"\{(\w+)\}", T[key])):
        if i % 2:
            out.append(expr.pop(part))
        elif part:
            assert '"' not in part, key
            out.append(f'"{part}"')
    assert not expr, f"{key}: unused {list(expr)}"
    return " & ".join(out)


def fill(key: str, **value) -> str:
    """The template as finished HTML."""
    return T[key].format(**value)
