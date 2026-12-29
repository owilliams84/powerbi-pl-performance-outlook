"""Draw page 03 without Power BI, and check its HTML against HTML Content Secure's published rules.

    python etl/glance_preview.py [out.html]

Reads the figures from web/pl-performance-outlook.json (FY2020, all business units) and fills the
same templates the DAX measures use, so it shows the markup and the stylesheet exactly. The file holds
rounded figures, so a margin here can sit 0.1 away from the report's (EBIT reads 17.0%, not 17.1%).
It does not run the DAX: etl/verify_glance.dax does that, in Power BI Desktop.
"""

from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

from glance_templates import CSS, T, fill

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "web" / "pl-performance-outlook.json").read_text(encoding="utf-8"))

# https://html-content.com/docs/sanitization, version 2.0: only what this page uses is listed.
ALLOWED_TAGS = {"div", "h1", "h2", "p", "span", "i", "table", "thead", "tbody", "tr", "th", "td"}
ALLOWED_ATTRS = {"class", "style", "scope"}
BLOCKED_CSS = re.compile(r"url\(|@import|@font-face|expression\(|attr\(|behavior\s*:|javascript:|progid:", re.I)

NAMES = {"External Revenue": "External revenue", "Sales Returns": "Sales returns", "Cost of Sales": "Cost of sales",
         "Gross Profit": "Gross profit", "Operating Expenses": "Operating expenses", "Indirect Labour": "Indirect labour",
         "General & Administration": "General and administration",
         "Depreciation & Amortisation": "Depreciation and amortisation", "Net Financial Result": "Net financial result",
         "Earnings Before Taxes": "Earnings before taxes", "Net Income": "Net income"}
WITH_MARGIN = {"Gross Profit", "EBITDA", "EBIT", "Earnings Before Taxes", "Net Income"}


def signed(v) -> str:
    return "0" if v == 0 else f"{v:+,.0f}"


def panels() -> dict[str, str]:
    lines = [r for r in DATA["statement"] if r["type"] != "Margin"]
    by = {r["line"]: r for r in lines}
    for r in lines:
        r["eff"] = r["varBUD"] * r["sign"]
    top = max(abs(r["eff"]) for r in lines)
    revenue = by["Revenue"]["fcFY"]
    rows = []
    for r in lines:
        w = f"{99 * abs(r['eff']) / top:.1f}"
        rows.append(fill(
            "row", name=NAMES.get(r["line"], r["line"]), budget=f"{r['budFY']:,}", landing=f"{r['fcFY']:,}",
            cls="k" if r["line"] == "EBITDA" else "s" if r["type"] == "Subtotal" else "d" if r["level"] == 2 else "x",
            bar=fill("bar_up" if r["eff"] > 0 else "bar_down", w=w, effect=signed(r["eff"])),
            change=f"{100 * r['varBUDpct']:+.1f}%",
            margin=f"{100 * r['fcFY'] / revenue:.1f}%" if r["line"] in WITH_MARGIN else ""))

    e = by["EBITDA"]
    parts = [("Revenue", "Revenue"), ("Cost of Sales", "Cost of sales"), ("Indirect Labour", "Indirect labour"),
             ("Marketing", "Marketing"), ("General & Administration", "Administration")]
    drivers = sorted(((by[key]["eff"], name) for key, name in parts), key=lambda p: -abs(p[0]))
    widest = abs(drivers[0][0])

    def say(b, f, v):
        if b < 0:
            return f"Loss grows from {abs(b)} to {abs(f)}"
        share = abs(v) / b
        side = "under" if v < 0 else "over"
        if share < 0.1:
            return f"Close to plan, {share:.0%} {side}"
        tail = {min(u["varBUD"] for u in DATA["variance"]): ", the largest miss",
                max(u["varBUD"] for u in DATA["variance"]): ", the largest gain"}.get(
                    v, f", landing at just {f}" if v < 0 and share >= 0.75 else "")
        return f"{share:.0%} {side}{tail}"

    units = sorted(DATA["variance"], key=lambda u: u["varBUD"])
    return {
        "Headline": fill("headline",
                         title=f"EBITDA is heading for ${e['fcFY']:,}k, ${-e['varBUD']}k short of budget",
                         sub=f"Higher operating costs explain ${by['Operating Expenses']['varBUD']}k of the gap. "
                             f"Lower gross profit explains the other ${-by['Gross Profit']['varBUD']}k."),
        "Statement": fill("statement", landing="Landing", rows="".join(rows)),
        "Drivers": fill("drivers", title="Administration and marketing drive over half",
                        note=f"The ${-e['varBUD']}k gap: extra cost in black, lost revenue in orange",
                        rows="".join(fill("driver", name=n, cls="sales" if n == "Revenue" else "cost",
                                          w=f"{99 * abs(v) / widest:.1f}", effect=signed(v)) for v, n in drivers)),
        "Units": fill("units", title="Five of seven units miss budget", rows="".join(
            fill("unit", name=u["unit"], say=say(u["budFY"], u["fcFY"], u["varBUD"]),
                 cls="bad" if u["varBUD"] < 0 else "good", effect=signed(u["varBUD"])) for u in units)),
    }


class Rules(HTMLParser):
    def __init__(self):
        super().__init__()
        self.open: list[str] = []

    def handle_starttag(self, tag, attrs):
        assert tag in ALLOWED_TAGS, f"<{tag}> is not one of the tags checked against the rules"
        for name, value in attrs:
            assert name in ALLOWED_ATTRS, f"{name} on <{tag}>"
            assert not BLOCKED_CSS.search(value or ""), value
        self.open.append(tag)

    def handle_endtag(self, tag):
        assert self.open and self.open.pop() == tag, f"unbalanced </{tag}>"


def check(html: str) -> None:
    p = Rules()
    p.feed(html)
    p.close()
    assert not p.open, p.open


def main() -> None:
    assert not BLOCKED_CSS.search(CSS) and "@" not in CSS
    built = panels()
    for html in [*built.values(), T["empty"]]:
        check(html)
    print("HTML and stylesheet pass the visual's published rules:",
          ", ".join(f"{n} {len(h):,} characters" for n, h in built.items()))
    if len(sys.argv) > 1:
        import glance_page
        boxes = []
        _, visuals = glance_page.build()
        for v in visuals:
            if v["visual"]["visualType"] != glance_page.HTML_VISUAL:
                continue
            pos = v["position"]
            name = v["visual"]["query"]["queryState"]["content"]["projections"][0]["nativeQueryRef"].split()[1]
            card = name != "Headline"
            # Each panel in its own frame, as Power BI does it, with the visual's own container ids.
            doc = (f"<!doctype html><style>body{{margin:0}}#htmlViewer{{width:100vw;height:100vh;overflow:auto}}</style>"
                   f"<style>{CSS}</style><div id='htmlViewer'><div id='htmlContent'><div>{built[name]}</div></div></div>")
            boxes.append(f'<iframe title="{name}" srcdoc="{doc.replace("&", "&amp;").replace(chr(34), "&quot;")}" '
                         f'style="position:absolute;left:{pos["x"]}px;top:{pos["y"]}px;width:{pos["width"]}px;'
                         f'height:{pos["height"]}px;box-sizing:border-box;border:{"1px solid #E5E5EA" if card else "0"};'
                         f'border-radius:4px;background:{"#fff" if card else "transparent"}"></iframe>')
        Path(sys.argv[1]).write_text(
            "<!doctype html><meta charset='utf-8'><body style='margin:0;width:1440px;height:900px;background:#F5F5F7;"
            "position:relative'><div style='height:60px;background:#000'></div>" + "".join(boxes), encoding="utf-8")


if __name__ == "__main__":
    main()
