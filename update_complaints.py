"""Monthly update of the SEBI complaints-data page (complaints.html) for ISFCAP Strategic Advisors LLP.

Publishes NIL complaints data for every completed month since SEBI registration (15 May 2026),
in the Annexure E format of the SEBI Master Circular for Research Analysts.
Run on the 1st of each month by .github/workflows/monthly-complaints.yml.
If a complaint is ever received, disable that workflow and publish the actual figures instead.
"""
import calendar
import datetime as dt
import pathlib
import re
import sys

REG_DATE = dt.date(2026, 5, 15)
PAGE = pathlib.Path(__file__).with_name("complaints.html")


def ist_today():
    return (dt.datetime.utcnow() + dt.timedelta(hours=5, minutes=30)).date()


def month_end(y, m):
    return dt.date(y, m, calendar.monthrange(y, m)[1])


def fmt(d):
    return f"{calendar.month_name[d.month]} {d.day}, {d.year}"


def fy_start(d):
    return dt.date(d.year if d.month >= 4 else d.year - 1, 4, 1)


def build(today):
    first = today.replace(day=1)
    last = first - dt.timedelta(days=1)  # last completed month end
    if last < REG_DATE:
        raise SystemExit("No completed month since registration yet")

    # monthly trend: months of the current financial year (from registration in the first FY)
    start = max(fy_start(last), REG_DATE.replace(day=1))
    months, y, m = [], start.year, start.month
    while (y, m) <= (last.year, last.month):
        months.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    zero4 = "<td>0</td><td>0</td><td>0</td><td>0</td>"
    monthly = "".join(
        f"        <tr><td>{i}</td><td>{calendar.month_name[mm]}, {yy}</td>{zero4}</tr>\n"
        for i, (yy, mm) in enumerate(months, 1))

    # annual trend: each financial year since registration
    annual, fy, i = "", fy_start(REG_DATE), 1
    while fy <= fy_start(last):
        label = f"{fy.year}-{str(fy.year + 1)[2:]}"
        fy_end = dt.date(fy.year + 1, 3, 31)
        lo = max(fy, REG_DATE)
        if fy_end <= last:
            label += f" ({fmt(lo)} to {fmt(fy_end)})" if lo != fy else ""
        else:
            label += f" ({fmt(lo)} to {fmt(last)})"
        annual += f"        <tr><td>{i}</td><td>{label}</td>{zero4}</tr>\n"
        fy, i = dt.date(fy.year + 1, 4, 1), i + 1

    total4 = "<td><strong>0</strong></td>" * 4
    row = lambda n, src: (f"        <tr><td>{n}</td><td>{src}</td><td>0</td><td>0</td><td>0</td>"
                          f"<td>0</td><td>0</td><td>&ndash;</td></tr>\n")
    return f"""<main>
  <div class="wrap">

    <div class="card">
      <h2>Investor Complaints Data</h2>
      <p class="note">Disclosure in terms of the SEBI Master Circular for Research Analysts &mdash;
      complaints data to be disclosed monthly by RAs on their website, latest by the 7th of the succeeding
      month. ISFCAP Strategic Advisors LLP was registered with SEBI on May 15, 2026.</p>

      <p class="note"><strong>Last updated: {fmt(today)}.</strong> No complaints have been received since registration.</p>

      <h3>Data for the month ending {fmt(last)}</h3>
      <div class="scroll">
      <table>
        <tr><th>Sr. No.</th><th>Received from</th><th>Pending at the end of last month</th>
            <th>Received</th><th>Resolved*</th><th>Total Pending#</th>
            <th>Pending complaints &gt; 3 months</th><th>Average resolution time^ (in days)</th></tr>
{row(1, "Directly from investors")}{row(2, "SEBI (SCORES)")}{row(3, "Other sources (if any)")}        <tr><td></td><td><strong>Grand Total</strong></td>{total4}<td><strong>0</strong></td><td>&ndash;</td></tr>
      </table>
      </div>
      <p class="note">Number of complaints received during the month against the RA due to impersonation by
      some other entity: 0</p>
      <p class="note">* Inclusive of complaints of previous months resolved in the current month.
      # Inclusive of complaints pending as on the last day of the month. ^ Average resolution time is the
      sum total of time taken to resolve each complaint, in days, in the current month divided by the total
      number of complaints resolved in the current month.</p>

      <h3>Trend of monthly disposal of complaints</h3>
      <div class="scroll">
      <table>
        <tr><th>Sr. No.</th><th>Month</th><th>Carried forward from previous month</th>
            <th>Received</th><th>Resolved*</th><th>Pending#</th></tr>
{monthly}        <tr><td></td><td><strong>Grand Total</strong></td>{total4}</tr>
      </table>
      </div>
      <p class="note">* Inclusive of complaints of previous months resolved in the current month.
      # Inclusive of complaints pending as on the last day of the month.</p>

      <h3>Trend of annual disposal of complaints</h3>
      <div class="scroll">
      <table>
        <tr><th>Sr. No.</th><th>Year</th><th>Carried forward from previous year</th>
            <th>Received</th><th>Resolved*</th><th>Pending#</th></tr>
{annual}        <tr><td></td><td><strong>Grand Total</strong></td>{total4}</tr>
      </table>
      </div>
      <p class="note">* Inclusive of complaints of previous years resolved in the current year.
      # Inclusive of complaints pending as on the last day of the year.</p>
    </div>

  </div>
</main>"""


if __name__ == "__main__":
    today = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else ist_today()
    html = PAGE.read_text(encoding="utf-8")
    new = re.sub(r"<main>.*?</main>", lambda _: build(today), html, count=1, flags=re.S)
    assert new != html or "<main>" in html
    PAGE.write_text(new, encoding="utf-8")
    print("complaints.html updated for", today)
