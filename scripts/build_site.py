#!/usr/bin/env python3
"""Generate the static Pinal County Attorney's Office site."""

from __future__ import annotations

import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POSTS_JSON = ROOT / "scripts" / "data" / "posts.json"

JOBS_URL = (
    "https://www.governmentjobs.com/careers/pinalcounty"
    "?department%5B0%5D=County%20Attorney&sort=PositionTitle%7CAscending"
)
STATS_URL = (
    "https://app.powerbigov.us/view?r=eyJrIjoiYjdiMzYyMjQtNDM3NS00OWMzLTk4YjctNWEwYTRkYWI5YTczIiwidCI6ImNkMmUzMDI1LTIyN2ItNDQ1Yy04ZmU4LWQxYzU3NTI4NzMzNyJ9"
)

NAV = [
    ("Home", "index.html", False),
    ("The Office", "about-the-office.html", False),
    ("County Attorney", "about-brad-miller.html", False),
    ("Victim Services", "victim-services.html", False),
    ("Press Releases", "press-releases.html", False),
    ("In The News", "in-the-news.html", False),
    ("Contact", "contact.html", False),
]

MORE_NAV = [
    ("Organizational Chart", "org-chart.html", False),
    ("Gallery", "gallery.html", False),
    ("Criminal Statistics", "criminal-statistics.html", False),
    ("Job Opportunities", JOBS_URL, True),
]

NEWS = [
    ("Pinal County attorney to resume work with ICE as legal fight moves north to Maricopa County", "KJZZ Phoenix", "February 20, 2026", "https://www.kjzz.org/politics/2026-02-20/pinal-county-attorney-to-resume-work-with-ice-as-legal-fight-moves-north-to-maricopa-county"),
    ("Man accused of kidnapping ex-girlfriend and shooting her dog: PCAO", "Fox 10 Phoenix", "August 5, 2025", "https://www.fox10phoenix.com/news/man-accused-kidnapping-ex-girlfriend-shooting-her-dog-pcao"),
    ("‘Snowbird burglar’ who ‘terrorized seniors’ in Maricopa sentenced to 25 years", "In Maricopa", "June 30, 2025", "https://www.inmaricopa.com/snowbird-burglar-who-terrorized-seniors-in-maricopa-sentenced-to-25-years/"),
    ("Driver pleads guilty to killing pregnant woman on US 60 before Christmas Day", "12 News", "June 18, 2025", "https://www.12news.com/article/news/local/arizona/driver-pleads-guilty-to-killing-pregnant-woman-us-60-before-christmas-day/75-4522c747-4313-4f9f-930f-2e4d0f9fa2f4"),
    ("Driver pleads guilty in DUI crash that killed pregnant woman; Miller calls it ‘senseless tragedy", "AZ Family", "June 18, 2025", "https://www.azfamily.com/2025/06/18/arizona-man-pleads-guilty-dui-crash-that-killed-woman-her-unborn-child/"),
    ("Apache Junction officer dies; Miller vows ‘full force of the law’ against suspect", "AZ Family", "June 8, 2025", "https://www.azfamily.com/2025/06/08/apache-junction-police-officer-dies-after-being-shot-face/"),
    ("We are a family’: Miller talks impact as Apache Junction officer fights for life after shooting", "12 News", "June 6, 2025", "https://www.12news.com/article/news/local/valley/pinal-county-attorney-talks-impact-as-beloved-officer-fights-for-his-life-after-being-shot-in-the-line-of-duty/75-2ad44b5a-5a8e-4df1-b419-9fc2b9b36012"),
    ("Amid ‘Operation May’ drug busts, MPD seizes fentanyl, meth and heroin for sale", "IN Maricopa", "May 30, 2025", "https://www.inmaricopa.com/amid-operation-may-drug-busts-mpd-seizes-fentanyl-meth-and-heroin-for-sale/"),
    ("County earns first-in-the-nation Trauma-Informed Certification through PCAO-led collaboration", "Pinal.Gov", "May 28, 2025", "https://www.pinal.gov/CivicAlerts.aspx?AID=1808"),
    ("APAAC honors two PCAO paralegals; Miller applauds award-winning staff", "Pinal.Gov", "May 27, 2025", "https://www.pinal.gov/CivicAlerts.aspx?AID=1778"),
    ("Killer of Casa Grande teens gets two natural-life sentences", "AZ Family", "May 16, 2025", "https://www.kold.com/2025/05/16/man-sentenced-life-prison-brutal-murders-2-casa-grande-teens/"),
    ("New state law takes aim at child sex predators in Arizona", "ABC15", "May 13, 2025", "https://www.abc15.com/news/state/new-state-law-takes-aim-at-child-sex-predators-in-arizona"),
    ("New Arizona law mandates incarceration for luring undercover officers posing as children", "KTAR", "May 14, 2025", "https://ktar.com/arizona-politics-news/sexual-exploitation-new-law/5705317/"),
    ("State leaders & Miller tout SB 1585—new law stiffens penalties for child-sex predators", "AZ Family", "May 13, 2025", "https://www.azfamily.com/2025/05/13/leaders-detail-new-arizona-law-that-cracks-down-child-sex-predators/"),
    ("Man convicted of murdering two Casa Grande teen girls", "KOLD", "April 25, 2025", "https://www.kold.com/2025/04/25/man-convicted-brutal-murders-2-teen-girls-casa-grande/"),
    ("19-year-old sentenced to prison for driving 100 mph on I-10, causing deadly crash", "12News", "April 22, 2025", "https://www.12news.com/article/news/local/arizona/19-year-old-sentenced-prison-for-driving-100-mph-i-10-causing-deadly-crash-pinal-county-arizona/75-fd12bf41-390c-402a-8976-d28067257489"),
    ("Miller highlights victims’ rights during Queen Creek proclamation ceremony", "Citizen Portal", "April 17, 2025", "https://citizenportal.ai/articles/3038337/Queen-Creek/Maricopa-County/Arizona/Pinal-County-Attorney-Brad-Miller-highlights-victim-rights-during-proclamation-ceremony"),
    ("Shooter who wounded deputy during 2021 pursuit gets 17-year sentence, Miller announces", "AZ Family", "April 4, 2025", "https://www.azfamily.com/2025/04/05/man-sentenced-high-speed-pursuit-shooting-pinal-county-deputy-2021/"),
    ("Miller pushes for even tougher penalties on online predators in San Tan Valley op-ed", "SanTanValley", "March 30, 2025", "https://santanvalley.com/news/pinal-county-news/pinal-county-attorney-brad-miller-pushes-for-tougher-penalties-on-online-predators"),
    ("14 men arrested in undercover child-sexual-exploitation sting announced by Miller and task-force partners", "12 News", "March 20, 2025", "https://www.12news.com/article/news/crime/14-arrested-in-pinal-county-in-child-sexual-exploitation-sting/75-0cc6a1cf-84b3-43be-8298-9fc2ed1f515e"),
    ("Pinal County Attorney’s Office launches Special Victims Unit to fight child-sex trafficking", "Copper Area", "March 15, 2025", "https://copperarea.com/pinal-county-attorneys-office-launches-special-victims-unit-to-prosecute-child-sex-trafficking/"),
    ("Experts weigh odds of prosecuting 200 suspects nabbed in Valley child-predator stings; Miller backs tougher sentences", "AZ Family", "February 21, 2025", "https://www.azfamily.com/2025/02/21/experts-share-likelihood-200-sex-crime-operation-cases-being-prosecuted/"),
    ("Jury convicts man who led 2021 high-speed chase and shot at Pinal deputy", "AZ Family", "February 13, 2025", "https://www.azfamily.com/2025/02/13/man-convicted-2021-high-speed-chase-shooting-pinal-county-deputy/"),
    ("2 teens charged as adults in Maricopa robbery-murder, Miller says ‘no more slaps on the wrist", "AZ Family", "January 10, 2025", "https://www.azfamily.com/2025/01/10/2-teens-charged-adults-robbery-murder-teenager-maricopa/"),
    ("Brad Miller sworn in as new Pinal County Attorney", "The SB Insider", "December 27, 2024", "https://sbinsider.org/brad-miller-sworn-in-as-new-county-attorney/"),
]

RESOURCES = [
    ("Pinal County Adult Probation", "https://www.pinalcourtsaz.gov/159/Adult-Probation"),
    ("Pinal County Clerk of the Superior Court", "https://www.coscpinalcountyaz.gov/"),
    ("Pinal County Juvenile Probation", "https://www.pinalcourtsaz.gov/204/Juvenile-Court-Services"),
    ("Pinal County Sheriff's Office", "https://www.pinal.gov/772/Sheriff"),
    ("AZ Attorney General Office of Victim Services", "https://azag.gov/criminal/victim-services"),
    ("AZ Coalition for Victim Services", "http://www.azcvs.net/"),
    ("Arizona Department of Corrections", "https://corrections.az.gov/victim-services"),
    ("Arizona Department of Juvenile Corrections", "https://adjc.az.gov/public-resources/victims-rights-unit"),
    ("AZ Dept of Public Safety Crime Victim Services Unit", "https://www.azdps.gov/services/enforcement/crime-victims"),
    ("Az Homicide Survivors, Inc. Board of Executive Clemency", "https://boec.az.gov/"),
    ("Arizona Protective Order Initiation and Notification Tool", "https://azpoint.azcourts.gov/"),
    ("Office for Victims of Crime", "https://www.ovc.gov/"),
    ("National Association of Crime Victim Compensation Boards", "https://www.nsvrc.org/organizations/166"),
    ("The National Center for Victims of Crime", "https://www.nsvrc.org/organizations/62"),
]

VICTIM_CARDS = [
    ("Advocate Role", "Victim Advocates are trained professionals that assist and support victims of crime.", "Learn More", "https://www.pinal.gov/1686/Advocate-Role"),
    ("Victim Rights at Court", "Cases that have charges approved, fall into one of two categories - felony or misdemeanor cases.", "Learn More", "https://www.pinal.gov/1689/Victim-Rights-at-Court"),
    ("Explanation of Court Hearings", "Adult criminal justice service and juvenile court system.", "Learn More", "https://www.pinal.gov/1690/Explanation-of-Court-Hearings"),
    ("Restitution", "Restitution is paid to a victim after an economic loss incurred.", "Learn More", "https://www.pinal.gov/1683/Restitution"),
    ("Victim Compensation Program", "A reimbursement basis program that is on-going until the victim no longer needs financial assistance.", "Learn More", "https://www.pinal.gov/1710/Crime-Victim-Compensation-Program"),
    ("Forms & Surveys", "Find downloadable forms such as victim impact statements, surveys, and other documents.", "Download Forms", "https://www.pinal.gov/1691/Forms-and-Surveys"),
    ("Victim Services FAQs", "Answers to common victim service questions and concerns.", "View FAQs", "https://www.pinal.gov/1708/Victim-Services-FAQs"),
    ("Investigations & Seizures of Property", "When an incident happens and law enforcement becomes involved they document it and potentially investigate.", "Learn More", "https://www.pinal.gov/1688/Investigations-Seizure-of-Property"),
]

GALLERY = [
    ("Brad-Attorney-1.jpg", "Brad Miller speaking at a town hall"),
    ("Brad-Attorney-3.jpg", "Brad Miller being interviewed by local news station"),
    ("Brad-Attorney-2.jpg", "Brad Miller at speaking at town hall meeting"),
    ("Brad-miller-presneting.jpg", "Brad Miller presenting to an audience outdoors"),
    ("Brad-5.jpg", "Brad Miller interacting with the community"),
    ("Brad-3.jpg", "Brad Miller speaking outdoors with a USMC flag in the background"),
    ("Brad-Miller-Rally.jpg", "Brad Miller giving a speech outside of the Pinal County Attorney's Office"),
    ("Pinal-County-Office.jpg", "Pinal County Administrative Complex"),
    ("Brad-2.jpg", "Brad Miller interacting with the community"),
    ("Brad-4.jpg", "Brad Miller - United States Marine Corps since 2010"),
    ("G18A0447.jpg", "Pinal County Attorney Brad Miller with Colleagues"),
    ("featured-image-brad-miller.jpg", "Brad Miller giving a speech with logo slightly showing"),
]

HOME_RELEASES = [
    "pinal-county-attorney-announces-charges-against-man-accused-of-kidnapping-ex-girlfriend-and-fatally-shooting-her-dog",
    "pinal-county-attorney-announces-that-defendant-will-spend-the-rest-of-his-life-in-prison-for-the-double-murder-of-an-unborn-child-and-mother",
    "pinal-county-attorney-announces-lengthy-prison-sentence-for-serial-snowbird-burglar-targeting-seniors",
    "pcao-announces-double-murder-conviction-on-all-counts-in-tragic-dui-case-resulting-in-death-of-unborn-child-and-mother",
    "statement-from-the-pinal-county-attorney-on-national-crime-victims-rights-week",
    "pinal-county-attorney-brad-miller-takes-a-tough-on-crime-stance-on-crimes-against-children",
]


def e(text: str) -> str:
    return html.escape(text, quote=True)


def prefix(depth: int) -> str:
    return "../" * depth


def href(path: str, depth: int) -> str:
    if path.startswith("http://") or path.startswith("https://") or path.startswith("mailto:") or path.startswith("tel:"):
        return path
    return prefix(depth) + path


class PressParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.blocks: list[tuple[str, str]] = []
        self.pdf = ""
        self.skip = 0
        self.capture = None
        self.buf: list[str] = []
        self.in_share = False

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        cls = d.get("class", "")
        if tag == "a" and "uabb-ss-grid-button-link" in cls:
            self.in_share = True
            return
        if tag == "a" and d.get("href", "").lower().endswith(".pdf"):
            self.pdf = d["href"]
        if tag in ("script", "style"):
            self.skip += 1
        if tag in ("p", "h2", "h5", "li") and not self.in_share:
            self.capture = tag
            self.buf = []

    def handle_endtag(self, tag):
        if tag == "a" and self.in_share:
            self.in_share = False
            return
        if tag in ("script", "style") and self.skip:
            self.skip -= 1
        if self.capture == tag:
            text = html.unescape(re.sub(r"\s+", " ", "".join(self.buf))).strip()
            if text:
                self.blocks.append((tag, text))
            self.capture = None
            self.buf = []

    def handle_data(self, data):
        if self.skip or self.in_share:
            return
        if self.capture:
            self.buf.append(data)


def parse_press(post: dict) -> dict:
    parser = PressParser()
    parser.feed(post["content"]["rendered"])
    title = html.unescape(re.sub(r"\s+", " ", post["title"]["rendered"])).strip()
    date = post["date"][:10]
    meta = ""
    body: list[tuple[str, str]] = []
    boilerplate = ""
    for tag, text in parser.blocks:
        if text.lower() == "for immediate release":
            continue
        if text == title:
            continue
        if "Media Contact:" in text and not meta:
            meta = text
            continue
        if text.startswith("The Pinal County Attorney") and "cornerstone of justice" in text:
            boilerplate = text
            continue
        if text == "Download Press Release":
            continue
        body.append((tag, text))
    excerpt = html.unescape(re.sub("<[^>]+>", "", post.get("excerpt", {}).get("rendered", "")))
    excerpt = re.sub(r"\s+", " ", excerpt).strip()
    pdf_name = parser.pdf.rsplit("/", 1)[-1] if parser.pdf else ""
    return {
        "slug": post["slug"],
        "title": title,
        "date": date,
        "date_label": format_date(date),
        "meta": meta,
        "body": body,
        "boilerplate": boilerplate,
        "excerpt": excerpt,
        "pdf": pdf_name,
    }


def format_date(iso: str) -> str:
    months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    y, m, d = iso.split("-")
    return f"{months[int(m) - 1]} {int(d)}, {y}"


def layout(title: str, description: str, body: str, depth: int = 0, current: str = "") -> str:
    p = prefix(depth)
    nav_items = []
    for label, path, external in NAV:
        current_attr = ' aria-current="page"' if path == current else ""
        nav_items.append(
            f'<a class="rounded-md px-2 py-2 text-sm font-semibold text-navy-900 hover:bg-sand-100 dark:text-sand-50 dark:hover:bg-navy-800" href="{e(href(path, depth))}"{current_attr}>{e(label)}</a>'
        )
    more_items = []
    mobile_items = []
    for label, path, external in NAV + MORE_NAV:
        extra = ' target="_blank" rel="noopener noreferrer"' if external else ""
        current_attr = ' aria-current="page"' if path == current else ""
        mobile_items.append(
            f'<a class="block rounded-md px-3 py-2 text-base font-semibold text-navy-900 hover:bg-sand-100 dark:text-sand-50 dark:hover:bg-navy-800" href="{e(href(path, depth))}"{extra}{current_attr}>{e(label)}</a>'
        )
    for label, path, external in MORE_NAV:
        extra = ' target="_blank" rel="noopener noreferrer"' if external else ""
        more_items.append(
            f'<a class="block px-3 py-2 text-sm font-semibold text-navy-900 hover:bg-sand-100 dark:text-sand-50 dark:hover:bg-navy-800" href="{e(href(path, depth))}"{extra}>{e(label)}</a>'
        )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <link rel="icon" href="{p}assets/images/cropped-PCA-Primary-32x32.png" sizes="32x32">
  <link rel="apple-touch-icon" href="{p}assets/images/cropped-PCA-Primary-180x180.png">
  <link rel="stylesheet" href="{p}css/fonts.css">
  <link rel="stylesheet" href="{p}css/site.css">
  <script>
    (function () {{
      try {{
        var stored = localStorage.getItem("pcao-theme");
        var dark = stored ? stored === "dark" : window.matchMedia("(prefers-color-scheme: dark)").matches;
        if (dark) document.documentElement.classList.add("dark");
      }} catch (e) {{}}
    }})();
  </script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="sticky top-0 z-40 border-b border-navy-900/10 bg-sand-50/95 backdrop-blur dark:border-white/10 dark:bg-navy-950/95">
    <div class="bg-navy-900 text-sand-50">
      <div class="wrap flex flex-wrap items-center justify-between gap-2 py-2 text-sm">
        <p>Pinal County Attorney's Office · Florence, Arizona</p>
        <p>
          <a class="underline-offset-2 hover:underline" href="tel:+15208666271">(520) 866-6271</a>
          <span aria-hidden="true"> · </span>
          <a class="underline-offset-2 hover:underline" href="mailto:pinalcountyattorney@pinal.gov">pinalcountyattorney@pinal.gov</a>
        </p>
      </div>
    </div>
    <div class="wrap flex items-center justify-between gap-4 py-3">
      <a class="flex items-center gap-3" href="{p}index.html">
        <img src="{p}assets/images/PCAO-logo-2.svg" alt="Pinal County Attorney's Office seal" width="56" height="56" class="h-14 w-14">
        <span>
          <span class="block font-serif text-lg font-semibold leading-tight text-navy-900 dark:text-sand-50">Pinal County Attorney</span>
          <span class="block text-sm text-ink-800 dark:text-sand-100">Brad Miller</span>
        </span>
      </a>
      <nav class="hidden items-center gap-1 xl:flex" aria-label="Primary">
        {''.join(nav_items)}
        <details class="relative">
          <summary class="cursor-pointer list-none rounded-md px-2 py-2 text-sm font-semibold text-navy-900 hover:bg-sand-100 dark:text-sand-50 dark:hover:bg-navy-800">More</summary>
          <div class="absolute right-0 mt-2 w-64 rounded-xl border border-navy-900/10 bg-white py-2 shadow-lg dark:border-white/10 dark:bg-navy-900">
            {''.join(more_items)}
          </div>
        </details>
      </nav>
      <div class="flex items-center gap-2">
        <button type="button" data-theme-toggle class="rounded-md border border-navy-900/15 px-3 py-2 text-sm font-semibold text-navy-900 dark:border-white/20 dark:text-sand-50" aria-pressed="false">Theme</button>
        <button type="button" data-menu-toggle class="rounded-md border border-navy-900/15 px-3 py-2 text-sm font-semibold text-navy-900 xl:hidden dark:border-white/20 dark:text-sand-50" aria-expanded="false" aria-controls="mobile-menu">Menu</button>
      </div>
    </div>
    <div id="mobile-menu" class="border-t border-navy-900/10 xl:hidden dark:border-white/10" hidden>
      <nav class="wrap flex flex-col py-3" aria-label="Mobile">
        {''.join(mobile_items)}
      </nav>
    </div>
  </header>
  <main id="main">
    {body}
  </main>
  <footer class="mt-16 border-t border-navy-900/10 bg-navy-900 text-sand-50">
    <div class="wrap grid gap-10 py-12 md:grid-cols-3">
      <div>
        <div class="mb-4 inline-block rounded-lg bg-sand-50 px-3 py-2">
          <img src="{p}assets/images/Footer-logo.svg" alt="Pinal County and County Attorney logo" class="h-16 w-auto">
        </div>
        <p class="max-w-sm text-sm leading-6 text-sand-100">The Pinal County Attorney's Office seeks the fair and impartial administration of justice for all.</p>
        <p class="mt-4 text-sm"><a class="hover:underline" href="mailto:pinalcountyattorney@pinal.gov">pinalcountyattorney@pinal.gov</a><br>
        <a class="hover:underline" href="tel:+15208666271">(520) 866-6271</a></p>
      </div>
      <div>
        <h2 class="font-serif text-lg">Office</h2>
        <ul class="mt-3 space-y-2 text-sm">
          <li><a class="hover:underline" href="{p}press-releases.html">Press Releases</a></li>
          <li><a class="hover:underline" href="{p}in-the-news.html">In The News</a></li>
          <li><a class="hover:underline" href="{p}victim-services.html">Victim Services</a></li>
          <li><a class="hover:underline" href="{e(JOBS_URL)}" target="_blank" rel="noopener noreferrer">Job Opportunities</a></li>
          <li><a class="hover:underline" href="{e(STATS_URL)}" target="_blank" rel="noopener noreferrer">Criminal Statistics</a></li>
          <li><a class="hover:underline" href="{p}contact.html">Contact Us</a></li>
        </ul>
      </div>
      <div>
        <h2 class="font-serif text-lg">Pinal County</h2>
        <ul class="mt-3 space-y-2 text-sm">
          <li><a class="hover:underline" href="https://www.pinal.gov/" target="_blank" rel="noopener noreferrer">Pinal County</a></li>
          <li><a class="hover:underline" href="https://www.pinal.gov/157/Departments" target="_blank" rel="noopener noreferrer">Offices &amp; Departments</a></li>
          <li><a class="hover:underline" href="https://www.pinal.gov/374/Board-of-Supervisors" target="_blank" rel="noopener noreferrer">Board of Supervisors</a></li>
          <li><a class="hover:underline" href="https://www.pinal.gov/473/Boards-Commissions" target="_blank" rel="noopener noreferrer">Boards &amp; Commissions</a></li>
          <li><a class="hover:underline" href="https://www.pinal.gov/1335/" target="_blank" rel="noopener noreferrer">Pinal Emergency Notification System (PENS)</a></li>
          <li><a class="hover:underline" href="https://www.pinal.gov/293/Public-Records-Request" target="_blank" rel="noopener noreferrer">Public Record Request</a></li>
          <li><a class="hover:underline" href="https://www.pinal.gov/QuickLinks.aspx?CID=690" target="_blank" rel="noopener noreferrer">County Resources</a></li>
        </ul>
        <p class="mt-4 flex gap-4 text-sm">
          <a class="hover:underline" href="https://www.facebook.com/PCAOAZ" target="_blank" rel="noopener noreferrer">Facebook</a>
          <a class="hover:underline" href="https://www.instagram.com/PCAOAZ" target="_blank" rel="noopener noreferrer">Instagram</a>
          <a class="hover:underline" href="https://x.com/PCAOAZ" target="_blank" rel="noopener noreferrer">X</a>
        </p>
      </div>
    </div>
    <div class="border-t border-white/10">
      <div class="wrap flex flex-wrap items-center justify-between gap-3 py-4 text-sm text-sand-100">
        <p>2026 © Pinal County Attorney | All Rights Reserved</p>
        <p><a class="hover:underline" href="{p}privacy-policy.html">Privacy Policy</a></p>
      </div>
    </div>
  </footer>
  <script src="{p}js/site.js"></script>
</body>
</html>
"""


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print("wrote", path.relative_to(ROOT))


def page_hero(kicker: str, heading: str, lead: str = "") -> str:
    lead_html = f'<p class="mt-4 max-w-3xl text-lg leading-8 text-ink-800 dark:text-sand-100">{lead}</p>' if lead else ""
    return f"""
    <section class="border-b border-navy-900/10 bg-white dark:border-white/10 dark:bg-navy-900">
      <div class="wrap py-12">
        <p class="eyebrow">{e(kicker)}</p>
        <h1 class="mt-3 font-serif text-4xl font-semibold tracking-tight text-navy-900 dark:text-sand-50">{heading}</h1>
        {lead_html}
      </div>
    </section>
    """


def service_cards(depth: int) -> str:
    p = prefix(depth)
    cards = [
        ("Victim Services", "Outlining the services and resources available to help you navigate the criminal justice process and begin the journey toward healing.", f"{p}victim-services.html", "school-box-files-with-organized-reading-document.jpg", "case files in a book", False),
        ("Job Opportunities", "Pinal County offers multiple job opportunities and values the contributions, professionalism and personal growth of its employees.", JOBS_URL, "G18A0447.jpg", "Pinal County Attorney Brad Miller with Colleagues", True),
        ("Criminal Statistics", "Take a deep dive into the criminal statistics. Updated daily, see for yourself what are the most commonly persecuted crimes in our county.", STATS_URL, "Criminal-statistics-2025.jpg", "Screenshot of criminal statistics for pinal county", True),
    ]
    html_cards = []
    for title, text, url, img, alt, external in cards:
        extra = ' target="_blank" rel="noopener noreferrer"' if external else ""
        html_cards.append(f"""
        <article class="card overflow-hidden p-0">
          <img src="{p}assets/images/{img}" alt="{e(alt)}" class="h-44 w-full object-cover">
          <div class="p-6">
            <h3 class="font-serif text-2xl text-navy-900 dark:text-sand-50">{e(title)}</h3>
            <p class="mt-3 text-ink-800 dark:text-sand-100">{e(text)}</p>
            <p class="mt-5"><a class="btn-primary" href="{e(url)}"{extra}>Learn More</a></p>
          </div>
        </article>
        """)
    return f'<section class="wrap py-12"><div class="grid gap-6 md:grid-cols-3">{"".join(html_cards)}</div></section>'


def build_home(releases: list[dict]) -> None:
    by_slug = {r["slug"]: r for r in releases}
    items = []
    for slug in HOME_RELEASES:
        r = by_slug[slug]
        items.append(f"""
        <article class="border-b border-navy-900/10 py-5 dark:border-white/10">
          <p class="text-sm font-semibold text-copper-700 dark:text-copper-300">{e(r["date_label"])}</p>
          <h3 class="mt-1 font-serif text-xl text-navy-900 dark:text-sand-50"><a class="hover:underline" href="press/{e(slug)}.html">{e(r["title"])}</a></h3>
          <p class="mt-2 text-ink-800 dark:text-sand-100">{e(r["excerpt"] or r["body"][0][1][:180])}</p>
          <p class="mt-3"><a class="font-semibold text-navy-800 underline dark:text-copper-300" href="press/{e(slug)}.html">Read More</a></p>
        </article>
        """)
    body = f"""
    <section class="relative isolate overflow-hidden bg-navy-900 text-white">
      <img src="assets/images/featured-image-brad-miller.jpg" alt="" class="absolute inset-0 h-full w-full object-cover opacity-35">
      <div class="absolute inset-0 bg-navy-950/55"></div>
      <div class="wrap relative py-20 md:py-28">
        <p class="eyebrow text-copper-300">Pinal County Attorney, Brad Miller</p>
        <h1 class="mt-4 max-w-3xl font-serif text-4xl font-semibold tracking-tight md:text-6xl">Protecting Your Way of Life</h1>
        <p class="mt-6 max-w-2xl text-lg leading-8 text-sand-50">At the Pinal County Attorney's Office (PCAO) our commitment to you is that we will seek the fair and impartial administration of justice for all by treating each case with the individualized attention and respect that it deserves.</p>
        <div class="mt-8 flex flex-wrap gap-3">
          <a class="btn bg-copper-600 text-white hover:bg-copper-500" href="victim-services.html">Victim Services</a>
          <a class="btn border border-white/30 text-white hover:bg-white/10" href="contact.html">Contact the Office</a>
        </div>
      </div>
    </section>
    <section class="wrap grid gap-10 py-14 lg:grid-cols-[1.4fr_0.8fr]">
      <div>
        <p class="eyebrow">Newsroom</p>
        <h2 class="mt-2 font-serif text-3xl text-navy-900 dark:text-sand-50">Recent Press Releases</h2>
        {''.join(items)}
        <p class="mt-6"><a class="btn-secondary" href="press-releases.html">View All Press Releases</a></p>
      </div>
      <aside class="card h-fit">
        <p class="eyebrow">Public data</p>
        <h2 class="mt-2 font-serif text-3xl text-navy-900 dark:text-sand-50">2025 Criminal Statistics</h2>
        <p class="mt-3 text-ink-800 dark:text-sand-100">These numbers are as of July 1st, 2025 and are updated periodically. To view exact data up to the day <a class="font-semibold underline" href="{e(STATS_URL)}" target="_blank" rel="noopener noreferrer">click here</a>.</p>
        <dl class="mt-6 grid grid-cols-2 gap-4">
          <div><dt class="text-sm text-ink-800 dark:text-sand-100">Cases Filed</dt><dd class="font-serif text-3xl text-navy-900 dark:text-sand-50">1,271</dd></div>
          <div><dt class="text-sm text-ink-800 dark:text-sand-100">Defendant: Male</dt><dd class="font-serif text-3xl text-navy-900 dark:text-sand-50">77.73%</dd></div>
          <div><dt class="text-sm text-ink-800 dark:text-sand-100">Drug Offense</dt><dd class="font-serif text-3xl text-navy-900 dark:text-sand-50">32.49%</dd></div>
          <div><dt class="text-sm text-ink-800 dark:text-sand-100">Methamphetamine or Fentanyl Related</dt><dd class="font-serif text-3xl text-navy-900 dark:text-sand-50">69.12%</dd></div>
        </dl>
      </aside>
    </section>
    <section class="bg-white py-14 dark:bg-navy-900">
      <div class="wrap grid items-center gap-10 lg:grid-cols-2">
        <img src="assets/images/Brad-home-page-bio.jpg" alt="Brad Miller speaking outdoors next to an American flag" class="rounded-2xl object-cover">
        <div>
          <p class="eyebrow">Serving with Distinction</p>
          <h2 class="mt-2 font-serif text-3xl text-navy-900 dark:text-sand-50">Your Pinal County Attorney</h2>
          <p class="mt-4 leading-7 text-ink-800 dark:text-sand-100">Brad Miller is the elected public prosecutor for Pinal County. Representing the State of Arizona, the County Attorney shall attend and prosecute persons reasonably suspected of committing public offenses. They also act as the legal advisor to the Board of Supervisors, defend the County against lawsuits and may provide civil legal services to another county or political subdivision upon request. The County Attorney derives his or her power and authority from the Arizona Revised Statutes Title 11, Chapter 3, Article 6.</p>
          <p class="mt-6"><a class="btn-primary" href="about-brad-miller.html">About Brad Miller</a></p>
        </div>
      </div>
    </section>
    {service_cards(0)}
    """
    write(ROOT / "index.html", layout("Pinal County Attorney's Office", "Official website of the Pinal County Attorney's Office in Florence, Arizona.", body, 0, "index.html"))


def build_about() -> None:
    values = [
        ("Honor", "Upholding integrity, respect, and ethical conduct in all actions, maintaining a steadfast commitment to truth, dignity, and principled behavior."),
        ("Boldness", "The fearless initiative to take decisive action, embrace challenges, and pursue transformative goals with confidence and determination."),
        ("Justice", "The commitment to fairness and moral rightness, ensuring equitable treatment, protecting victim rights, and promoting truth through impartial and ethical decisions."),
        ("Service", "The selfless dedication to supporting and uplifting others, prioritizing community needs and fostering well-being through compassionate and impactful actions."),
        ("Fairness", "The practice of treating all individuals impartially and equally, ensuring decisions and actions are just, unbiased, and respectful of diverse perspectives."),
        ("Bravery", "The courage to confront fear, danger, or adversity with resilience and conviction, standing firm in defense of what is right and inspiring others through bold action."),
    ]
    cards = "".join(
        f'<article class="card"><h2 class="font-serif text-2xl text-navy-900 dark:text-sand-50">{e(name)}</h2><p class="mt-3 leading-7 text-ink-800 dark:text-sand-100">{e(text)}</p></article>'
        for name, text in values
    )
    body = page_hero("About The Office", "Mission Statement", "Our mission is to uphold justice, embody courage, and dedicate ourselves to selfless service, fostering an office where fairness prevails, bravery inspires, and communities thrive through compassionate action.")
    body += f"""
    <section class="wrap py-12">
      <div class="card md:flex md:items-center md:justify-between md:gap-8">
        <div>
          <h2 class="font-serif text-2xl text-navy-900 dark:text-sand-50">Official Organizational Chart</h2>
          <p class="mt-3 max-w-3xl leading-7 text-ink-800 dark:text-sand-100">This official organizational chart provides a clear visual representation of the Pinal County Attorney's Office. It details the structure and reporting relationships, helping to clarify roles and responsibilities across our departments.</p>
        </div>
        <p class="mt-5 md:mt-0"><a class="btn-primary" href="org-chart.html">View Org Chart</a></p>
      </div>
      <div class="mt-10 grid gap-6 md:grid-cols-2 lg:grid-cols-3">{cards}</div>
    </section>
    {service_cards(0)}
    """
    write(ROOT / "about-the-office.html", layout("About Pinal County Attorney's Office | Florence, AZ", "Mission, values, and organization of the Pinal County Attorney's Office.", body, 0, "about-the-office.html"))


def build_bio() -> None:
    body = page_hero("Your Pinal County Attorney", "Brad Miller")
    body += """
    <section class="wrap grid gap-10 py-12 lg:grid-cols-[0.8fr_1.2fr]">
      <img src="assets/images/Brad-Miller-Pinal-County-Attorney.jpg" alt="Brad Miller Pinal County Attorney Photo" class="rounded-2xl object-cover">
      <div class="prose-pcao">
        <p>Brad Miller is a distinguished attorney and Marine Corps Reserve officer based in Florence, Arizona. With a robust career spanning both legal practice and military service, Brad has made significant contributions in both fields.</p>
        <p>Starting his legal career in 2007, Brad initially worked as a Tax Associate Attorney at Helm, Livesay, Worthington, Ltd., where he specialized in property tax-related matters for Maricopa County. From 2008 to 2017, he served in the Maricopa County Attorney's Office's Special Victims Unit, where he prosecuted high-profile cases involving sexual crimes, securing numerous jury verdicts and receiving the Justice Achievement Award for seven consecutive life-time convictions.</p>
      </div>
    </section>
    <section class="bg-white py-12 dark:bg-navy-900">
      <div class="wrap">
        <p class="eyebrow">2019 Arizona State Bar</p>
        <h2 class="mt-2 font-serif text-3xl text-navy-900 dark:text-sand-50">Top 10 Defense Verdicts</h2>
        <div class="prose-pcao mt-4">
          <p>In 2017, Brad founded his own law firm, Brad Miller Law Office, where he has handled civil litigation and criminal defense. His work has been recognized with the 2019 Arizona State Bar award for one of the Top 10 Defense Verdicts. Notable achievements include successful jury verdicts in complex federal cases, significant settlements, and pro bono work for veterans and educational institutions in Phoenix.</p>
        </div>
        <div class="mt-8 grid gap-4 md:grid-cols-3">
          <img src="assets/images/Brad-Attorney-2.jpg" alt="Brad Miller at speaking at town hall meeting" class="h-56 w-full rounded-xl object-cover">
          <img src="assets/images/Brad-Attorney-3.jpg" alt="Brad Miller being interviewed by local news station" class="h-56 w-full rounded-xl object-cover">
          <img src="assets/images/Brad-Attorney-1.jpg" alt="Brad Miller speaking at a town hall" class="h-56 w-full rounded-xl object-cover">
        </div>
      </div>
    </section>
    <section class="wrap grid items-center gap-10 py-12 lg:grid-cols-2">
      <div>
        <p class="eyebrow">Since 2019</p>
        <h2 class="mt-2 font-serif text-3xl text-navy-900 dark:text-sand-50">United States Marine Corps</h2>
        <div class="prose-pcao mt-4">
          <p>Parallel to his civilian legal career, Brad has served in the United States Marine Corps since 2010, currently holding the position of Staff Judge Advocate for 4th Marine Division based in New Orleans, Louisiana. His military service includes providing legal advice on various matters including rules of engagement, law of war, and policy drafting in ethics, financial management, and risk assessment.</p>
          <p>Brad's educational background is comprehensive, with a Bachelor of Science in Business with a focus on Finance from Liberty University in 2004, followed by a Juris Doctor from Liberty University School of Law in 2007. His military education includes Officer Candidate’s School, The Basic School, and the Command and Staff College at Marine Corps University.</p>
          <p>Brad Miller continues to serve both his country and community, balancing his roles as a dedicated lawyer and a committed Marine Corps officer, making impactful contributions in both arenas.</p>
        </div>
      </div>
      <img src="assets/images/Brad-Miller-USMC.jpg" alt="Brad Miller USMC Photo" class="rounded-2xl object-cover">
    </section>
    """
    write(ROOT / "about-brad-miller.html", layout("Brad Miller | Pinal County Attorney", "Biography of Pinal County Attorney Brad Miller.", body, 0, "about-brad-miller.html"))


def build_org() -> None:
    reports = [
        ("William Wallace", "Chief Deputy County Attorney"),
        ("Jeremiah Brosowske", "Chief of Staff"),
        ("Rodney Crum", "Community Liaison"),
        ("Christy Kelly", "Public Information Officer"),
        ("Gina Cucuzella", "Law Enforcement Liaison"),
        ("Hank Mueller", "Chief of Investigations"),
    ]
    cards = "".join(
        f'<article class="card"><h3 class="font-serif text-xl text-navy-900 dark:text-sand-50">{e(name)}</h3><p class="mt-1 text-ink-800 dark:text-sand-100">{e(role)}</p></article>'
        for name, role in reports
    )
    body = page_hero("Pinal County Attorney's Office", "Official Organization Chart", "For the Pinal County Attorney's Office")
    body += f"""
    <section class="wrap py-12">
      <article class="card mx-auto max-w-xl text-center">
        <p class="eyebrow">County Attorney</p>
        <h2 class="mt-2 font-serif text-3xl text-navy-900 dark:text-sand-50">Brad Miller</h2>
        <p class="mt-4 text-ink-800 dark:text-sand-100">Teryn Rice<br>Assistant to County Attorney</p>
      </article>
      <h2 class="mt-12 font-serif text-2xl text-navy-900 dark:text-sand-50">The following report directly to the County Attorney</h2>
      <div class="mt-6 grid gap-4 md:grid-cols-2 lg:grid-cols-3">{cards}</div>
      <h2 class="mt-12 font-serif text-2xl text-navy-900 dark:text-sand-50">The following report directly to the Chief Deputy County Attorney</h2>
      <div class="mt-6 grid gap-4 md:grid-cols-2">
        <article class="card">
          <h3 class="font-serif text-xl text-navy-900 dark:text-sand-50">Deputy Chief Christine Roberts</h3>
          <p class="mt-1 text-ink-800 dark:text-sand-100">Civil Division</p>
        </article>
        <article class="card">
          <h3 class="font-serif text-xl text-navy-900 dark:text-sand-50">Criminal Division</h3>
          <p class="mt-1 text-sm font-semibold uppercase tracking-wide text-copper-700 dark:text-copper-300">Bureaus</p>
          <ul class="mt-3 list-disc pl-5 text-ink-800 dark:text-sand-100">
            <li>Major Offenders</li>
            <li>Vehicular Crimes</li>
            <li>Community Protection</li>
            <li>Juvenile &amp; Specialty</li>
            <li>Special Victims Unit</li>
          </ul>
        </article>
        <article class="card"><h3 class="font-serif text-xl text-navy-900 dark:text-sand-50">Victim Services</h3></article>
        <article class="card"><h3 class="font-serif text-xl text-navy-900 dark:text-sand-50">Diversion</h3></article>
      </div>
    </section>
    {service_cards(0)}
    """
    write(ROOT / "org-chart.html", layout("Official Org Chart | Pinal County Attorney's Office", "Organization chart for the Pinal County Attorney's Office.", body, 0, "org-chart.html"))


def build_victim() -> None:
    cards = []
    for title, text, cta, url in VICTIM_CARDS:
        cards.append(f"""
        <article class="card">
          <h2 class="font-serif text-2xl text-navy-900 dark:text-sand-50">{e(title)}</h2>
          <p class="mt-3 leading-7 text-ink-800 dark:text-sand-100">{e(text)}</p>
          <p class="mt-5"><a class="btn-secondary" href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(cta)}</a></p>
        </article>
        """)
    body = page_hero("Support for victims of crime", "Victim Services", "The Pinal County Attorney’s Office strives to ensure that victims of crime are treated with fairness, respect, and dignity through its Victims Services programs. The Pinal County Attorney’s Office is staffed with victim advocates and legal assistants dedicated to ensuring victims’ rights are upheld and assisting victims of crime in navigating the criminal/juvenile justice system.")
    body += f"""
    <section class="wrap py-12">
      <p class="todo"><strong>TODO:</strong> The current PCAO website does not publish Victim Services phone numbers, email, office hours, or a street address. Those details could not be retrieved from pinalcountyattorney.org. Use the main office contact on the Contact page, or the linked Pinal County Victim Services pages below.</p>
      <div class="mt-8 grid gap-6 md:grid-cols-2">{''.join(cards)}</div>
    </section>
    <section class="bg-white py-12 dark:bg-navy-900">
      <div class="wrap prose-pcao">
        <h2 class="font-serif text-3xl text-navy-900 dark:text-sand-50">County Attorney Role</h2>
        <p class="mt-4">Once the law enforcement agency submits the results of their investigation to the Pinal County Attorney’s Office, a Deputy County Attorney (DCA) will review the police report and evidence. The DCA then makes a decision as to whether the case meets the standard required by the “special responsibilities of a prosecutor” ethical rule, which is a “reasonable likelihood of conviction at trial.”</p>
        <p>The DCA has several different options at this point. The DCA can decline charges, but request that the law enforcement agency conduct further investigation. This means the DCA submits a request for specific tasks to be completed by the law enforcement agency. Once the requests are completed, the law enforcement agency could resubmit the case to the DCA. How each law enforcement agency prioritizes and completes follow up is at their discretion.</p>
        <p>The DCA could also elect to decline or dismiss charges due to their ethical rule. The victim has a right to confer with the DCA prior to any final charging decisions.</p>
        <p>Should the DCA decide not to prosecute the case, the listed victim(s) will be advised of their right to speak with the prosecutor prior to the decision becoming final pursuant to ARS <a href="https://www.azleg.gov/ars/13/04408.htm" target="_blank" rel="noopener noreferrer">13-4408(B)</a> &amp; <a href="https://www.azleg.gov/ars/8/00389.htm" target="_blank" rel="noopener noreferrer">8-389</a> (Pretrial notice) and <a href="https://www.azleg.gov/ars/13/04419.htm" target="_blank" rel="noopener noreferrer">13-4419</a> &amp; <a href="https://www.azleg.gov/ars/8/00399.htm" target="_blank" rel="noopener noreferrer">8-399</a> (Victim conference with prosecuting attorney).</p>
        <p>The victim also has the right to confer with the DCA if a plea agreement is offered pursuant to <a href="https://www.azleg.gov/ars/13/04419.htm" target="_blank" rel="noopener noreferrer">13-4419</a> &amp; <a href="https://www.azleg.gov/ars/8/00399.htm" target="_blank" rel="noopener noreferrer">8-399</a> (Victim conference with prosecuting attorney) and <a href="https://www.azleg.gov/ars/13/04423.htm" target="_blank" rel="noopener noreferrer">13-4423</a> &amp; <a href="https://www.azleg.gov/ars/8/00403.htm" target="_blank" rel="noopener noreferrer">8-403</a> (Plea negotiation proceedings). Although the victim has the right to confer with the DCA prior to any final charging decisions or plea agreements, the victim does not have the authority to direct the prosecution of the case. Decisions regarding the charging of the case, dismissals, diversion, and plea agreements are at the discretion of the assigned DCA.</p>
        <p>For more information, please refer to the Victim Services <a href="https://www.pinal.gov/1708/Victim-Services-FAQs" target="_blank" rel="noopener noreferrer">FAQs section</a>.</p>
      </div>
    </section>
    """
    write(ROOT / "victim-services.html", layout("Victim Services | Pinal County Attorney Office", "Victim services, rights, and resources from the Pinal County Attorney's Office.", body, 0, "victim-services.html"))


def build_press_index(releases: list[dict]) -> None:
    items = []
    for r in releases:
        items.append(f"""
        <article class="card">
          <p class="text-sm font-semibold text-copper-700 dark:text-copper-300">{e(r["date_label"])}</p>
          <h2 class="mt-2 font-serif text-2xl text-navy-900 dark:text-sand-50"><a class="hover:underline" href="press/{e(r["slug"])}.html">{e(r["title"])}</a></h2>
          <p class="mt-3 text-ink-800 dark:text-sand-100">{e(r["excerpt"])}</p>
          <p class="mt-4"><a class="btn-secondary" href="press/{e(r["slug"])}.html">Read More</a></p>
        </article>
        """)
    body = page_hero("Newsroom", "Press Releases", "Welcome to the official press release page for the Pinal County Attorney's Office. Here you will find the latest news and important updates regarding our efforts to uphold justice, ensure public safety, and serve the residents of Pinal County. We are committed to transparency and providing timely information to the community and the media.")
    body += f"""
    <section class="wrap py-12">
      <p class="mb-8 text-ink-800 dark:text-sand-100">For media inquiries, please reach out to: Christy Kelly, <a class="font-semibold underline" href="mailto:PCAO.Media@Pinal.Gov">PCAO.Media@Pinal.Gov</a>, <a class="font-semibold underline" href="tel:+15205177650">(520) 517-7650</a></p>
      <div class="grid gap-6">{''.join(items)}</div>
    </section>
    """
    write(ROOT / "press-releases.html", layout("Press Releases | Pinal County Attorney", "Official press releases from the Pinal County Attorney's Office.", body, 0, "press-releases.html"))


def build_press_pages(releases: list[dict]) -> None:
    for r in releases:
        parts = []
        in_list = False
        for tag, text in r["body"]:
            if tag == "li":
                if not in_list:
                    parts.append("<ul>")
                    in_list = True
                parts.append(f"<li>{e(text)}</li>")
            else:
                if in_list:
                    parts.append("</ul>")
                    in_list = False
                parts.append(f"<p>{e(text)}</p>")
        if in_list:
            parts.append("</ul>")
        pdf = ""
        if r["pdf"]:
            pdf = f'<p class="mt-8"><a class="btn-primary" href="../assets/docs/{e(r["pdf"])}" target="_blank" rel="noopener noreferrer">Download Press Release</a></p>'
        body = f"""
        <article class="wrap py-12">
          <p class="eyebrow">For Immediate Release</p>
          <h1 class="mt-3 max-w-4xl font-serif text-4xl font-semibold text-navy-900 dark:text-sand-50">{e(r["title"])}</h1>
          <p class="mt-4 text-ink-800 dark:text-sand-100">{e(r["meta"])}</p>
          <div class="prose-pcao mt-8">{''.join(parts)}</div>
          {pdf}
          <div class="prose-pcao mt-10 border-t border-navy-900/10 pt-8 dark:border-white/10">
            <p>{e(r["boilerplate"])}</p>
          </div>
          <p class="mt-8"><a class="btn-secondary" href="../press-releases.html">Back to Press Releases</a></p>
        </article>
        """
        write(ROOT / "press" / f"{r['slug']}.html", layout(f"{r['title']} | Pinal County Attorney", r["excerpt"] or r["title"], body, 1, "press-releases.html"))


def build_news() -> None:
    items = []
    for title, outlet, date, url in NEWS:
        items.append(f"""
        <article class="card">
          <p class="text-sm font-semibold text-copper-700 dark:text-copper-300">{e(outlet)} | {e(date)}</p>
          <h2 class="mt-2 font-serif text-2xl text-navy-900 dark:text-sand-50">{e(title)}</h2>
          <p class="mt-4"><a class="btn-secondary" href="{e(url)}" target="_blank" rel="noopener noreferrer">Read More</a></p>
        </article>
        """)
    body = page_hero("Media coverage", "In The News", "Explore this section for a collection of news articles and media mentions featuring Brad Miller and the impactful work of the Pinal County Attorney's Office. These stories highlight our ongoing commitment to justice and public safety in Pinal County.")
    body += f"""
    <section class="wrap py-12">
      <p class="mb-8 text-ink-800 dark:text-sand-100">For media inquiries, please reach out to: Christy Kelly, <a class="font-semibold underline" href="mailto:PCAO.Media@Pinal.Gov">PCAO.Media@Pinal.Gov</a> <a class="font-semibold underline" href="tel:+15205177650">(520) 517-7650</a></p>
      <div class="grid gap-6 md:grid-cols-2">{''.join(items)}</div>
    </section>
    """
    write(ROOT / "in-the-news.html", layout("In The News | Pinal County Attorney's Office", "News articles and media mentions featuring the Pinal County Attorney's Office.", body, 0, "in-the-news.html"))


def build_contact() -> None:
    links = "".join(
        f'<li><a class="font-semibold text-navy-800 underline dark:text-copper-300" href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(name)}</a></li>'
        for name, url in RESOURCES
    )
    body = page_hero("Contact", "Pinal County Attorney's Office", "Headquartered in Florence, the Pinal County Attorney’s Office has been serving the community since the founding of Pinal County on February 1, 1875.")
    body += f"""
    <section class="wrap grid gap-8 py-12 lg:grid-cols-2">
      <div class="card">
        <h2 class="font-serif text-2xl text-navy-900 dark:text-sand-50">Office information</h2>
        <dl class="mt-5 space-y-4 text-ink-800 dark:text-sand-100">
          <div><dt class="font-semibold">Media Contact</dt><dd><a class="underline" href="mailto:PCAO.Media@Pinal.Gov">PCAO.Media@Pinal.Gov</a></dd></div>
          <div><dt class="font-semibold">Email</dt><dd><a class="underline" href="mailto:pinalcountyattorney@pinal.gov">pinalcountyattorney@pinal.gov</a></dd></div>
          <div><dt class="font-semibold">Physical Address</dt><dd><a class="underline" href="https://maps.app.goo.gl/rSXvHErsoBjiSwKE8" target="_blank" rel="noopener noreferrer">971 N. Jason Lopez Circle Florence, AZ 85132</a></dd></div>
          <div><dt class="font-semibold">Mailing Address</dt><dd>P.O. Box 887 Florence, AZ 85132</dd></div>
          <div><dt class="font-semibold">Phone</dt><dd><a class="underline" href="tel:+15208666271">(520) 866-6271</a></dd></div>
          <div><dt class="font-semibold">Office hours</dt><dd class="todo mt-2"><strong>TODO:</strong> Office hours were not published on pinalcountyattorney.org and could not be retrieved.</dd></div>
        </dl>
      </div>
      <div>
        <img src="assets/images/503426381_1027500722897036_6822428391777676796_n.jpg" alt="Pinal County Attorney's Office" class="mb-6 w-full rounded-2xl object-cover">
        <img src="assets/images/Pinal-County-Office.jpg" alt="Pinal County Administrative Complex" class="w-full rounded-2xl object-cover">
      </div>
    </section>
    <section class="wrap pb-12">
      <h2 class="font-serif text-3xl text-navy-900 dark:text-sand-50">County Resources</h2>
      <ul class="mt-6 grid gap-3 md:grid-cols-2">{links}</ul>
    </section>
    """
    write(ROOT / "contact.html", layout("Contact | Pinal County Attorney's Office", "Contact the Pinal County Attorney's Office in Florence, Arizona.", body, 0, "contact.html"))


def build_gallery() -> None:
    figs = "".join(
        f'<figure class="overflow-hidden rounded-2xl bg-white dark:bg-navy-900"><img src="assets/images/{e(src)}" alt="{e(alt)}" class="h-64 w-full object-cover"><figcaption class="p-4 text-sm text-ink-800 dark:text-sand-100">{e(alt)}</figcaption></figure>'
        for src, alt in GALLERY
    )
    body = page_hero("Photos", "Gallery", "Photographs from the current Pinal County Attorney's Office website.")
    body += f"""
    <section class="wrap py-12">
      <p class="todo mb-8"><strong>TODO:</strong> The previous Gallery page used placeholder headings and captions labeled “Placeholder Text &amp; Images for Recent Event.” The photographs below are the real images from that page and related office media. Event titles and dates still need to be supplied by the office.</p>
      <div class="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">{figs}</div>
    </section>
    """
    write(ROOT / "gallery.html", layout("Gallery | Pinal County Attorney", "Photographs from the Pinal County Attorney's Office.", body, 0, "gallery.html"))


def build_stats() -> None:
    body = page_hero("Public data", "Criminal Statistics", "These numbers are as of July 1st, 2025 and are updated periodically. To view exact data up to the day, open the live dashboard.")
    body += f"""
    <section class="wrap py-12">
      <dl class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div class="card"><dt class="text-sm">Cases Filed</dt><dd class="mt-2 font-serif text-4xl">1,271</dd></div>
        <div class="card"><dt class="text-sm">Defendant: Male</dt><dd class="mt-2 font-serif text-4xl">77.73%</dd></div>
        <div class="card"><dt class="text-sm">Drug Offense</dt><dd class="mt-2 font-serif text-4xl">32.49%</dd></div>
        <div class="card"><dt class="text-sm">Methamphetamine or Fentanyl Related</dt><dd class="mt-2 font-serif text-4xl">69.12%</dd></div>
      </dl>
      <p class="mt-8"><a class="btn-primary" href="{e(STATS_URL)}" target="_blank" rel="noopener noreferrer">Open the live criminal statistics dashboard</a></p>
      <img class="mt-8 rounded-2xl" src="assets/images/Criminal-statistics-2025.jpg" alt="Screenshot of criminal statistics for pinal county">
    </section>
    """
    write(ROOT / "criminal-statistics.html", layout("Criminal Statistics | Pinal County Attorney", "2025 criminal statistics snapshot and live dashboard link.", body, 0, "criminal-statistics.html"))


def build_privacy() -> None:
    body = page_hero("Legal", "Regarding Your Privacy")
    body += """
    <section class="wrap py-12">
      <div class="prose-pcao">
        <p>Our website can be used without submitting any private information, but users may engage in interactive features where consumer information is voluntary supplied. Our voluntary collection procedure does not intentionally target minors. Please find detailed information below.</p>
        <h2 class="mt-8 font-serif text-2xl text-navy-900 dark:text-sand-50">Information Collection</h2>
        <p>This website may collect voluntarily submitted information including a user's email address, phone number and first and last name upon completing a contact form. We do not collect credit card information on this website site. There won't be a difference in site experience or data collection practices when the user chooses to turn on the "Do Not Track" option, as this site does not collect any involuntary information.</p>
        <h2 class="mt-8 font-serif text-2xl text-navy-900 dark:text-sand-50">Data Usage and Sharing</h2>
        <p>Any of the voluntarily submitted information is used to provide a service to community members.</p>
        <h2 class="mt-8 font-serif text-2xl text-navy-900 dark:text-sand-50">Data Protection</h2>
        <p>The protection of your personal data is extremely important to us. We follow generally accepted standards for data protection and maintain best practice safeguards. When users submit personal data, additional safeguards are deployed as an additional protective measure. All safeguards are continually updated and monitored by our professional Internet security team.</p>
        <h2 class="mt-8 font-serif text-2xl text-navy-900 dark:text-sand-50">Web Accessibility</h2>
        <p>We value digital inclusion and strive to provide an outstanding online experience for all of our website guests, including those with sight, hearing, and other disabilities. In our effort to provide a fully accessible and optimized user experience for all site visitors, the Pinal County Attorney's office has taken careful measure to ensure an excellent user experience, regardless of the assistive technology being used to access this site or the specific abilities of those individuals seeking access to this site. The Pinal County Attorney's office is committed to complying with the Level AA success criteria of the World Wide Web Consortium’s (W3C) Web content Accessibility Guidelines 2.0 (WCAG 2.0). If you see any opportunities to make our website more digitally inclusive, please contact us at <a href="mailto:pinalcountyattorney@pinal.gov">pinalcountyattorney@pinal.gov</a> to provide your feedback.</p>
        <p>In addition to our commitment to digital inclusion, we are equally committed to making our properties accessible for all guests. All of our public spaces meet the requirements of the American with Disabilities Act (ADA). Our properties offer wheelchair accessible paths of travel and an accessible check-in reception counter. All of our public restrooms meet ADA requirements.</p>
        <p class="todo mt-8"><strong>TODO:</strong> The previous privacy policy refers to a contact form. The current public Contact page does not include a form, so this static site uses email and phone contact only. Update this policy if a form is added later. This redesign is a static site and does not include the previous analytics or spam-protection scripts.</p>
      </div>
    </section>
    """
    write(ROOT / "privacy-policy.html", layout("Privacy Policy | Pinal County Attorney", "Privacy policy for the Pinal County Attorney's Office website.", body, 0, "privacy-policy.html"))


def build_404() -> None:
    body = """
    <section class="wrap py-20">
      <p class="eyebrow">Page not found</p>
      <h1 class="mt-3 font-serif text-4xl text-navy-900 dark:text-sand-50">This page is not available</h1>
      <p class="mt-4 max-w-2xl text-lg text-ink-800 dark:text-sand-100">The page may have moved in the website redesign. Use the navigation or return to the home page.</p>
      <p class="mt-8"><a class="btn-primary" href="index.html">Return home</a></p>
    </section>
    """
    write(ROOT / "404.html", layout("Page not found | Pinal County Attorney", "The requested page could not be found.", body, 0, ""))


def main() -> None:
    posts = json.loads(POSTS_JSON.read_text(encoding="utf-8"))
    posts = sorted(posts, key=lambda p: p["date"], reverse=True)
    releases = [parse_press(p) for p in posts]
    build_home(releases)
    build_about()
    build_bio()
    build_org()
    build_victim()
    build_press_index(releases)
    build_press_pages(releases)
    build_news()
    build_contact()
    build_gallery()
    build_stats()
    build_privacy()
    build_404()


if __name__ == "__main__":
    main()
