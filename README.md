# P&L Performance & Outlook

A Power BI P&L report in the style of the LinkedIn example: one statement matrix, three views,
budget / forecast / actual side by side, with the full-year landing built from actuals to the
October close plus forecast for the months still open.

![The statement](screenshots/statement.png)

## Where the data comes from

**Source: [General Ledger (Financial data set)](https://www.kaggle.com/datasets/irfansharif/generalledger)
on Kaggle**: `Data file for students.xlsx`.

> **The data is not in this repository.** That dataset is published under
> *"Data files © Original Authors"*, Kaggle's default, which reserves all rights and grants no
> redistribution licence. So neither the source workbook nor the CSVs derived from it are
> committed here. Everything needed to rebuild them is: download the dataset from the link above,
> drop the `.xlsx` into `data/source/`, and run the ETL (see [Rebuilding](#rebuilding)). It takes
> a few seconds.

It is a genuine double-entry general ledger, which is why it was picked over the "budget vs
actual" datasets that come up first in search; those are expense trackers, not P&Ls:

| | |
|---|---|
| GL lines | 27,909, dated 2018-01-01 to 2020-12-31 |
| Chart of accounts | 54 accounts, 26 of them P&L, with a Class / SubClass / Account hierarchy |
| Entities | 7 territories across 3 regions, used as the business units |
| Scale | FY2020 revenue 7.8m, gross margin 68%, net income 1.3m |

Its account hierarchy maps almost one-for-one onto the reference report's line structure, so the
statement is a real chart of accounts rather than an invented one.

### What is real and what is not

**Actuals are the ledger, untouched.** Every actual figure is a sum of real GL postings.

**Budget and forecast are generated**; see `etl/build_star_schema.py`. No public dataset carries
plan data at account × entity × month grain; that is proprietary FP&A data. Rather than pretend
otherwise, the ETL builds a planning layer from the actuals with rules that are stated in one
place and are deterministic, so the numbers reproduce exactly on a re-run:

- **Budget FY(n)**: prior-year actual per account × territory, grown by a per-account-group
  planned rate, skewed slightly per territory, then spread across months on a *smoothed*
  prior-year seasonality curve. Smooth, set once before the year, never revised.
- **Forecast FY(n)** at an October close: actual for January to October, and for November and
  December the budget re-based by how that line has actually been running
  (`clamp(actual YTD / budget YTD, 0.7, 1.4)`) plus a small re-forecast bias.

The consequence is the report's story: revenue landing 2.5% under plan while operating expenses
run 11.7% over, so EBITDA lands 21% below budget, and the variance bar chart shows the miss
sitting in the USA, UK and Australia while Germany and New Zealand are ahead.

If you have real plan data, replace `Budget` and `Forecast` rows in `data/fact_pl.csv`; nothing
downstream cares where they came from.

## How the statement is built

The interesting part of a P&L report is that subtotal rows (Gross Profit, EBITDA, EBIT) and the
detail rows beneath them have to coexist in one matrix without double counting.

- **`P&L Line`** is a disconnected table of the 21 ordered reporting lines.
- **`PL Bridge`** maps each line to the accounts that roll into it: a subtotal maps to every
  account beneath it, so accounts deliberately appear against several lines.
- **`[_Raw]`** reads the account list for the line in filter context and applies it with
  `TREATAS`. Using a filter rather than a bi-directional relationship is what keeps the shared
  accounts from being counted twice.
- **`Display Sign`** (−1 on cost lines) flips costs to print positive the way a statement reads,
  and doubles as the favourability rule: `variance × display sign > 0` is a good outcome on every
  row, so "spent less than planned" colours green without a per-line exception list.
- **Margin rows** carry the account set of the subtotal they measure, so the same measures resolve
  to that subtotal and the ratio has a numerator. They render as a percentage, and their variance
  in percentage points.

`etl/build_star_schema.py` asserts the structure foots before it writes anything: every subtotal
must be exactly the union of the lines building up to it, with no account counted twice. That
check caught a missing interest-expense account in Net Income during the build.

### The three views

A slicer on `Report View[View]` switches the matrix columns:

| View | Columns |
|---|---|
| YTD Performance | Budget YTD, Actual YTD, Δ YTD, Δ YTD %, Prior Yr YTD, YoY % |
| Full-Year Landing | BUD FY, FC FY, Δ BUD, Δ BUD %, AC YTD, FC to Go |
| Forecast Revision | BUD FY, FC FY, Δ BUD, BUD to Go, FC to Go, Δ to Go |

The captions sit on the matrix's **column axis** and a single measure, `[Cell]`, resolves each
cell by asking which column it is in. So the column *headings* change with the view, not just the
numbers.

A field parameter is the more obvious way to do this, and it is what the original LinkedIn post
used. It was tried first and abandoned: a field parameter binds a column into a measure-only
role, and hand-authored PBIR renders it as *"Can't determine relationships between the fields"*:
Power BI never expands the parameter into the measures behind it. The disconnected-table approach
needs no special metadata and is a plain star-schema pattern.

## Page 02: against plan

![Against plan](screenshots/against-plan.png)

The statement answers *where are we*. Page 02 answers *why*: January to the October close, actual
against the budget or against the same months a year earlier, for 2019 or 2020.

It says something the statement only implies. In 2020 revenue is **3.6% behind budget but EBITDA
is 26.2% behind**: costs did not come down with sales, and the EBITDA margin fell from 30.6% to
23.4%. USA (−$324k) and the UK (−$312k) carry the miss while New Zealand and Germany beat their
budgets, and the accounts that cost most are Sales itself (−$222k) and Commissions (−$82k). Against
2019 the picture changes shape rather than colour - revenue up 37.7%, EBITDA up only 4.0%, the
same margin squeeze.

- **Cards are SVG, drawn by DAX** - revenue and EBITDA with a ring of actual as a share of the
  comparison, a tile per business unit, and a bar per account. Each is one measure with
  `dataCategory: ImageUrl`.
- **Button slicers on disconnected tables** (`Plan Comparison`, `Plan Chart Line`,
  `Account Ranking`) choose the comparison, Revenue or EBITDA on the charts, and top or bottom
  accounts. Each toggle has its own table - two slicers on one column cross-filter each other.
- **Effect on profit needs no sign table.** Amounts stay signed as posted, so actual minus
  comparison is favourable when positive for income and cost alike.
- **A filter panel** (Region, Business Unit) opens over the page from two bookmarks. Business-unit
  pools use `ALLSELECTED` so the panel applies; the account pool uses `ALL`, because the Top/Bottom
  filter would otherwise shrink it to the eight rows on screen.
- **Where the profit went is HTML**, drawn by the same visual as page 03: revenue, gross profit, EBITDA, EBIT and
  net income, each filled to its share of the budget or the year before. It replaced the month-by-month variance chart, so the Revenue or
  EBITDA button now drives the line chart only. Page 01's five cards are drawn the same way.
- **Every sentence is a measure** - the standfirst, titles and subtitles rewrite with each choice.
  The standfirst judges the margin, not the two growth rates: its first version read "costs moved
  in step with sales" for +37.7% revenue against +4.0% EBITDA.

Built the way the whole series now is: mocked up in HTML with the real figures first
(`design/plan-mockup.src.html`, built by `design/build_mockup.py`), then generated - `etl/plan_model.py` writes the four tables,
`etl/plan_page.py` the page and bookmarks. Every figure was checked over XMLA against
`etl/comparison_expected.py` - in full for 2020 against budget, the headline for the other states,
and with a panel slicer pinned.

![Against plan, other states](screenshots/against-plan-other-states.png)

*Against 2019, Revenue on the charts, top accounts, and the filter panel open.*

The page shows year-to-date totals for each of the 26 accounts across all business units. As with
the statement, that is an aggregate of the ledger; no posting-level data is in this repository.

## Page 03: at a glance

The statement answers *where are we* with every column. Page 03 answers it in plain English: a
headline, the statement with a bar for each line's effect on profit, what makes up the gap, and one
line for each business unit. For 2020 it reads "EBITDA is heading for $1,998k, $530k short of budget".

- **Drawn by [HTML Content Secure](https://html-content.com/)**, a free AppSource visual certified by
  Microsoft. It allows no scripts and loads nothing from outside. Desktop downloads it when the
  report opens, so the first open needs an internet connection.
- **Four measures return HTML; the styling is not in them.** It sits in the visual's Stylesheet
  setting, which keeps the longest measure near 3,300 characters.
- **One set of templates.** `etl/glance_templates.py` feeds both the DAX and
  `etl/glance_preview.py`, which draws the page without Power BI and checks it against the visual's
  published rules.
- **The numbers are page 01's.** Every figure comes from the statement's own measures, and effect on
  profit is the same `variance × display sign` rule.
- **What it gives up.** An HTML table does not sort or export like a matrix, and clicking a row does
  not filter the page. Page 01 keeps all of that, which is why this page sits beside it.

Check it in Desktop's DAX query view with `etl/verify_glance.dax`.

## About and How to use

The report opens on two pages in front of the statement: **About** (what each page answers, the
data, and a coverage line from the hidden `About Data Coverage` measure) and **How to use**
(getting around, filtering, each page's interactions and what the colours mean). Both are built
by `etl/report_help.py`; the text about this report is in `etl/build_report.py`. The page order
is About, How to use, P&L Statement, Against Plan, At a Glance, Definitions.

## Layout

```
PL Performance and Outlook.pbip
├── PL Performance and Outlook.SemanticModel/   TMDL: 19 tables, 143 measures, 6 relationships
├── PL Performance and Outlook.Report/          PBIR: 6 pages, 98 visuals, 2 bookmarks, theme, mark
├── data/                                       not committed - see "Where the data comes from"
├── design/                                     the HTML mockup page 02 was built from
├── web/pl-performance-outlook.json             the aggregate summary the website page reads
└── etl/
    ├── build_star_schema.py                    source workbook -> star schema
    ├── build_report.py                         generates every PBIR visual, the theme and the band
    ├── plan_model.py                           generates page 02's measure table and toggle tables
    ├── plan_page.py                            page 02's visuals and filter-panel bookmarks
    ├── glance_model.py                        generates page 03's measures
    ├── glance_page.py                         page 03's visuals
    ├── glance_templates.py                    page 03's HTML and stylesheet, shared by the model and the preview
    ├── glance_preview.py                      draws page 03 without Power BI and checks its HTML
    ├── verify_glance.dax                      page 03's text, checked in DAX query view
    ├── html_panels.py                         page 01's cards and page 02's profit panel: templates and stylesheet
    ├── html_panels_preview.py                 the same panels from the CSVs, in pandas, and their DAX checks
    ├── verify_html_panels.dax                 those checks for the whole company: 9, run in DAX query view
    ├── milestone_html.py                      shared helpers for HTML drawn by a DAX measure
    ├── report_help.py                          the About and How to use pages (vendored library)
    ├── milestone_pbir.py                       shared report/DAX/TMDL helpers (vendored library)
    ├── comparison_expected.py                  page 02's figures from the CSVs, in pandas
    ├── verify_plan.ps1                         the same figures read back from the live model
    ├── refresh_model.ps1                       refreshes the open model over its XMLA endpoint
    ├── build_web_data.py                       emits the statement summary for the website
    ├── crop_screenshots.py                     crops Desktop captures to the report canvas
    └── check_tmdl.ps1                          parses the TMDL before opening Desktop
```

## House style

The report carries the Milestone BI palette - black `#000000`, orange `#FF6A00`, and the
site's greys - with the brand mark in a band across the top of the page, so it reads as the same
studio's work as the other reports. The mark is a registered image: the SVG lives in
`StaticResources/RegisteredResources/`, is listed in `report.json` under `resourcePackages` with
`"type": "Image"`, and binds to an `image` visual through a `ResourcePackageItem` expression rather
than a path.

Two things worth knowing if you restyle it. The theme applies a white card background and a
hairline border to **every** visual, textboxes included - so a textbox meant to sit on the dark
band needs `background: show=false` declared explicitly, or its white text lands on a white box and
vanishes. And an HTML visual shows a scrollbar when its content is taller than its box, so the cards on
page 01 are drawn to fit theirs.

## Publishing to the Power BI Service

The ledger may not be committed to a public repo, so the model cannot read its CSVs from GitHub the
way the other reports in this series do. It reads them from somewhere private instead: the OneDrive
for work (or SharePoint) copy of `data/`, which the Service reaches with an organisational sign-in
and no gateway. The published model reports `isOnPremGatewayRequired: false` and refreshes in about
three seconds.

The repository keeps the local-path model, which is what Desktop wants. Publishing stages a copy,
rewrites the seven partitions and sends that:

```
powershell -File etl/publish_cloud_model.ps1 -WorkspaceId <guid> -ModelId <guid> -DataUrl "<https address of data/>"
```

`-DataUrl` is the folder's OneDrive address, for example
`https://<tenant>-my.sharepoint.com/personal/<user>/Documents/<path>/data`. It is an argument rather
than a constant so that nobody's tenant ends up in the repo.

Two things decide whether this works, and both cost a failed attempt to learn:

- **One data source, not seven.** Every partition calls `Web.Contents` on the same root with the
  file in `RelativePath`, so the Service asks for one sign-in.
- **The root must answer 200 to a bearer token.** Saving credentials makes the Service test them
  with a GET on the root. The site's home page fails that test with *"The credentials provided for
  the Web source are invalid"* (status 400), although the sign-in itself was fine. The site's REST
  endpoint passes it, so the root is `<site>/_api/web` and each file is fetched as
  `GetFileByServerRelativePath(decodedurl='<server-relative path>')/$value`.

The script sets no credentials. An OAuth2 credential set through the API is a bare access token
that expires within the hour. Signing in once in the Service (model settings, Data source
credentials, OAuth2, privacy level Organizational) stores a refresh token instead.

The report is a separate item and needs no data: `updateDefinition` on the report alone is enough
for a layout or text change. Desktop's own Publish button still works too. It uploads the `.pbix`
with its cached data, but it replaces the model with the local-path one, so run
`publish_cloud_model.ps1` again afterwards.

Publishing from Desktop rewrites `report.json` on save. Two of those rewrites were Desktop
correcting this generator, and both are now folded back in: the `SharedResources` package naming the
base theme was missing entirely, and the schema versions were a release behind. Without that, every
save produced a diff and the next generator run silently undid it.

## The same report, on the web

The statement at
**[milestonebi.com/pl-performance-outlook](https://www.milestonebi.com/pl-performance-outlook/)**
is this report rebuilt as hand-written HTML and SVG, including the three-view switcher. It reads
`web/pl-performance-outlook.json`, generated by `etl/build_web_data.py` with the same account
mapping, the same display-sign rule and the same YTD window as the DAX measures, so the two agree
to the thousand.

That JSON **is** committed, and the ledger still is not. What it holds is the 21-line statement
already printed in this README's verification block and visible in the screenshot above, revenue by
month, and EBITDA variance across seven territories - an aggregate summary of a 27,909-line ledger,
with no GL posting and no account-level figure in it.

### Metric definitions: the model documents itself

![Metric definitions page](screenshots/definitions.png)

The last page is a data dictionary nobody maintains. Three calculated tables read the model's own
metadata with `INFO.VIEW.MEASURES()` at refresh, so the page lists every measure with the
description stored on it, its formula line by line, the measures it is built from and everything
that calls it. Pick a measure and it says what else moves if that measure changes.

- 143 measures, all with a written description (83 had none before this page). The
  build fails on a measure without one.
- 284 calls from one measure to another, found in DAX by searching each formula for the other
  names. The same parse written independently in Python finds the same 284.
- The formula is split into one row per line (`PATHITEM` over the line breaks) because a formula
  in a single cell cannot scroll.

The page is a kit, `etl/milestone_dictionary.py`; the per-report part is `etl/definitions_config.py`.

## Rebuilding

Download [the dataset](https://www.kaggle.com/datasets/irfansharif/generalledger), put
`Data file for students.xlsx` in `data/source/`, then:

```bash
python etl/build_star_schema.py && python etl/glance_model.py && python etl/plan_model.py && python etl/build_report.py && python etl/html_panels_preview.py
```

The first script turns the ledger into the CSV star schema the model reads; the second and
third write the tables behind pages 03 and 02 into the otherwise hand-written TMDL; the fourth
regenerates every PBIR visual.
Needs Python with `openpyxl`. **Close Power BI Desktop before running them** - `powerbi-desktop
reload` writes Desktop's in-memory copy back over the generated files, which silently undid a
regenerated measure here.

Then validate the report definition and the model:

```bash
powerbi-report-author validate "PL Performance and Outlook.Report"
```

```bash
powershell -ExecutionPolicy Bypass -File etl/check_tmdl.ps1
```

Run `check_tmdl.ps1` before opening Desktop. Power BI Desktop's failure mode for a malformed TMDL
folder is to open a blank **"Untitled"** window with no error dialog at all, which is
indistinguishable from a slow load; the script parses the folder with the same serializer Desktop
uses and prints the offending document and line number.

The model finds the CSVs through the `Data Folder` expression in
`PL Performance and Outlook.SemanticModel/definition/expressions.tmdl`. It is an **absolute path**,
so after cloning, point it at your own copy of `data/` before refreshing: it is the only path in
the project and nothing else needs changing. The value committed here, `C:\PL-Performance-Outlook\data`,
is a placeholder: clone to that folder or change it.

A PBIP opens with its partitions in a NoData state, so refresh before reading any figure on screen.

## Verification

The figures in the screenshot were checked against the model directly over XMLA rather than read
off the picture. The statement foots in all three views:

```
Revenue 7,520 − Cost of Sales 2,379          = Gross Profit 5,141
Gross Profit 5,141 − Operating Expenses 3,143 = EBITDA 1,998
EBITDA 1,998 − D&A 716                        = EBIT 1,282
EBIT 1,282 + Net Financial Result 22          = EBT 1,304
EBT 1,304 − Taxes 217                         = Net Income 1,088
AC YTD 5,893 + FC to Go 1,627                 = FC FY 7,520
```

Page 02 is checked the same way, against pandas with no DAX involved, in every state it can show:

```bash
powershell -File etl/refresh_model.ps1
powershell -File etl/verify_plan.ps1 -Year 2020 -Comparison "Budget"
python etl/comparison_expected.py 2020 budget
```

2020 against budget, $000: revenue 5,893 against 6,110; EBITDA 1,381 against 1,872; 2 of 7
business units ahead; 5 of 21 accounts favourable. Every month, unit and ranked account matched.
So did the headline figures for 2020 against 2019 and 2019 against budget, and the unit count and
EBITDA with Region = Europe pinned.

## Licence

The code, semantic model and report definition in this repository are MIT licensed; see
[LICENSE](LICENSE).

This does **not** extend to the source dataset, which is not distributed here and remains the
property of its author under Kaggle's *"Data files © Original Authors"* terms.
