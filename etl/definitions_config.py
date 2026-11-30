"""Descriptions for the measures that had none in the model.
Read by the Metric definitions page.
"""

DESCRIPTIONS = {
    # Metrics: scenario bases
    "_Actual": "Actual amount for the P&L line in context, with costs shown positive. Ignores any filter on Scenario.",
    "_Budget": "Budget amount for the P&L line in context, with costs shown positive. Ignores any filter on Scenario.",
    "_Forecast": "Forecast amount for the P&L line in context, with costs shown positive. Ignores any filter on Scenario.",

    # Metrics: periods and variances
    "AC FY": "Actual for all twelve months of the year in context, ignoring any month or quarter filter. Includes November and December, which fall after the October close.",
    "Var BUD": "Full-year forecast less full-year budget. Costs are shown positive, so a positive figure on a cost line is an overspend.",
    "Var YTD": "Actual less budget, January to the October close. Costs are shown positive, so a positive figure on a cost line is an overspend.",
    "Var YTD %": "Year-to-date variance divided by the absolute year-to-date budget, so a negative budget cannot flip the sign. Blank when the budget is zero.",
    "Var to Go": "Forecast less budget for the months still open, November and December. Costs are shown positive, so a positive figure on a cost line is an overspend.",
    "YoY %": "Change in year-to-date actual on the same January to October window a year earlier, divided by the absolute prior-year figure. Blank when there is no prior year.",

    # Metrics: revenue denominators for margin rows
    "_Rev AC YTD": "Year-to-date actual for the Revenue line, whatever P&L line is in context. The denominator for margin rows.",
    "_Rev BUD YTD": "Year-to-date budget for the Revenue line, whatever P&L line is in context. The denominator for margin rows.",
    "_Rev PY YTD": "Prior-year year-to-date actual for the Revenue line, whatever P&L line is in context. The denominator for margin rows.",
    "_Rev BUD FY": "Full-year budget for the Revenue line, whatever P&L line is in context. The denominator for margin rows.",
    "_Rev FC FY": "Full-year forecast for the Revenue line, whatever P&L line is in context. The denominator for margin rows.",
    "_Rev FC to Go": "Forecast for November and December for the Revenue line, whatever P&L line is in context. The denominator for margin rows.",
    "_Rev BUD to Go": "Budget for November and December for the Revenue line, whatever P&L line is in context. The denominator for margin rows.",

    # Metrics: statement cell text
    "AC YTD Fmt": "Statement cell text for year-to-date actual: in $000 with negatives in brackets, or as a percentage of revenue on a margin row. Blank when zero.",
    "BUD YTD Fmt": "Statement cell text for year-to-date budget: in $000 with negatives in brackets, or as a percentage of revenue on a margin row. Blank when zero.",
    "PY YTD Fmt": "Statement cell text for prior-year year-to-date actual: in $000 with negatives in brackets, or as a percentage of revenue on a margin row. Blank when zero.",
    "BUD FY Fmt": "Statement cell text for full-year budget: in $000 with negatives in brackets, or as a percentage of revenue on a margin row. Blank when zero.",
    "FC FY Fmt": "Statement cell text for full-year forecast: in $000 with negatives in brackets, or as a percentage of revenue on a margin row. Blank when zero.",
    "FC to Go Fmt": "Statement cell text for the November and December forecast: in $000 with negatives in brackets, or as a percentage of revenue on a margin row. Blank when zero.",
    "BUD to Go Fmt": "Statement cell text for the November and December budget: in $000 with negatives in brackets, or as a percentage of revenue on a margin row. Blank when zero.",
    "Var YTD Fmt": "Statement cell text for the year-to-date variance to budget: signed $000, blank when zero. On a margin row it is the move in the margin, in percentage points.",
    "Var to Go Fmt": "Statement cell text for the November and December variance to budget: signed $000, blank when zero. On a margin row it is the move in the margin, in percentage points.",
    "Var YTD % Fmt": "Statement cell text for the year-to-date variance to budget as a signed percentage. Blank on margin rows.",
    "YoY % Fmt": "Statement cell text for the year-on-year change as a signed percentage. Blank on margin rows.",

    # Metrics: statement cell colours
    "_Var BUD Colour": "Font colour for the full-year variance to budget: green when favourable, red when adverse, grey when nil. Favourable means more income or less cost than budget.",
    "_Var YTD Colour": "Font colour for the year-to-date variance to budget: green when favourable, red when adverse, grey when nil. Favourable means more income or less cost than budget.",
    "_Var to Go Colour": "Font colour for the November and December variance to budget: green when favourable, red when adverse, grey when nil. Favourable means more income or less cost than budget.",
    "_YoY Colour": "Font colour for the year-on-year change: green when favourable, red when adverse, grey when nil. Favourable means more income or less cost than the prior year.",

    # Metrics: KPI strip and statement charts
    "KPI Revenue FC": "Full-year forecast revenue in $000, whatever P&L line is in context. Shown on the statement page's KPI strip.",
    "KPI EBITDA FC": "Full-year forecast EBITDA in $000, whatever P&L line is in context. Shown on the statement page's KPI strip.",
    "KPI EBITDA Var BUD": "Full-year forecast EBITDA less budget EBITDA, in $000. Negative means the year is forecast to land below budget. Used on the KPI strip and the business unit bar chart.",
    "KPI Net Income FC": "Full-year forecast net income in $000, whatever P&L line is in context. Shown on the statement page's KPI strip.",
    "KPI Gross Margin FC": "Full-year forecast gross profit divided by full-year forecast revenue.",
    "KPI EBITDA Margin FC": "Full-year forecast EBITDA divided by full-year forecast revenue. Shown on the statement page's KPI strip.",
    "Budget (month)": "Budget in $000 for the months in context, with costs shown positive. The budget line on the statement page's monthly chart.",
    "Forecast (month)": "Forecast in $000 for the months in context, with costs shown positive. The forecast line on the statement page's monthly chart.",

    # Plan Metrics: comparison choice
    "Plan Choice": "The comparison picked on the Against Plan page's button slicer: Budget or the prior year. Budget when nothing is picked.",

    # Plan Metrics: headline lines
    "Revenue Actual": "Actual revenue, January to the October close.",
    "Revenue Comparison": "Revenue for the same January to October months from the chosen comparison: the budget or the prior year's actuals. Blank when that comparison does not exist for the year.",
    "Revenue Variance %": "Revenue variance divided by the absolute comparison revenue. Blank when there is no comparison.",
    "Gross Profit Actual": "Actual gross profit, January to the October close.",
    "Gross Profit Comparison": "Gross profit for the same January to October months from the chosen comparison: the budget or the prior year's actuals. Blank when that comparison does not exist for the year.",
    "Gross Profit Variance %": "Gross profit variance divided by the absolute comparison gross profit. Blank when there is no comparison.",
    "EBITDA Actual": "Actual EBITDA, January to the October close.",
    "EBITDA Comparison": "EBITDA for the same January to October months from the chosen comparison: the budget or the prior year's actuals. Blank when that comparison does not exist for the year.",
    "EBITDA Variance %": "EBITDA variance divided by the absolute comparison EBITDA, so a negative base cannot flip the sign. Blank when there is no comparison.",
    "Net Income Actual": "Actual net income, January to the October close.",
    "Net Income Comparison": "Net income for the same January to October months from the chosen comparison: the budget or the prior year's actuals. Blank when that comparison does not exist for the year.",
    "Net Income Variance %": "Net income variance divided by the absolute comparison net income. Blank when there is no comparison.",
    "EBITDA Margin Actual": "Actual EBITDA divided by actual revenue, January to the October close.",
    "EBITDA Margin Comparison": "Comparison EBITDA divided by comparison revenue, for the budget or the prior year as chosen.",
    "Gross Margin Actual": "Actual gross profit divided by actual revenue, January to the October close.",
    "Gross Margin Comparison": "Comparison gross profit divided by comparison revenue, for the budget or the prior year as chosen.",

    # Plan Metrics: monthly charts
    "Plan Chart Metric": "The line picked for the Against Plan page's monthly charts: Revenue or EBITDA. EBITDA when nothing is picked.",
    "Chart Actual": "Actual revenue or EBITDA, following the chart's Revenue or EBITDA button.",
    "Chart Comparison": "Comparison revenue or EBITDA (budget or prior year), following the chart's Revenue or EBITDA button.",
    "Chart Variance": "Actual less comparison for revenue or EBITDA, following the chart's Revenue or EBITDA button. Positive is favourable.",
    "Chart Variance Colour": "Bar colour for the monthly variance chart: green when the variance is zero or above, red when it is below.",

    # Plan Metrics: business unit table
    "EBITDA Variance Colour": "Font colour for the EBITDA variance in the business unit table: green when zero or above, red when below.",
    "Units Ahead": "Number of business units in the selection whose EBITDA is above the comparison. Counts only units with a figure in either period. Blank when there is no comparison.",
    "Unit Variance % Label": "EBITDA variance as a signed percentage of the comparison, as text for the business unit table. Blank when there is no variance.",
    "EBITDA Actual $000": "Actual EBITDA, January to the October close, in $000 rounded to the nearest thousand. The actual column of the business unit table.",
    "EBITDA Comparison $000": "Comparison EBITDA (budget or prior year) in $000, rounded to the nearest thousand. The comparison column of the business unit table.",
    "EBITDA Variance $000": "EBITDA actual less comparison in $000, rounded to the nearest thousand. The variance column of the business unit table, which is sorted by it.",

    # Plan Metrics: account table
    "Account Comparison": "The account's comparison amount (budget or prior year) for January to October, shown unsigned. The effect column carries the sign.",
    "Accounts Favourable": "Number of accounts whose effect on profit is positive. Counts every account with a posting in either period, ignoring filters on the account. Blank when there is no comparison.",
    "Account Effect % Label": "The account's effect on profit as a signed percentage of its absolute comparison, as text. Reads \"new\" when the comparison is blank or zero. Blank for accounts outside the ranking.",
    "Account Effect Colour": "Font colour for the effect on profit in the account table: green when zero or above, red when below.",
    "Account Actual $000": "The account's actual amount, January to the October close, unsigned, in $000 rounded to the nearest thousand.",
    "Account Comparison $000": "The account's comparison amount (budget or prior year), unsigned, in $000 rounded to the nearest thousand.",
    "Account Effect $000": "The account's effect on profit (actual less comparison, signed as posted) in $000, rounded to the nearest thousand. Positive is favourable.",

    # Plan Metrics: titles, subtitles and the filter chip
    "Plan Title Line Chart": "Title of the monthly line chart on the Against Plan page. Names Revenue or EBITDA and the comparison, following both buttons.",
    "Plan Subtitle Line Chart": "Subtitle of the monthly line chart: how many months with actuals are ahead of the comparison. Blank when there is no comparison.",
    "Plan Title Variance Chart": "Title of the monthly variance chart on the Against Plan page. Names Revenue or EBITDA, following the chart button.",
    "Plan Subtitle Variance Chart": "Subtitle of the monthly variance chart: names the month with the largest variance in either direction and its size in $k. Blank when there is no comparison.",
    "Plan Title Unit Table": "Title of the business unit table on the Against Plan page. Names the comparison, budget or the prior year.",
    "Plan Subtitle Unit Table": "Subtitle of the business unit table: how many units are ahead of the comparison, and which is furthest behind or least ahead. Blank when there is no comparison.",
    "Plan Title Account Table": "Title of the account table on the Against Plan page, following its Top or Bottom button: the 8 accounts that helped or cost profit most against the comparison.",
    "Plan Subtitle Account Table": "Subtitle of the account table. Explains the effect on profit: income above or costs below the comparison counts as positive.",
    "Plan Filter Summary": "Text for the filter chip on the Against Plan page: lists region and business unit when either is filtered, otherwise reads \"No filters applied\".",
}
