"""Utility, trust and navigation pages for the Patrovex marketing site.

Kept out of build.py so page-coverage work can land on its own branch without
touching the product and industry copy. build.py imports this module at the
end of its run and calls build().

Rule for everything in this file: a claim is written only if it is true of the
product or of this site as built. Pages that would need a legal or commercial
decision (terms, refunds, service levels, a referral programme, a free trial)
are deliberately not written here; they are reported as gaps instead.
"""
import os
import re

EMAIL = "hello@ratawatechnologies.com"
EMAIL_LINK = "<a href='mailto:%s' style='color:var(--brand);font-weight:600'>%s</a>" % (EMAIL, EMAIL)

# Footer column, added by build.py's footer().
TRUST_LINKS = [
    ("/security/", "Security"),
    ("/demo-guide/", "Demo guide"),
    ("/help/", "Help"),
    ("/accessibility/", "Accessibility"),
    ("/cookies/", "Cookies"),
    ("/authors/", "Who writes this"),
    ("/sitemap/", "Sitemap"),
]

# Grouping used by the HTML sitemap page, in reading order.
SITEMAP_GROUPS = [
    ("Start here", [("/", "Home"), ("/features/", "Features"), ("/pricing/", "Pricing"),
                    ("/book-a-demo/", "Book a demo")]),
    ("Product", [
        ("/scheduling/", "Scheduling"),
        ("/attendance/", "Attendance and clock in"),
        ("/alerts/", "Alerts"),
        ("/patrols/", "Patrols"),
        ("/incident-reports/", "Incident reports"),
        ("/client-reports/", "Client reports"),
        ("/payroll-and-invoices/", "Payroll and invoices"),
        ("/guard-app/", "The guard app"),
    ]),
    ("Industries", [
        ("/industries/", "All industries"),
        ("/industries/construction/", "Construction sites"),
        ("/industries/residential/", "Residential and condos"),
        ("/industries/warehousing/", "Warehousing and logistics"),
        ("/industries/office-buildings/", "Office buildings"),
        ("/industries/parking-garages/", "Parking garages"),
        ("/industries/hotels/", "Hotels"),
        ("/industries/campuses/", "Campuses"),
        ("/industries/event-venues/", "Event venues"),
        ("/industries/mobile-patrol-services/", "Mobile patrol services"),
        ("/industries/retail-sites/", "Retail sites"),
        ("/industries/worship-venues/", "Worship venues"),
    ]),
    ("Company", [
        ("/about/", "About"),
        ("/contact/", "Contact"),
        ("/faq/", "FAQ"),
    ]),
    ("Trust and housekeeping", [
        ("/security/", "Security and data"),
        ("/privacy/", "Privacy"),
        ("/cookies/", "Cookies"),
        ("/accessibility/", "Accessibility"),
        ("/authors/", "Who writes this site"),
        ("/help/", "Help and support"),
        ("/demo-guide/", "How to use the demo"),
        ("/sitemap/", "Sitemap"),
    ]),
]


def _bullets(items):
    return "<ul class='ticks' style='margin-top:14px;max-width:760px'>%s</ul>" % "".join(
        "<li>%s</li>" % i for i in items)


def build(page, out_dir, header, footer, demo):
    # ------------------------------------------------------------------ security
    page(
        "/security/",
        "What Patrovex stores, and what we have not verified | Patrovex",
        "The records a security company puts into Patrovex, how the product is built to keep one company's data away from another's, the limits of a client report link, and the checks nobody has done yet.",
        "What Patrovex stores, and what we have not checked",
        "This page describes the records a company puts into Patrovex, how the product is built to keep one company's data away from another's, and the parts nobody outside the company has tested. It is a description, not an audit.",
        [
            {"h2": "What a company puts in", "bullets": [
                "Guards, sites and the week's shifts, with licences against each guard",
                "Clock in and clock out, with the position checked against the site geofence, and the distance shown when a clock-in is refused",
                "Patrol scans, with the time of each scan against the checkpoint",
                "Incidents, including photos, and the action taken",
                "Payruns and client invoices built from the same attendance",
                "Client report links, one site and one day each",
            ]},
            {"h2": "How the product is built to keep companies apart", "p": "Every record belongs to a company, a login is shown the company it belongs to, and incident photos are kept per company. That is how the product is built. Nobody outside Ratawa Technologies has tested it, and this page is not a certification of it."},
            {"h2": "A client report link, and where it stops", "p": "A daily client report is a link carrying a random token. No login, one site, one day, expiring after thirty days, and revocable. Revoking it stops the link from opening again. It does not reach a copy somebody already opened, a report already saved as a PDF, or a photo already loaded on their device, and the photo links handed out with that report can keep working until they expire. Revoking closes the report page; it does not recall the images. Treat a report as a document you have handed over, because that is what it is."},
            {"kind": "band", "h2": "What we do not claim", "p": "The short list, so nobody reads more into this page than it says.", "bullets": [
                "No security certification. We hold no SOC 2 or ISO 27001 report, and we will not imply one.",
                "No penetration test report to hand over.",
                "No independent test of the separation between companies described above.",
                "No uptime figure published on this site. If your contract carries a service level, the contract is what counts, not this page.",
                "No data processing agreement published here.",
            ]},
            {"h2": "Where the rest belongs", "p": "This page is everything we publish about security today. Anything beyond it, including what a contract promises, belongs in the contract rather than on a marketing page.", "cta": True},
        ],
        "/security/",
    )

    # ------------------------------------------------------------------ cookies
    page(
        "/cookies/",
        "Cookies and tracking on this site | Patrovex",
        "This site sets no cookies and runs no analytics, advertising tag or third-party script. Here is what it does load, and what the demo app is separate from.",
        "There are no cookies on this site",
        "This page is short because there is nothing to consent to.",
        [
            {"h2": "What these pages load", "p": "Plain HTML, one stylesheet, and nothing else. No font from another domain, no image, no analytics service, no advertising tag, no third-party script, no embedded video. Nothing sets a cookie and nothing follows you to another site. There is no cookie banner here because there is nothing to ask you about."},
            {"h2": "What we do not do", "bullets": [
                "No analytics or heatmap script",
                "No advertising or retargeting pixel",
                "No social embed that loads a script from another company",
                "No A/B testing or session recording",
            ]},
            {"h2": "The demo is a separate application", "p": "The <a href='%s' style='color:var(--brand);font-weight:600'>demo</a> is the product itself, not part of these pages. This page does not describe what the demo app stores in your browser; the demo's own screens are where that belongs." % demo},
            {"kind": "band", "h2": "If that changes", "p": "If we ever add analytics or a cookie, this page changes before the script goes in, and the change is described in plain words rather than in a table of vendor names.", "cta": True},
        ],
        "/about/",
    )

    # ------------------------------------------------------------------ help
    page(
        "/help/",
        "Help and support | Patrovex",
        "One inbox read by a person, the pages that answer most questions first, and what we do not have yet: no phone line, no ticket portal, no published reply time.",
        "Getting help",
        "One address, read by a person. Three pages here answer most questions before you write to it.",
        [
            {"h2": "Look here first", "bullets": [
                "The <a href='/faq/' style='color:var(--brand);font-weight:600'>FAQ</a> covers hardware, client logins, offline use, data export and currency",
                "The <a href='/demo-guide/' style='color:var(--brand);font-weight:600'>demo guide</a> walks the product in five minutes with no password",
                "The <a href='/resources/forms/' style='color:var(--brand);font-weight:600'>forms</a> are the incident report, shift handover and patrol log as printable pages",
            ]},
            {"h2": "Email", "p": "%s. Say what you were doing, what you expected and what happened instead. A screenshot of the screen is worth more than a paragraph about it." % EMAIL_LINK},
            {"h2": "If the product is not responding", "p": "Email the same address and say so in the subject. There is no public status page yet, so the inbox is also how you find out whether it is you or us."},
            {"kind": "band", "h2": "What we do not have yet", "p": "Worth knowing before you rely on it.", "bullets": [
                "No phone line and no live chat.",
                "No ticket portal, so every reply comes by email.",
                "No published reply time. We would rather not print a number we cannot keep.",
            ], "cta": True},
        ],
        "/contact/",
    )

    # ------------------------------------------------------------------ authors
    page(
        "/authors/",
        "Who writes the Patrovex site | Patrovex",
        "The Patrovex site and product are written and built by Ratawa Technologies in Zirakpur, Punjab. How the pages are written, and what you will not find on them.",
        "Who writes this site",
        "Patrovex is built and written by Ratawa Technologies, in Zirakpur, Punjab, India.",
        [
            {"h2": "The company", "p": "Ratawa Technologies builds AI agents and workflow automation, and Patrovex is its guard management product. The company works from Zirakpur, Punjab, and answers mail at %s." % EMAIL_LINK},
            {"h2": "How the pages are written", "p": "Every product claim on this site is written from the working application, not from a roadmap. Where a thing is not built, the page says so and the <a href='/features/' style='color:var(--brand);font-weight:600'>features page</a> keeps the whole list in one place."},
            {"h2": "What you will not find here", "bullets": [
                "No customer stories or client logos, because none are published yet.",
                "No awards, certifications or analyst mentions.",
                "No stock photography of guards in a lobby. There is no photography on this site at all.",
                "No review scores. If reviews exist later, they will be linked to where they are published.",
            ]},
            {"kind": "band", "h2": "If a page here is wrong", "p": "Say which page and what is wrong at %s. A stale date or a number that no longer holds is worth telling us about; we would rather correct it than leave a claim we cannot stand behind." % EMAIL_LINK, "cta": True},
        ],
        "/about/",
    )

    # ------------------------------------------------------------------ demo guide
    page(
        "/demo-guide/",
        "How to use the Patrovex demo | Patrovex",
        "The demo is the real application with a seeded security company: guards, sites, a week of shifts, patrol routes and incidents. What to look at first, and the two things to know.",
        "Five minutes in the demo",
        "The demo is the working application with a seeded security company. No password, nothing to install, and nothing to sign up for.",
        [
            {"h2": "What you land in", "bullets": [
                "A seeded company with guards and sites, and the week's shifts on the grid",
                "A week of shifts on the grid, with the week before and the week after",
                "Patrol routes with a code for each checkpoint",
                "Duties for the day, and incidents already logged against the week",
            ]},
            {"h2": "Look at this, in this order", "bullets": [
                "The week grid: shifts down the side, days across the top, and who is on at a glance",
                "One shift, opened: the guard, the site, the hours, and the licence on the guard's record",
                "The alerts board: licences close to expiry, shifts nobody clocked in for, duties due",
                "The guard's screen: today's shift, the site, the clock in button and the patrol tags to scan",
                "A patrol tour: the checkpoints, the scans recorded against them, and the ones that were missed",
                "An incident: what was logged, the action taken, and the photos attached to it",
                "A client report for one site and one day, opened as the client sees it, with no login",
                "A payrun built from that week's attendance, and the client invoice made from the same hours",
            ]},
            {"h2": "Nothing here asks you to change a record", "p": "The demo company is shared, so this page only walks you through reading it. Every screen above opens on records that are already there. If you want to watch a change happen, a shift dragged, a clock-in refused, a payrun built, the demo call does that on a company set up for you, and the isolated demo build is where write examples belong."},
            {"kind": "band", "h2": "Two things to know", "bullets": [
                "It is shared and public. Everyone who opens the demo lands in the same company and sees the same records, so do not type a real guard's name, a real site address, a real incident or anything a client would not want a stranger to read.",
                "No payment is taken anywhere in the product, and nothing is emailed to a client from inside it. You send the client report link yourself.",
            ], "cta": True},
            {"h2": "When you want it on your own sites", "p": "The <a href='/book-a-demo/' style='color:var(--brand);font-weight:600'>demo call</a> is thirty minutes: we open the product, set up one of your sites in front of you, and you ask what it cannot do."},
        ],
        "/about/",
    )

    # ------------------------------------------------------------------ accessibility
    page(
        "/accessibility/",
        "Accessibility on this site | Patrovex",
        "What these pages are built with, what we have not checked, and how to tell us about a page that does not work for you.",
        "Accessibility",
        "What these pages are built with, and what we have not checked yet.",
        [
            {"h2": "How the pages are built", "bullets": [
                "Plain HTML and one stylesheet. There is no JavaScript on this site.",
                "Text only: no images, no video, no carousel, nothing that moves on its own",
                "One h1 per page, headings in order, and a language on the html element",
                "The phone menu is a native disclosure, so it opens with a keyboard and without a script",
                "Links are real links with the destination in the text, and the browser's own focus ring is left alone",
                "Dark grey on white at sixteen pixels, and the layout folds to a single column on a phone",
            ]},
            {"kind": "band", "h2": "What we have not done", "bullets": [
                "No formal WCAG audit, and no conformance claim, AA or otherwise",
                "No end-to-end test with a screen reader",
                "The demo is a separate application and is not covered by this page",
            ], "cta": True},
            {"h2": "Tell us", "p": "If a page here is hard to use, email %s with the page and the browser or assistive technology you were using. We will fix what we can and say what we cannot." % EMAIL_LINK},
        ],
        "/about/",
    )

    # ------------------------------------------------------------------ html sitemap
    built = set()
    for dirpath, dirnames, filenames in os.walk(out_dir):
        if "index.html" in filenames:
            rel = os.path.relpath(dirpath, out_dir)
            built.add("/" if rel == "." else "/" + rel.replace(os.sep, "/") + "/")

    listed = set()
    blocks = []
    for title, items in SITEMAP_GROUPS:
        links = [(h, l) for h, l in items if h in built]
        for h, _ in links:
            listed.add(h)
        if links:
            blocks.append({"h2": title, "bullets": [
                "<a href='%s' style='color:var(--brand);font-weight:600'>%s</a>" % (h, l) for h, l in links
            ]})

    # Anything published but not yet named above, so the list cannot go stale.
    guides = sorted(p for p in built if p.startswith("/resources/") and p != "/resources/" and p not in listed)
    if "/resources/" in built:
        guides.insert(0, "/resources/")
    if guides:
        labels = {}
        for p in guides:
            fp = os.path.join(out_dir, p.strip("/"), "index.html")
            try:
                doc = open(fp).read()
                m = re.search(r"<h1>(.*?)</h1>", doc, re.S)
                labels[p] = re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else p
            except OSError:
                labels[p] = p
            listed.add(p)
        blocks.append({"h2": "Guides", "bullets": [
            "<a href='%s' style='color:var(--brand);font-weight:600'>%s</a>" % (p, labels[p]) for p in guides
        ]})

    leftovers = sorted(built - listed - {"/sitemap/"})
    if leftovers:
        blocks.append({"h2": "Also on this site", "bullets": [
            "<a href='%s' style='color:var(--brand);font-weight:600'>%s</a>" % (p, p) for p in leftovers
        ]})

    page(
        "/sitemap/",
        "Sitemap: every page on the Patrovex site",
        "Every page on the Patrovex site in one list, generated from the build so nothing published is missing from it.",
        "Every page on this site",
        "This list is generated from the built pages, so nothing published here is missing from it.",
        blocks,
        "/about/",
    )

    # ------------------------------------------------------------------ 404
    body = """<div class="hero" style="padding:64px 0 32px"><div class="wrap">
<h1>That page is not here</h1>
<p class="lede">The link may be old, or the address may have a typo in it. Everything published on this site is on the sitemap.</p>
<p style="margin-top:22px"><a class="btn btn-primary" href="/sitemap/">See every page</a> <a class="btn" href="/">Go to the home page</a></p>
</div></div>
<section class="tight"><div class="wrap">
<h2>The three people usually want</h2>
<div class="grid g3" style="margin-top:20px">
<div class="card"><h3><a href='/features/' style='color:var(--brand)'>What it does</a></h3><p class="muted">The whole product, written from the working app, with the gaps listed at the bottom.</p></div>
<div class="card"><h3><a href='/pricing/' style='color:var(--brand)'>What it costs</a></h3><p class="muted">One price per active guard, per month, every feature included.</p></div>
<div class="card"><h3><a href='/contact/' style='color:var(--brand)'>Talk to a person</a></h3><p class="muted">One address, read by a person: hello@ratawatechnologies.com</p></div>
</div>
</div></section>"""
    doc = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found | Patrovex</title>
<meta name="description" content="That page is not on the Patrovex site. Every published page is listed on the sitemap.">
<meta name="robots" content="noindex">
<link rel="stylesheet" href="/styles.css">
</head>
<body>
%s
%s
%s
</body>
</html>
""" % (header("/"), body, footer())
    with open(os.path.join(out_dir, "404.html"), "w") as f:
        f.write(doc)
