#!/usr/bin/env python3
"""Generate the Patrovex marketing site pages from one template.

Every page carries its own title, description, one h1, a link back to the demo,
and the same header and footer. Run: python3 build.py
"""
import os, html, json

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "dist")
SITE = "https://patrovex-preview.pages.dev"

# Preview-only noindex. Off unless PREVIEW_NOINDEX=1, so the production build
# keeps exactly the metadata it has today: same canonicals, same sitemap, indexable.
PREVIEW_NOINDEX = os.environ.get("PREVIEW_NOINDEX") == "1"
ROBOTS_META = '<meta name="robots" content="noindex, nofollow">\n' if PREVIEW_NOINDEX else ''
DEMO = "https://patrovex.netlify.app/login/"

NAV = [
    ("/features/", "Features"),
    ("/industries/", "Industries"),
    ("/resources/", "Guides"),
    ("/pricing/", "Pricing"),
    ("/about/", "About"),
    ("/contact/", "Contact"),
]

FOOTER_PRODUCT = [
    ("/scheduling/", "Scheduling"),
    ("/attendance/", "Attendance and clock in"),
    ("/alerts/", "Alerts"),
    ("/patrols/", "Patrols"),
    ("/incident-reports/", "Incident reports"),
    ("/client-reports/", "Client reports"),
    ("/payroll-and-invoices/", "Payroll and invoices"),
    ("/guard-app/", "The guard app"),
]
FOOTER_INDUSTRY = [
    ("/industries/construction/", "Construction sites"),
    ("/industries/residential/", "Residential and condos"),
    ("/industries/warehousing/", "Warehousing and logistics"),
    ("/industries/office-buildings/", "Office buildings"),
    ("/industries/parking-garages/", "Parking garages"),
    ("/industries/hotels/", "Hotels"),
    ("/industries/campuses/", "Campuses"),
    ("/industries/event-venues/", "Event venues"),
    ("/industries/mobile-patrol-services/", "Mobile patrol services"),
]
FOOTER_COMPANY = [
    ("/resources/", "Guides"),
    ("/about/", "About"),
    ("/contact/", "Contact"),
    ("/book-a-demo/", "Book a demo"),
    ("/faq/", "FAQ"),
    ("/pricing/", "Pricing"),
    ("/privacy/", "Privacy"),
]

# Trust, help and housekeeping links. Defined in utility_pages.py so that file
# owns its own pages and this list stays in one place.
import utility_pages
FOOTER_TRUST = utility_pages.TRUST_LINKS


def load_content():
    items = []
    cdir = os.path.join(ROOT, "content")
    if not os.path.isdir(cdir):
        return items
    for name in sorted(os.listdir(cdir)):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(cdir, name)) as f:
            items.append(json.load(f))
    return items


CONTENT = load_content()
def _label(slug):
    return slug.replace("-", " ").capitalize()


# Overnight expansion batches declare their own group in the content file, so a
# writer never has to edit this file or the hub. Unknown groups fall through to
# "More guides" rather than disappearing.
NEW_GROUPS = [
    ("scheduling", "Scheduling, shifts and attendance",
     "Filling the week, covering gaps and keeping the attendance record straight."),
    ("payroll", "Payroll, invoicing and compliance",
     "Turning approved hours into pay, invoices and the records an auditor asks for."),
    ("reporting-ops", "Client reporting and operations",
     "What the client is told and when, and the site paperwork behind it."),
    ("site-operations", "Site operations by trade",
     "How the routine changes from one kind of site to the next, and what the record has to carry."),
    ("templates", "Templates and paperwork",
     "The documents a guard agency keeps, and the question each one answers."),
    ("comparisons", "Comparisons", "Two options side by side, with the trade-off named."),
]
NEW_MENU_LABELS = {"scheduling": "Scheduling and shifts", "payroll": "Payroll and invoicing",
                   "reporting-ops": "Client reporting", "site-operations": "Site operations",
                   "templates": "Templates"}

MENU_LABELS = {"schedule": "Schedule and cover", "pay": "Attendance and pay",
               "incidents": "Patrols and reports", "site": "Run a site",
               "people": "Guards and supervision", "buying": "Buying software",
               "switching": "Switch and roll out"}

TASK_GROUPS = [
    ("schedule", "Schedule and cover the week",
     "Build a roster that holds, cover short notice, and keep dates and sites straight.",
     ["shift-scheduling", "recurring-roster-review", "roster-mistakes", "reducing-no-shows",
      "last-minute-cover-availability", "shift-swap-approval", "multi-site-management",
      "overnight-shift-dates", "site-time-zone-records"]),
    ("pay", "Attendance, pay and cost",
     "Turn clock-ins into a payrun, an invoice and a cost figure that agree with each other.",
     ["geofenced-clock-in", "attendance-exception-queue", "overtime-and-pay-maths",
      "guard-payroll-from-attendance", "invoice-query-triage", "timesheet-dispute-pack",
      "weekly-operating-cost-review", "guard-company-kpis"]),
    ("incidents", "Patrols, incidents and the client's report",
     "Record what happened, prove the round was walked, and give the client a report they can use.",
     ["proving-a-patrol-happened", "writing-incident-reports", "incident-correction-note",
      "client-daily-report", "report-recipient-check", "client-security-report-review",
      "monthly-client-service-review", "control-room-incident-triage"]),
    ("site", "Run a site and keep its instructions current",
     "Post orders, handovers, site changes and the daily checks a supervisor works through.",
     ["security-supervisor-daily-checklist", "duty-checklist-review", "post-orders",
      "post-orders-version-control", "policy-change-briefing", "site-manager-security-briefing",
      "new-client-site-handoff", "guard-shift-handover", "closeout-open-items"]),
    ("people", "Guards, supervision and the control room",
     "The shift-level work around people: briefing, cover, fatigue, training and what a supervisor checks.",
     ["guard-onboarding", "guard-radio-communication", "guard-near-miss-reporting",
      "guard-fatigue-and-night-work", "guard-break-relief", "guard-equipment-readiness",
      "guard-conflict-deescalation", "supervisor-post-review", "supervisor-shift-feedback",
      "supervisor-night-shift-checks", "supervisor-training-follow-up", "supervisor-welfare-check",
      "acting-supervisor-handoff", "corrective-action-verification", "guard-retention-review",
      "licence-renewal-follow-up", "guard-training-matrix", "guard-drill-debrief",
      "scheduler-post-competency-matrix", "scheduler-planned-absence-reserve",
      "control-room-shift-readiness", "control-room-workload-rotation", "control-room-alarm-log-review"]),
    ("buying", "Choose and buy guard software",
     "Requirements, evaluation, due diligence and the agreement, from the buyer's side of the table.",
     ["buying-guard-software", "security-guard-software-pricing", "guard-software-roi",
      "in-house-vs-contract-security", "security-guard-contract-checklist",
      "guard-software-requirements-brief", "guard-software-rfp-outline",
      "guard-software-evaluation-scorecard", "guard-software-evaluation-evidence-log",
      "guard-software-procurement-decision-note", "guard-software-demo-agenda",
      "guard-software-reference-check", "guard-software-vendor-due-diligence",
      "guard-software-vendor-risk-tier", "guard-software-data-security-review",
      "guard-software-integration-checklist", "guard-software-contract-review",
      "guard-software-support-model", "guard-software-continuity-review",
      "guard-software-data-retention-terms"]),
    ("switching", "Switch, pilot and roll out",
     "Move from one system to another, or get a first site working before the rest follow.",
     ["switching-guard-software", "pilot-one-site", "guard-software-implementation-plan",
      "guard-software-buyer-readiness", "guard-software-rollout-communications"]),
]


def _menus():
    """Industry and guide menus. Guides are listed by task group, not one per page:
    with a hundred guides a per-page menu stops being navigable, especially on a phone.
    Every guide is still reachable from the hub, which the site check verifies."""
    inds = list(FOOTER_INDUSTRY)
    guides = [(("/resources/#%s" % gid), MENU_LABELS.get(gid, label)) for gid, label, _blurb, _slugs in TASK_GROUPS]
    guides.extend([(("/resources/#%s" % gid), NEW_MENU_LABELS.get(gid, label)) for gid, label, _blurb in NEW_GROUPS])
    guides.append(("/resources/#reporting", "Reporting and admin"))
    if any(item["path"].startswith("/operations/") for item in CONTENT):
        guides.append(("/operations/", "Site operating guides"))
    guides.append(("/resources/forms/", "Printable forms"))
    for item in CONTENT:
        path = item.get("path", "")
        slug = path.strip("/").split("/")[-1]
        if path.startswith("/industries/"):
            inds.append((path, _label(slug)))
    def dedupe(rows):
        seen, out = set(), []
        for href, label in rows:
            if href in seen:
                continue
            seen.add(href)
            out.append((href, label))
        return out
    return dedupe(inds), dedupe(guides)


def header(active):
    # A real nav: the main pages inline, Industries and Guides as click-to-open
    # menus, and the demo button. The menus are <details>, so they open with a
    # keyboard and a screen reader without any JavaScript. Below 720px the inline
    # links step aside for a Menu disclosure that carries everything.
    industries, guides = _menus()

    def on_for(href):
        return " on" if active == href else ""

    def nav_item(href, label):
        current = ' class="on" aria-current="page"' if active == href else ''
        return '<a href="%s"%s>%s</a>' % (href, current, html.escape(label))

    def drop(href, label, items):
        in_section = active.startswith(href) or (href == "/resources/" and active.startswith("/operations/"))
        on = " on" if in_section else ""
        links = "".join(nav_item(h, l) for h, l in items)
        return ('<details class="drop hide-sm"><summary class="navlink%s">%s</summary>'
                '<div class="drop-panel"><a class="panel-hub" href="%s">All %s</a>%s</div></details>'
                % (on, label, href, label.lower(), links))

    top = "".join([
        '<a href="/features/" class="hide-sm%s">Features</a>' % on_for("/features/"),
        drop("/industries/", "Industries", industries),
        drop("/resources/", "Guides", guides),
        '<a href="/pricing/" class="hide-sm%s">Pricing</a>' % on_for("/pricing/"),
        '<a href="/about/" class="hide-sm%s">About</a>' % on_for("/about/"),
        '<a href="/contact/" class="hide-sm%s">Contact</a>' % on_for("/contact/"),
    ])

    def group(title, items):
        return ('<span class="menu-head">%s</span>'
                % title) + "".join(nav_item(h, l) for h, l in items)

    panel = "".join([
        group("Product", [("/features/", "Features"), ("/pricing/", "Pricing")]),
        group("Industries", [("/industries/", "All industries")] + industries),
        group("Guides", [("/resources/", "All guides")] + guides),
        group("Company", [("/about/", "About"), ("/contact/", "Contact"),
                          ("/book-a-demo/", "Book a demo"), ("/faq/", "FAQ")]),
    ])

    return """<header class="site">
  <div class="wrap">
    <a class="brand" href="/">Patrovex</a>
    <nav class="top" aria-label="Main">
      %s
      <a class="cta" href="%s">Open the demo</a>
    </nav>
    <details class="menu">
      <summary aria-label="Open the menu">Menu</summary>
      <div class="menu-panel">%s</div>
    </details>
  </div>
</header>""" % (top, DEMO, panel)


def footer():
    def col(title, items):
        lis = "".join('<li><a href="%s">%s</a></li>' % (h, l) for h, l in items)
        return '<div><h4>%s</h4><ul>%s</ul></div>' % (title, lis)

    return """<footer class="site">
  <div class="wrap footer-grid">
    <div>
      <div class="brand" style="font-size:17px">Patrovex</div>
      <p class="small muted" style="margin-top:8px;max-width:280px">Scheduling, attendance and patrol records for security companies.</p>
      <p class="small muted">Built by Ratawa Technologies, Zirakpur, Punjab, India.</p>
    </div>
    %s
    %s
    %s
    %s
  </div>
  <div class="wrap" style="margin-top:26px;border-top:1px solid var(--line);padding-top:18px;display:flex;gap:12px;flex-wrap:wrap;justify-content:space-between">
    <span>Patrovex by Ratawa Technologies, 2026.</span>
    <span><a href="mailto:hello@ratawatechnologies.com">hello@ratawatechnologies.com</a> &nbsp; <a href="%s">Live demo</a></span>
  </div>
</footer>""" % (col("Product", FOOTER_PRODUCT), col("Industries", FOOTER_INDUSTRY), col("Company", FOOTER_COMPANY), col("Trust", FOOTER_TRUST), DEMO)


def page(path, title, description, h1, lede, blocks, active, extra_head=""):
    body = []
    body.append('<div class="hero" style="padding:54px 0 28px"><div class="wrap">')
    body.append("<h1>%s</h1>" % h1)
    if lede:
        body.append('<p class="lede">%s</p>' % lede)
    body.append('<div class="cta-row"><a class="btn btn-primary" href="%s">Open the live demo</a>'
                '<a class="btn" href="/book-a-demo/">Book a demo</a></div>' % DEMO)
    body.append('<p class="small muted" style="margin-top:10px;max-width:620px">The demo is a shared company seeded with synthetic guards, sites and incidents. Do not type real names, addresses or incident details into it.</p>')
    body.append("</div></div>")

    for block in blocks:
        if block.get("jump"):
            body.append('<div class="wrap" style="padding:16px 0 2px"><nav aria-label="Jump to a group" style="display:flex;flex-wrap:wrap;gap:8px">')
            for _jid, _jlabel in block["jump"]:
                body.append('<a href="#%s" style="display:inline-block;padding:7px 13px;border:1px solid #d7dce5;border-radius:999px;font-size:14px;font-weight:600;color:var(--brand);text-decoration:none;background:#fff">%s</a>' % (_jid, _jlabel))
            body.append('</nav></div>')
            continue
        kind = block.get("kind", "section")
        _sid = ' id="%s"' % block["id"] if block.get("id") else ""
        if kind == "band":
            body.append('<div class="band"><section class="tight"%s><div class="wrap">' % _sid)
        elif kind == "section":
            body.append('<section class="tight"%s><div class="wrap">' % _sid)
        else:
            body.append('<section class="tight"%s><div class="wrap">' % _sid)
        if block.get("h2"):
            body.append("<h2>%s</h2>" % block["h2"])
        if block.get("p"):
            _p = block["p"]
            if isinstance(_p, list):
                _p = "</p><p>".join(str(x) for x in _p if x)
            body.append('<p class="muted" style="max-width:700px">%s</p>' % _p)
        if block.get("bullets"):
            body.append('<ul class="ticks" style="margin-top:14px;max-width:760px">')
            for b in block["bullets"]:
                body.append("<li>%s</li>" % b)
            body.append("</ul>")
        if block.get("cards"):
            body.append('<div class="grid g3" style="margin-top:20px">')
            for c in block["cards"]:
                if isinstance(c, dict):
                    _h = c.get("title") or c.get("h") or c.get("heading") or ""
                    _b = c.get("body") or c.get("p") or c.get("text") or ""
                    _href = c.get("href") or c.get("path") or ""
                else:
                    _h, _b = c[0], c[1] if len(c) > 1 else ""
                    _href = c[2] if len(c) > 2 else ""
                if not _href:
                    _href = TITLE_TO_PATH.get((_h or "").strip().lower(), "")
                if _href:
                    _h = "<a href='%s' style='color:var(--brand)'>%s</a>" % (_href, _h)
                body.append('<div class="card"><h3>%s</h3><p class="muted">%s</p></div>' % (_h, _b))
            body.append("</div>")
        if block.get("note"):
            body.append('<div class="note" style="margin-top:20px;max-width:760px">%s</div>' % block["note"])
        if block.get("cta"):
            body.append('<p style="margin-top:22px"><a class="btn btn-primary" href="%s">Open the live demo</a> '
                        '<a class="btn" href="/book-a-demo/">Book a demo</a></p>' % DEMO)
        if kind == "band":
            body.append("</div></section></div>")
        else:
            body.append("</div></section>")

    doc = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
%s<link rel="canonical" href="%s%s">

<link rel="stylesheet" href="/styles.css">
%s</head>
<body>
%s
%s
%s
</body>
</html>
""" % (title, description, ROBOTS_META, SITE, path, extra_head, header(path), "\n".join(body), footer())

    out = os.path.join(OUT, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        f.write(doc)
    return out


HONEST_TAIL = {
    "h2": "What it does not do yet",
    "p": "We would rather you hear it from us than find it in a demo.",
}


def product_page(path, title, desc, h1, lede, bullets, gaps, active="/features/"):
    return page(path, title, desc, h1, lede, [
        {"h2": "What it does today", "bullets": bullets},
        {"kind": "band", "h2": HONEST_TAIL["h2"], "p": HONEST_TAIL["p"], "bullets": gaps, "cta": True},
    ], active)


# ---------------------------------------------------------------- product pages
product_page(
    "/scheduling/",
    "Guard scheduling software: a week grid you can drag | Patrovex",
    "Schedule guards on a week grid. Drag a shift to another guard or day, block double-bookings, and see expired licences on the roster.",
    "Drag the week into place",
    "A week grid of guards and days. Move a shift and it saves. The roster keeps the rules so you do not have to.",
    [
        "Guards down the side, the seven days of the week across the top",
        "Drag a shift onto another guard or another day, and it saves on the drop",
        "A shift that would double-book a guard is refused, and the shift it clashes with is named",
        "Anything longer than sixteen hours is caught before it is saved",
        "A guard with an expired licence, or no licence on file, is marked on the grid",
        "Previous, This week and Next move the whole board a week at a time",
    ],
    [
        "No repeat patterns yet. Every shift is placed by hand.",
        "No open shift claiming. A guard cannot pick up an unassigned shift from their phone.",
    ],
)

product_page(
    "/attendance/",
    "Geofenced clock in and out for guards | Patrovex",
    "Guards clock in on their phone inside the site geofence. Late is recorded in minutes, early clock-ins are flagged, and every guard has a seven day timesheet.",
    "Clock in where the work is",
    "Guards clock in on their own phone. The site geofence decides whether it counts, and the difference from the rostered start is recorded in minutes.",
    [
        "Clock in and out from the guard's phone, against the shift they are rostered for",
        "The position is checked against the site geofence. Outside it, clock-in is refused and the distance is shown, so nobody argues about it later",
        "On time or late, recorded in minutes against the rostered start",
        "An early clock-in is shown as early, so hours are not quietly banked",
        "Clock out closes the row, and the hours worked are on the timesheet",
        "Each guard has a seven day timesheet: site, in, out, hours, and the difference from the roster",
    ],
    [
        "No offline mode. The phone needs a signal to clock in.",
        "No face check or photo on clock-in. The geofence and the shift are what the record rests on.",
    ],
)

product_page(
    "/alerts/",
    "Licence, shift and duty alerts for security companies | Patrovex",
    "One board for the things that go wrong: licences expiring, shifts that started with nobody clocked in, late clock-ins and duties past their time.",
    "The things that go wrong, on one board",
    "A manager should not have to go looking for the problem. Patrovex puts the four things that cost a security company money in one place.",
    [
        "Licence missing, expired, or expiring within thirty days, and a second band for sixty",
        "A shift that started with nobody clocked in",
        "A shift starting within thirty minutes",
        "A late clock-in, with the number of minutes",
        "Duties that turn warning fifteen minutes before they are due, due now at five, and missed after",
        "The board reads itself again every thirty seconds while it is open",
    ],
    [
        "No push notification to a phone yet. The board is a screen somebody opens.",
        "No alert routing rules. Everyone who can see the company sees the same board.",
    ],
)

product_page(
    "/patrols/",
    "Patrol checkpoint tours with a scan history | Patrovex",
    "Build a route, print a code per checkpoint, and let the guard scan the walk on their phone. The office sees what was scanned, when, and what was missed.",
    "Proof that the walk happened",
    "A guard scans a tag at each checkpoint. The tour records the time of every scan, and the office sees what was missed without asking anyone.",
    [
        "Routes with an ordered list of checkpoints, and a target time for the walk",
        "One short code per checkpoint, printed on a tag and stuck where the checkpoint is",
        "The guard starts a tour on the phone and scans each tag as they reach it",
        "Every scan is stamped with a time, and a tour is marked complete or incomplete",
        "History shows checkpoints scanned against expected, per tour, per site",
        "A checkpoint scanned twice in one tour counts once, so walking past again does not pad the record",
    ],
    [
        "No NFC tags and no GPS breadcrumbs along the route. The proof is the scan at the checkpoint, not the path between them.",
        "No photo required on a scan.",
    ],
)

product_page(
    "/incident-reports/",
    "Incident reports with photos | Patrovex",
    "Log an incident with a type, a severity, what was done and photos. Photos are attached to the incident, and the day goes out to the client as one report.",
    "Write it down while it is fresh",
    "An incident is a type, a severity, what happened and what was done. Photos are attached to the incident, and the daily report link shows that day's incident photos to whoever holds it.",
    [
        "Types that match the job: intrusion, trespass, theft, damage, vandalism, injury, medical, fire, other",
        "Three severities, so a propped fire door and a fire are not the same line in a report",
        "A description and the action taken, in the guard's own words",
        "Photos attached to the incident, stored privately per company",
        "Filter the log by site and by type",
        "Open or closed, so the office knows what still needs a call",
    ],
    [
        "No automatic escalation. Nothing is pushed to a client when an incident is logged.",
        "No incident numbering or custom fields yet.",
    ],
)

product_page(
    "/client-reports/",
    "Daily client reports without a client login | Patrovex",
    "Build a day at one site and share it as a link. The client opens it on a phone, no account, and the link expires or can be revoked.",
    "The client gets a report, not a login",
    "Most clients want to know one thing: who was on site, and did anything happen. Patrovex answers it with a link, not an account.",
    [
        "One site, one day: shifts booked, guards, clock in and clock out, and attendance",
        "The day's incidents, in plain language, with the action taken",
        "A prepared-for line carrying the client's name",
        "Opens in a browser on a phone and prints to PDF from the same screen",
        "The link expires after thirty days, and can be revoked at any time. Revoking closes the report page; photo links a client already has can keep working until they expire",
        "The same client can also open a read-only portal for their sites; the report link stays the way to send one day's record",
        "No account needed to open a report link",
    ],
    [
        "Nothing is emailed from the app. You send the link yourself.",
        "No scheduled sending. A report is built for a day you choose, when you choose.",
    ],
)

product_page(
    "/payroll-and-invoices/",
    "Payruns and client invoices from the same hours | Patrovex",
    "Build a payrun from approved attendance with overtime from the threshold you set, then invoice the client from the same hours and see the margin.",
    "The same hours, both directions",
    "Attendance is already recorded. Payroll and invoicing read the same rows, so the hours you pay for are the hours you bill.",
    [
        "Payruns built from approved attendance, with hours per guard and per site",
        "Overtime after the threshold you set, at the multiplier you set",
        "Client invoices built from the same hours, with the margin against pay shown",
        "A flag when a site has no client attached, so hours are not billed to nobody",
        "One currency for the company, set once",
        "A payrun detail that shows where the hours came from",
    ],
    [
        "No payment is taken and no payslip is issued. This is the arithmetic and the record, not a payroll bureau.",
        "Nothing is sent to a client or an accountant from inside the app.",
    ],
)

product_page(
    "/guard-app/",
    "The guard app: shift, clock in, duties and patrols | Patrovex",
    "The guard's whole day on a phone: today's shift, clock in inside the geofence, the next seven days, duties to tick off, patrol tags to scan.",
    "The guard's whole job on a phone",
    "A guard should not need training to use this. Open it, see today, clock in, do the walk, write down what happened.",
    [
        "Today's shift: the site, the hours, and the site address",
        "Clock in and out, checked against the geofence",
        "The next seven days of that guard's roster, with today marked",
        "A seven day timesheet, so a guard can check their own hours",
        "Today's duties, with one tap to mark one done",
        "The patrol tour for the site, scanning each checkpoint as they go",
        "An incident form, with photos, straight from the phone",
    ],
    [
        "It runs in the phone browser. There is no app store download yet.",
        "No offline mode and no push notifications.",
    ],
)

product_page(
    "/dashboard/",
    "Dashboard: is today covered? | Patrovex",
    "One board for the morning question: shifts today, who has clocked in, who is late, open incidents and licences running out.",
    "Is today covered?",
    "Six numbers read from the company's own rows, refreshed every minute. The dashboard exists so a manager does not open five screens to answer one question before the first call of the day.",
    [
        "Shifts today, and how many guards are rostered against them",
        "Covered: how many rostered guards have clocked in, and whether the day is covered or partly covered",
        "Late: who clocked in late today, with the minutes on the alerts board",
        "Missed clock-ins: a shift that started with nobody clocked in",
        "Open incidents, with the reports screen a click away",
        "Licences due within sixty days, split into expired and none on file",
        "Today's shifts as a table: time, site, guard, state",
        "A licence renewal list, and a notification centre with an unread count",
    ],
    [
        "The dashboard is today only. The month lives in payroll and in the reports screen.",
        "Nothing is pushed to a phone or emailed. The board is a screen somebody opens.",
        "Every manager in the company sees the same board. There are no per-branch views.",
    ],
)

product_page(
    "/sites-and-geofences/",
    "Sites and geofences: where a clock-in counts | Patrovex",
    "Each site is a record: the client, the address, and the geofence radius a guard must be inside to clock in. Shifts, patrols and reports hang off it.",
    "A site is a place, a client and a circle",
    "Sites is where the company's places of work live. Everything else points at one: the shift, the clock-in, the patrol route, the incident, the daily report.",
    [
        "Each site holds the client it belongs to, the address, the geofence radius and the coordinates",
        "The geofence is the circle a guard must be inside to clock in. The radius is set per site; the demo runs between 100 and 200 metres",
        "A clock-in outside the fence is refused, and the distance is shown, so nobody argues about it later",
        "Shifts, patrol routes, incidents and daily reports are all per site",
        "A site with no client attached is flagged on the payrun, so hours are not billed to nobody",
        "Edit a site when the property changes, and the fence moves with it",
    ],
    [
        "The fence is a circle with a radius. There are no polygons and no map view.",
        "No site documents or post orders attached to the record.",
        "No per-site guard list outside the roster.",
    ],
)

product_page(
    "/duties/",
    "Duties with a due time | Patrovex",
    "Add a duty with a site, a guard and a due time. The alerts board turns it warning, due now and missed, and the guard sees today's duties on their phone.",
    "Duties that have a time on them",
    "A post order is a list of jobs. A duty is one of those jobs with a site, a guard and a due time, so it can go wrong visibly instead of quietly.",
    [
        "A duty carries the site, the guard and the time it is due",
        "Warning fifteen minutes before, due now at five minutes, missed after",
        "Duties sit on the same board as shift and licence alerts, refreshed every thirty seconds",
        "The guard sees today's duties on their phone and marks one done with a tap",
        "Add a duty from the alerts screen in a few fields",
    ],
    [
        "No recurring duties or duty templates. Each duty is added on its own.",
        "No photo or note attached to a completed duty.",
        "No push notification when a duty comes due. The board is a screen somebody opens.",
    ],
)

product_page(
    "/clients/",
    "Client records and a read-only client portal | Patrovex",
    "Each client record holds the contact, the sites you guard for them and the shifts booked in the last fourteen days, plus a read-only portal the client can open.",
    "A client is a record, and a read-only view",
    "Patrovex keeps the client as a record the office uses, and gives the client a read-only portal for their sites alongside the report link for a single day.",
    [
        "A client record with the contact name, phone and email",
        "The sites you guard for that client, and the shifts booked on them in the last fourteen days",
        "The daily report for a client's site is a link: no account, opens on a phone, expires after thirty days, can be revoked",
        "Invoices read the same hours as the payrun, so the client's bill and the guard's pay come from one set of rows",
        "The portal is read only: shifts, patrols and invoices for the client's sites, with nothing they can change",
    ],
    [
        "No contract, rate card or service level fields on the client record.",
        "Nothing is emailed to a client from inside the app. You send the link yourself.",
    ],
)

product_page(
    "/guard-records/",
    "Guard records: licence, role and phone | Patrovex",
    "The roster record for each guard: phone, role, licence number and expiry, and whether they are active. The schedule and the alerts read the same record.",
    "The guard record the rest of the app reads",
    "A guard is not just a name on a grid. The licence decides which posts they can take, and the expiry date is the thing that quietly stops a shift.",
    [
        "Name, phone, role (supervisor or guard) and active status",
        "Licence number and expiry, with the days remaining shown against each guard",
        "A licence that has lapsed shows the days since it did; a guard with nothing on file shows not on file",
        "Guards can be deactivated from the same roster",
        "The schedule marks an expired or missing licence on the grid, and the alerts board lists every licence inside thirty and sixty days",
    ],
    [
        "No document upload. The licence is a number and a date, not a scanned card.",
        "No per-guard pay rate on the record. Pay rules are set for the company.",
        "No guard photos or emergency contacts.",
    ],
)

# ---------------------------------------------------------------- industries index
TITLE_TO_PATH = {}
for _c in CONTENT:
    TITLE_TO_PATH[(_c.get("h1") or "").strip().lower()] = _c["path"]
    TITLE_TO_PATH[(_c.get("title") or "").strip().lower()] = _c["path"]

_industry_cards = [
    ("Construction sites", "Gate shifts, after-hours patrol rounds, and a daily report to the main contractor. <a href='/industries/construction/' style='color:var(--brand);font-weight:600'>Construction sites</a>"),
    ("Residential and condos", "Concierge and patrol shifts, an incident log the property manager can read, and a report that goes out without a login. <a href='/industries/residential/' style='color:var(--brand);font-weight:600'>Residential and condos</a>"),
    ("Warehousing and logistics", "Gatehouse shifts, yard patrols, loading bay incidents, and hours that reconcile against the invoice. <a href='/industries/warehousing/' style='color:var(--brand);font-weight:600'>Warehousing and logistics</a>"),
]
_industries = [_c for _c in CONTENT if _c["path"].startswith("/industries/")]
for _c in _industries:
    _industry_cards.append((_c["h1"], _c["description"] + " <a href='%s' style='color:var(--brand);font-weight:600'>Read more</a>" % _c["path"]))

page(
    "/industries/",
    "Industries: where Patrovex can help | Patrovex",
    "Guard companies covering construction, residential buildings, warehouses, offices, garages, hotels, campuses, events, hospitals, airports, banks and plants use Patrovex.",
    "Where Patrovex can help",
    "Patrovex is built for the security company, not for one industry. These are the kinds of site where the screens we have answer the job most directly.",
    [
        {"cards": _industry_cards[:3]},
        {"h2": "Also written up", "p": "Each of these describes the same product against a different kind of site. None of them is written around a named customer."},
        {"cards": _industry_cards[3:]},
        {"kind": "band", "h2": "If your sites are not on this list", "p": "The product does not change by industry. If you run guards on shifts at fixed sites, it fits. Open the demo and compare the seeded week with your own roster.", "cta": True},
    ],
    "/industries/",
)

# ---------------------------------------------------------------- site operating guides hub
_ops = sorted([_c for _c in CONTENT if _c["path"].startswith("/operations/") and _c["path"] != "/operations/"], key=lambda c: c["h1"])
if _ops:
    _ops_cards = [(_c["h1"], _c["description"] + " <a href='%s' style='color:var(--brand);font-weight:600'>Read more</a>" % _c["path"]) for _c in _ops]
    page(
        "/operations/",
        "Site operating guides: security work by site type | Patrovex",
        "Operating guides for security teams on data centre, port, cold store, pharmaceutical, water, solar, telecom, forecourt, dealership, yard, rail, film, museum, court, marina and self-storage sites.",
        "Site operating guides",
        "Each guide covers one kind of site: what the shift actually involves, which records hold up when someone asks, and what a supervisor checks that a general checklist would miss.",
        [
            {"h2": "What these guides are", "p": [
                "They are written for the security company running the contract, not for the site owner. Each one starts from the routine a guard and a supervisor actually work at that kind of site, then shows which records make the routine visible: shifts, patrol checkpoints, incidents, handovers and the report the client reads.",
                "They stay general on purpose. Nothing here describes a specific site's layout, access systems, patrol timing or procedures, and nothing replaces the post orders, the site induction or local requirements. Where a site has its own instructions, those win.",
            ]},
            {"cards": _ops_cards},
            {"kind": "band", "h2": "The same records, whichever site you run", "p": "The product does not change by site type: a shift is a shift, a patrol is a checkpoint route, an incident is a record with a time and a name. Open the demo and compare the seeded week with one of your own sites.", "cta": True},
        ],
        "/operations/",
    )

# The guides hub is grouped by what the reader is trying to do, with jump links at
# the top. Groups are defined by route so the page keeps working when a batch adds
# pages: anything not listed falls into a final group rather than disappearing.

def guides_hub_blocks(entry):
    """Group the flat guide grid by reader task and add jump links."""
    cards = list(entry["blocks"][0].get("cards") or [])
    by_href = {}
    for c in cards:
        if isinstance(c, dict):
            href = c.get("href") or TITLE_TO_PATH.get((c.get("title") or "").strip().lower(), "")
        else:
            href = c[2] if len(c) > 2 else TITLE_TO_PATH.get((c[0] or "").strip().lower(), "")
        if href:
            by_href[href] = c
    # Any guide page that is not carded anywhere on the hub yet gets a card here, so
    # a writer's batch shows up without editing the shared hub file.
    carded_anywhere = set()
    for _block in entry.get("blocks", []):
        for _card in _block.get("cards") or []:
            if isinstance(_card, dict):
                carded_anywhere.add(_card.get("href") or TITLE_TO_PATH.get((_card.get("title") or "").strip().lower(), ""))
            elif isinstance(_card, (list, tuple)) and _card:
                carded_anywhere.add(_card[2] if len(_card) > 2 else TITLE_TO_PATH.get((_card[0] or "").strip().lower(), ""))
    carded_anywhere |= set(by_href)
    for _c in CONTENT:
        _path = _c.get("path", "")
        if _path.startswith("/resources/") and _path != "/resources/" and _path not in carded_anywhere:
            by_href[_path] = {"title": _c.get("h1") or _c.get("title") or _path,
                              "body": _c.get("description", ""), "href": _path}
    if _ops and "/operations/" not in by_href:
        by_href["/operations/"] = {"title": "Site operating guides",
                                   "body": "Seventeen kinds of site, from data centres to marinas, and the routine a guard and a supervisor work at each one.",
                                   "href": "/operations/"}
    used, out, jump = set(), [], []
    for gid, title, blurb, slugs in TASK_GROUPS:
        group = []
        for slug in slugs:
            href = "/resources/%s/" % slug
            if href in by_href and href not in used:
                group.append(by_href[href])
                used.add(href)
        if group:
            out.append({"id": gid, "h2": title, "p": blurb, "cards": group})
            jump.append((gid, title))
    declared = {}
    for _c in CONTENT:
        if _c.get("group") and _c.get("path"):
            declared.setdefault(_c["group"], set()).add(_c["path"])
    for gid, title, blurb in NEW_GROUPS:
        group = [by_href[h] for h in sorted(declared.get(gid, set())) if h in by_href and h not in used]
        if group:
            out.append({"id": gid, "h2": title, "p": blurb, "cards": group})
            jump.append((gid, title))
            for h in sorted(declared.get(gid, set())):
                if h in by_href:
                    used.add(h)
    leftover = [c for h, c in by_href.items() if h not in used and h != "/operations/"]
    if leftover:
        out.append({"id": "more", "h2": "More guides", "cards": leftover})
        jump.append(("more", "More guides"))
    if _ops and "/operations/" in by_href:
        out.append({"id": "site-guides", "h2": "Guides by site type",
                    "p": "One hub for the site operating guides: what a guard and a supervisor do at a data centre, a port, a cold store, a marina and fourteen other kinds of site.",
                    "cards": [by_href["/operations/"]]})
        jump.append(("site-guides", "Guides by site type"))
    for i, block in enumerate(entry["blocks"][1:], start=1):
        block = dict(block)
        if block.get("h2", "").startswith("Reporting, records"):
            block["id"] = "reporting"
            jump.append(("reporting", "Reporting and client administration"))
        elif block.get("h2") == "Printable forms":
            block["id"] = "forms"
            jump.append(("forms", "Printable forms"))
        out.append(block)
    return [{"jump": jump}] + out

for _c in CONTENT:
    if _c["path"] == "/operations/":
        continue
    _blocks = guides_hub_blocks(_c) if _c["path"] == "/resources/" else [b for b in _c["blocks"]]
    page(
        _c["path"], _c["title"], _c["description"], _c["h1"], _c["lede"],
        _blocks,
        "/operations/" if _c["path"].startswith("/operations/") else ("/industries/" if _c["path"].startswith("/industries/") else "/resources/"),
    )

page(
    "/industries/construction/",
    "Security for construction sites: shifts, patrols and reports | Patrovex",
    "How a security company running construction sites uses Patrovex: geofenced clock-in at the gate, after-hours patrol rounds, incidents with photos, a daily report to the contractor.",
    "Security on a construction site",
    "A construction site is a gate, a perimeter, and a lot of plant that should not move at night. The job is shifts covered and rounds walked, and a record the contractor will accept.",
    [
        {"h2": "The day on Patrovex", "bullets": [
            "The gate shift is on the week grid, with the guard's name against it",
            "The guard clocks in at the gate, inside the site geofence, so the record shows where",
            "The night patrol is a route with checkpoints: gate, compound, plant yard, rear fence",
            "Each checkpoint is scanned on the phone, and the tour shows what was walked",
            "Anything that happened goes in as an incident, with photos",
            "The main contractor gets a daily report link for their site, no login",
        ]},
        {"kind": "band", "h2": "What it does not cover", "p": "Worth knowing before you promise it to a client.", "bullets": [
            "No visitor or delivery register at the gate",
            "No plant or key sign-out log",
            "No lone worker check-in timers",
        ], "cta": True},
    ],
    "/industries/",
)

page(
    "/industries/residential/",
    "Security for residential buildings and gated communities | Patrovex",
    "How a security company running residential buildings uses Patrovex: concierge and patrol shifts, a scan history for the rounds, an incident log, and a report the property manager can read.",
    "Security in residential buildings",
    "Concierge desks, night patrols, and a property manager who wants to know what happened without reading a WhatsApp thread.",
    [
        {"h2": "The day on Patrovex", "bullets": [
            "Concierge and patrol shifts on one week grid, across every building you cover",
            "Clock in at the building, checked against its geofence",
            "The night round is a route: lobby, parkade, stairwells, roof door",
            "Scans show the round happened, and which door was missed",
            "Resident complaints and damage go in as incidents, with photos",
            "The property manager gets a daily report link for the building, no login",
        ]},
        {"kind": "band", "h2": "What it does not cover", "p": "Worth knowing before you promise it to a building.", "bullets": [
            "No resident or visitor directory",
            "No parcel logging",
            "No key or fob register",
        ], "cta": True},
    ],
    "/industries/",
)

page(
    "/industries/warehousing/",
    "Security for warehouses and logistics yards | Patrovex",
    "How a security company running warehouses and yards uses Patrovex: gatehouse shifts, yard patrols, loading bay incidents, and hours that reconcile against the invoice.",
    "Security in warehouses and yards",
    "A gatehouse, a yard, a loading bay and a shift that has to be covered at three in the morning. The record matters as much as the guard.",
    [
        {"h2": "The day on Patrovex", "bullets": [
            "Gatehouse and yard shifts on the week grid, one guard per post",
            "Clock in at the gatehouse, inside the geofence",
            "The yard round is a route: gate, trailer park, loading bays, perimeter fence",
            "Scans show which bays were checked and when",
            "Damage and after-hours movement go in as incidents, with photos",
            "Payruns and the client invoice read the same hours, so the margin is visible",
        ]},
        {"kind": "band", "h2": "What it does not cover", "p": "Worth knowing before you promise it to an operator.", "bullets": [
            "No vehicle or trailer register",
            "No weighbridge or dock scheduling",
            "No integration with a warehouse management system",
        ], "cta": True},
    ],
    "/industries/",
)

# ---------------------------------------------------------------- company pages
page(
    "/about/",
    "About Patrovex and Ratawa Technologies",
    "Patrovex is guard scheduling, attendance and patrol record software, built by Ratawa Technologies in Zirakpur, Punjab.",
    "About Patrovex",
    "Patrovex is built by Ratawa Technologies, a small software company in Zirakpur, Punjab. It exists because guard software usually gets one of three people wrong.",
    [
        {"h2": "The split we build around", "p": "A security company has three audiences and they want different things. The guard wants to know where to be and to get paid for the hours worked. The manager wants to know the shift is covered and the round was walked. The client wants to know what happened at their building, without being given another login.", "bullets": [
            "The guard gets a phone screen with today, clock in, duties and the patrol",
            "The manager gets the week, the alerts, the incidents and the money",
            "The client gets a report link that expires",
        ]},
        {"kind": "band", "h2": "How we work", "p": "We would rather show you the working product than a slide. The demo is the real application with a seeded company: guards, sites, a week of shifts, patrol routes and incidents. No password, nothing to install.", "cta": True},
        {"h2": "Where it is going", "p": "The list of what is not built yet is on the features page, in plain words. If one of those is the thing you need, tell us, and we will tell you honestly whether it is close."},
    ],
    "/about/",
)

page(
    "/contact/",
    "Contact Patrovex",
    "Email hello@ratawatechnologies.com to talk about Patrovex, or open the live demo and look around first.",
    "Contact",
    "One address, and a person reads it.",
    [
        {"h2": "Email", "p": "<a href='mailto:hello@ratawatechnologies.com' style='color:var(--brand);font-weight:600'>hello@ratawatechnologies.com</a>"},
        {"h2": "What helps in the first email", "bullets": [
            "How many guards you run, and across how many sites",
            "What you use today, a spreadsheet, a WhatsApp group, or another product",
            "The one thing that goes wrong most often",
        ]},
        {"kind": "band", "h2": "Or just look", "p": "The demo opens a seeded company with no password. Every screen on this site is live in it.", "cta": True},
    ],
    "/contact/",
)

page(
    "/book-a-demo/",
    "Book a Patrovex demo",
    "A short walkthrough of Patrovex against your own sites. Email hello@ratawatechnologies.com to set a time.",
    "Book a demo",
    "Thirty minutes, your sites, no slides. We open the product and you tell us where it does not fit.",
    [
        {"h2": "How it runs", "bullets": [
            "You send the email, we reply with two or three times",
            "We open the demo company, then set up one of your real sites in front of you",
            "You see a guard clock in, a round scanned, an incident logged and the client report",
            "You ask what it cannot do, and we answer",
        ]},
        {"h2": "Start here", "p": "<a class='btn btn-primary' href='mailto:hello@ratawatechnologies.com?subject=Patrovex%20demo'>Email for a demo</a>"},
        {"kind": "band", "h2": "Not ready to talk", "p": "That is fine. The demo is the whole product with a seeded company, and it needs no password.", "cta": True},
    ],
    "/contact/",
)

page(
    "/faq/",
    "Patrovex questions, answered plainly",
    "Straight answers about Patrovex: hardware, client logins, offline use, data export, currency, and what is not built yet.",
    "Questions, answered plainly",
    "The ones people actually ask on a first call.",
    [
        {"h2": "Do we need to buy hardware?", "p": "No. Guards use the phone they already carry. A patrol checkpoint is a short code printed on a label, stuck where the checkpoint is. A cheap label printer is enough, and a plain printed sheet works too."},
        {"h2": "Does a client need an account?", "p": "No. A client gets a link to a daily report for their site. It opens in a browser, prints to PDF, expires after thirty days, and can be revoked. Revoking closes the report page; photo links already handed out can keep working until they expire."},
        {"h2": "Can one login run two companies?", "p": "Yes. A login can belong to more than one company and switch between them, which suits a group with two operating companies."},
        {"h2": "What happens to our data if we leave?", "p": "It is your data. Ask and we will pull it out for you: guards, sites, shifts, attendance, incidents and patrol history, in files you can open elsewhere. It is a manual export today, not a button in the app."},
        {"h2": "Does it work offline?", "p": "No. The guard's phone needs a signal to clock in or scan a checkpoint. If your sites have no coverage, say so early, because this matters."},
        {"h2": "Which currency?", "p": "One currency per company, set once. The demo uses Canadian dollars. Nothing is converted and no payment is taken anywhere in the product."},
        {"h2": "Is there an app in the store?", "p": "Not yet. It runs in the phone browser, which means nothing to install and updates the moment we ship. A store app is a later decision."},
        {"h2": "What is not built?", "p": "Chat, visitor management, lone worker monitoring, alarm response, and NFC tags. The features page lists them so nobody is surprised in a demo."},
    ],
    "/about/",
)

page(
    "/privacy/",
    "Privacy at Patrovex",
    "What this website collects, what the demo does, how company data is separated, and who can open a client report link.",
    "Privacy",
    "Short, and specific about the three different things that hold data.",
    [
        {"h2": "This website", "p": "The marketing site is a set of static pages with no tracking script and no analytics. We add nothing that follows you between sites, and there is no cookie banner because there is nothing to consent to."},
        {"h2": "The demo company", "p": "The demo is shared. Anyone who opens it lands in the same seeded company, and anything typed there, a clock-in, an incident, an edit to a guard, is visible to the next person who opens it. Do not put real guard names, real site addresses or real incidents into the demo."},
        {"h2": "A real company's data", "p": "Every row in the database carries the company it belongs to, and the database refuses to return one company's rows to another company's login. A manager only sees the companies they belong to. Incident photos sit in a private store, one folder per company, and a login from another company cannot read them or write into them."},
        {"h2": "Client report links", "p": "A daily client report is deliberately public. The link carries a long random token, needs no login, and shows one site for one day. It expires after thirty days and can be revoked at any time; revoking closes the report page, though photo links already handed out can keep working until they expire. Treat it like a document you are handing over: anyone who has the link can open it."},
        {"h2": "Asking us to remove something", "p": "Email <a href='mailto:hello@ratawatechnologies.com' style='color:var(--brand);font-weight:600'>hello@ratawatechnologies.com</a> and say what to remove. If it is a demo record, we delete it and confirm."},
        {"kind": "band", "h2": "If you become a customer", "p": "The terms that cover your company's data come with your contract, not from this page. If you need a data processing agreement or a security questionnaire answered before you sign, ask, and we will answer in writing.", "cta": True},
    ],
    "/about/",
)

# ---------------------------------------------------------------- printable forms
page(
    "/resources/forms/",
    "Printable guard forms: incident report, shift handover, patrol log | Patrovex",
    "Three blank A4 forms a security company can print and use today: a security incident report, a shift handover sheet and a patrol activity log. Free to download, no email needed.",
    "Printable forms for the paper part of the job",
    "Not every post runs everything on a phone. These three blank forms cover the records a guard still writes by hand. They sit alongside the guides: the guides explain the workflow, the forms are the page you fill in.",
    [
        {"h2": "What these are, and what they are not", "p": [
            "Each one is a single A4 page, blank, with the fields a security company normally keeps on paper. Print them, fill them in by hand, file them however your site already files paperwork.",
            "A paper form is not the app. Nothing on these pages is captured automatically: the times, the dates and the signatures are written by hand, there is no timestamp a system records, no photo attached to a record, nothing synced and no access control over who reads a completed form. If you need a record that a client can check from a link, that is the app, not the form.",
            "Adapt the wording to your site, your contract and your local requirements. These are operational templates, not legal advice.",
        ]},
        {"h2": "Security incident report", "p": [
            "One page for what happened, in order, with times, who was involved, what was done, who was notified and where any evidence is held. There is a matching guide on what to record and what to leave out: <a href='/resources/writing-incident-reports/' style='color:var(--brand);font-weight:600'>Writing an incident report a client can use</a>.",
            "<a href='/downloads/incident-report-template.pdf' style='color:var(--brand);font-weight:600'>Download the incident report form (PDF)</a> or <a href='/downloads/incident-report-template.html' style='color:var(--brand);font-weight:600'>open the HTML version</a> to print from a browser.",
        ]},
        {"h2": "Shift handover sheet", "p": [
            "One page to complete at the end of a shift: post status, what happened, what is still open for the incoming guard, keys and equipment handed over, and instructions from the site manager or client, with both signatures.",
            "<a href='/downloads/shift-handover-sheet.pdf' style='color:var(--brand);font-weight:600'>Download the shift handover sheet (PDF)</a> or <a href='/downloads/shift-handover-sheet.html' style='color:var(--brand);font-weight:600'>open the HTML version</a>.",
        ]},
        {"h2": "Patrol activity log", "p": [
            "One page for a paper round: a row per checkpoint with the time written in, then a second table for anything found, the action taken and who it went to. For the phone version of the same job, read <a href='/resources/proving-a-patrol-happened/' style='color:var(--brand);font-weight:600'>Showing a patrol happened</a>.",
            "<a href='/downloads/patrol-activity-log.pdf' style='color:var(--brand);font-weight:600'>Download the patrol activity log (PDF)</a> or <a href='/downloads/patrol-activity-log.html' style='color:var(--brand);font-weight:600'>open the HTML version</a>.",
        ]},
        {"kind": "band", "h2": "Want the record without the paperwork", "p": "The working demo shows the same three jobs inside the app: an incident logged with photos, a tour recorded checkpoint by checkpoint, and a shift that a manager can see on one board. No password and no sign-up.", "cta": True},
    ],
    "/resources/",
)

# ---------------------------------------------------------------- hand-written pages
import re
import shutil
for rel in ["index.html", "features/index.html", "pricing/index.html"]:
    src_fp = os.path.join(SRC, rel)
    if not os.path.exists(src_fp):
        continue
    fp = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    shutil.copyfile(src_fp, fp)
    src = open(fp).read()
    src = re.sub(r"<header class=\"site\">.*?</header>", header("/features/" if rel.startswith("features") else "/pricing/" if rel.startswith("pricing") else "/"), src, flags=re.S)
    src = re.sub(r"<footer class=\"site\">.*?</footer>", footer(), src, flags=re.S)
    open(fp, "w").write(src)

# ---------------------------------------------------------------- utility, trust and navigation pages
# Security, cookies, help, authors, demo guide, accessibility, the HTML sitemap
# and the 404 page live in utility_pages.py. It runs after every other page so
# the sitemap can list the whole build.
utility_pages.build(page, OUT, header, footer, DEMO)

# ---------------------------------------------------------------- sitemap and robots
urls = []
for dirpath, dirnames, filenames in os.walk(OUT):
    if "index.html" in filenames:
        rel = os.path.relpath(dirpath, OUT)
        path = "/" if rel == "." else "/" + rel.replace(os.sep, "/") + "/"
        urls.append(path)
urls.sort()
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in urls:
    sm.append("  <url><loc>%s%s</loc></url>" % (SITE, u))
sm.append("</urlset>")
open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(sm) + "\n")
if PREVIEW_NOINDEX:
    # Preview build: pages carry a noindex meta, so robots.txt must NOT disallow
    # crawling, or a crawler could never fetch a page and see the noindex. No
    # sitemap line either, since these URLs are not meant to be advertised.
    open(os.path.join(OUT, "robots.txt"), "w").write("User-agent: *\nAllow: /\n")
else:
    open(os.path.join(OUT, "robots.txt"), "w").write(
        "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % SITE)

shutil.copyfile(os.path.join(ROOT, "styles.css"), os.path.join(OUT, "styles.css"))

# Printable downloads live in static/ and are copied in as-is.
STATIC = os.path.join(ROOT, "static")
if os.path.isdir(STATIC):
    shutil.copytree(STATIC, OUT, dirs_exist_ok=True)
# Preview builds must not leave any page without the noindex meta: the hand-written
# pages in src/ and the printable downloads are copied in, not built by page().
if PREVIEW_NOINDEX:
    stamped = 0
    for dirpath, _dirnames, filenames in os.walk(OUT):
        for name in filenames:
            if not name.endswith(".html"):
                continue
            fp = os.path.join(dirpath, name)
            doc = open(fp, encoding="utf-8").read()
            if 'name="robots"' in doc or "</head>" not in doc:
                continue
            open(fp, "w", encoding="utf-8").write(doc.replace("</head>", ROBOTS_META + "</head>", 1))
            stamped += 1
    print("preview noindex stamped on %d copied pages" % stamped)

print("generated %d pages into dist" % len(urls))

