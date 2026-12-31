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




JOBS_URL = (
    "https://www.governmentjobs.com/careers/pinalcounty"
    "?department%5B0%5D=County%20Attorney&sort=PositionTitle%7CAscending"
)
MAPS_URL = "https://www.google.com/maps/search/?api=1&query=971+N+Jason+Lopez+Circle+Florence+AZ+85132"
STATS_JSON = ROOT / "scripts" / "data" / "stats-2026.json"

NAV = [
    ("Home", "index.html", False),
    ("The Office", "about-the-office.html", False),
    ("County Attorney", "about-brad-miller.html", False),
    ("Victim Services", "victim-services.html", False),
    ("Press & News", "press-releases.html", False),
    ("Contact", "contact.html", False),
]

MORE_NAV = [
    ("Organizational Chart", "org-chart.html", False),
    ("Criminal Statistics", "criminal-statistics.html", False),
    ("In The News", "in-the-news.html", False),
    ("Photographs", "gallery.html", False),
    ("Job Opportunities", JOBS_URL, True),
]

NEW_RELEASES = [
    {
        "date": "2026-12-14",
        "date_label": "December 14, 2026",
        "title": "Check Your Shelves: Federal 7-OH Restrictions Are Now in Effect",
        "excerpt": "Joint statement with the U.S. Attorney’s Office. Sellers who cannot confirm that a product is legal should take it off the shelf until they can.",
        "url": "https://www.justice.gov/usao-az/pr/check-your-shelves-federal-7-oh-restrictions-are-now-effect",
    },
    {
        "date": "2026-10-08",
        "date_label": "October 8, 2026",
        "title": "8.5 Years in Prison for Human Smuggling and High-Speed Pursuit on US 60",
        "excerpt": "The defendant fled a Sheriff’s Office traffic stop and crashed. Three years of supervised probation follow the prison term. Video release.",
        "url": "https://www.youtube.com/watch?v=7f8KpzBUUc0",
    },
    {
        "date": "2025-10-24",
        "date_label": "October 24, 2025",
        "title": "Pinal County Attorney Announces Murder Conviction for Repetitive DUI Offender",
        "excerpt": "A jury convicted the defendant of second degree murder and leaving the scene of a fatal collision on US 60.",
        "url": "https://pinal.gov/DocumentCenter/View/26390/Goble-Sentencing-PR-10_24_2025-1?bidId=",
    },
    {
        "date": "2025-09-18",
        "date_label": "September 18, 2025",
        "title": "Pinal County Attorney Hosts Law Enforcement Appreciation Dinner",
        "excerpt": "Honoring local heroes and remembering fallen Officer Facio.",
        "url": "https://www.pinal.gov/DocumentCenter/View/25731/LEAppreciationDinnerPressRelease",
    },
    {
        "date": "2025-09-15",
        "date_label": "September 15, 2025",
        "title": "Pinal County Attorney Announces Life Sentence in Brutal Domestic Violence Murder",
        "excerpt": "The defendant pleaded guilty to first degree murder and was sentenced to natural life in prison.",
        "url": "https://www.pinal.gov/DocumentCenter/View/25713/Javier-Lopez-Press-Release-pdf",
    },
]

VIDEOS = [
    ("Main Street Conversations", "From Addiction to Recovery, with Chris Ramirez", "December 8, 2026", "https://www.youtube.com/watch?v=ZRiBYaLr1Kk", "live/v-ZRiBYaLr1Kk.jpg"),
    ("Drug Awareness", "Anti-Drug Poster Contest Field Trip", "December 1, 2026", "https://www.youtube.com/watch?v=F0aJD3_ZiiI", "live/v-F0aJD3_ZiiI.jpg"),
    ("Crime Next Door", "Maricopa, Arizona", "November 16, 2026", "https://www.youtube.com/watch?v=b7MVLpWBrkI", "live/v-b7MVLpWBrkI.jpg"),
    ("Crime Next Door", "Eloy, Arizona", "October 20, 2026", "https://www.youtube.com/watch?v=ZJ2Cl-EhRNg", "live/v-ZJ2Cl-EhRNg.jpg"),
    ("Community", "PCAO Citizens Academy", "October 14, 2026", "https://www.youtube.com/watch?v=NFSYIw1rI4c", "live/v-NFSYIw1rI4c.jpg"),
    ("Ride-along", "With DPS on Interstate 10", "October 5, 2026", "https://www.youtube.com/watch?v=AhGNlwPlP5U", "live/v-AhGNlwPlP5U.jpg"),
]

SOCIAL = [
    ("X", "December 18, 2026", "Brad Miller visits shops as the 7-OH restrictions take effect.", "https://x.com/PCAOAZ/status/2133954762374844610"),
    ("Instagram", "December 18, 2026", "Yvonne Gomez, Jacqueline Lopez, Herb Padilla, and Kevin Montgomery are recognized for 20 to 30 years of service to Pinal County.", "https://www.instagram.com/reel/DhGobgxSM42/"),
    ("X", "December 15, 2026", "The 36th annual Anti-Drug Poster Contest.", "https://x.com/PCAOAZ/status/2133068876854284716"),
    ("Instagram", "December 14, 2026", "A visit to Grand Canyon University to discuss its new law program, planned for Fall 2027.", "https://www.instagram.com/reel/Dg8EngOTyc7/"),
    ("Instagram", "December 4, 2026", "A senior scam prevention presentation in Apache Junction. More presentations are planned each quarter.", "https://www.instagram.com/p/DgiljJOEkW6/"),
    ("Instagram", "December 3, 2026", "RICO funds provide a 3D crime scene scanner for the Eloy Police Department.", "https://www.instagram.com/reel/DggC1IuBWEU/"),
]

KRATOM_NEWS = [
    ("Pinal County attorney visits shops as new restrictions take aim at 7-OH", "AZFamily", "December 18, 2026", "https://www.azfamily.com/2026/12/18/pinal-county-attorney-visits-shops-new-restrictions-take-aim-7-oh/"),
    ("The high cost: What families need to know about kratom", "Arizona Capitol Times", "November 30, 2026", "https://azcapitoltimes.com/news/2026/11/30/the-high-cost-what-families-need-to-know-about-kratom/"),
    ("A warning for parents, as ‘Kratom’ reaches children in Valley schools", "ABC15", "November 19, 2026", "https://www.abc15.com/news/local-news/a-warning-for-parents-as-kratom-reaches-children-in-valley-schools"),
    ("‘People are dying’: Pinal County’s top prosecutor says kratom rules are too weak", "12News", "November 12, 2026", "https://www.12news.com/article/news/local/arizona/pinal-county-top-prosecutor-says-kratom-rules-are-too-weak-arizona/75-7c0fa081-7a1a-4837-bb72-55427031b4d4"),
    ("Pinal County investigators look into addictive synthetic kratom products in smoke shops", "FOX 10 Phoenix", "November 12, 2026", "https://www.fox10phoenix.com/news/pinal-county-investigators-look-addictive-synthetic-kratom-products-smoke-shops"),
    ("Pinal County investigators go undercover to expose synthetic kratom sales at Arizona gas stations", "ABC15", "November 10, 2026", "https://www.abc15.com/news/crime/pinal-county-investigators-go-undercover-to-expose-synthetic-kratom-sales-at-arizona-gas-stations"),
]

NEWS = [
    ("Pinal County attorney to resume work with ICE as legal fight moves north to Maricopa County", "KJZZ Phoenix", "February 20, 2026", "https://www.kjzz.org/politics/2026-02-20/pinal-county-attorney-to-resume-work-with-ice-as-legal-fight-moves-north-to-maricopa-county"),
    ("DUI Murder Conviction: County Attorney Miller Secures Justice", "Pinal Post", "October 25, 2025", "https://pinalpost.com/county-attorney-miller-secures-murder-conviction-after-motorcyclist-dragged-quarter-mile/"),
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
    ("Adult Probation", "https://www.pinalcourtsaz.gov/159/Adult-Probation"),
    ("Clerk of the Superior Court", "https://www.coscpinalcountyaz.gov/"),
    ("Juvenile Probation", "https://www.pinalcourtsaz.gov/204/Juvenile-Court-Services"),
    ("Sheriff’s Office", "https://www.pinal.gov/772/Sheriff"),
    ("Attorney General, Office of Victim Services", "https://www.azag.gov/criminal/victim-services"),
    ("Arizona Coalition for Victim Services", "http://www.azcvs.net/"),
    ("Department of Corrections, Victim Services", "https://corrections.az.gov/victim-services"),
    ("Department of Juvenile Corrections, Victims’ Rights Unit", "https://adjc.az.gov/public-resources/victims-rights-unit"),
    ("Department of Public Safety, Crime Victim Services", "https://www.azdps.gov/services/governmental-services/voca-administration-unit-victims-crime-act"),
    ("Homicide Survivors, Inc.", "https://azhomicidesurvivors.org/"),
    ("Board of Executive Clemency", "https://boec.az.gov/"),
    ("AZPOINT: Protective Order Initiation and Notification Tool", "https://azpoint.azcourts.gov/"),
    ("Office for Victims of Crime", "https://ovc.ojp.gov/"),
    ("National Association of Crime Victim Compensation Boards", "https://nacvcb.org/"),
    ("National Center for Victims of Crime", "https://victimsofcrime.org/"),
]

GALLERY = [
    ("live/podium-f.webp", "Brad Miller, Pinal County Attorney, speaking at an official event outside the courthouse"),
    ("live/portrait.jpg", "Official portrait of Pinal County Attorney Brad Miller with the American and Arizona flags"),
    ("live/presser.jpg", "Brad Miller speaking at a podium bearing the office seal, with a police officer beside him"),
    ("live/eloy.jpg", "Brad Miller with three Eloy police officers in front of the City of Eloy Police badge"),
    ("live/range.jpg", "Brad Miller at an outdoor firing range, wearing an office shirt and hearing protection with a slung rifle"),
    ("live/aj.jpg", "Brad Miller with two Apache Junction police officers under the department"),
    ("live/memorial.jpg", "Two fire truck ladders holding an American flag above the crowd at a Pinal County Sheriff’s Office memorial ceremony"),
    ("live/staff.jpg", "The Pinal County Attorney’s Office team together at an outdoor training range"),
    ("live/academy.jpg", "Brad Miller speaking to residents seated at tables, beside a screen that reads Citizens Academy"),
    ("live/welcome.jpg", "Brad Miller and a guest beside a sign that reads Welcome to the Pinal County Attorney’s Office Citizens Academy"),
    ("live/team.jpg", "Seven members of the Pinal County Attorney’s Office team in office shirts beside a truck decorated to thank veterans"),
    ("live/table.jpg", "Five members of the Pinal County Attorney’s Office team behind an information table with the office seal"),
    ("live/alone.jpg", "You are not alone. Be the light, break the silence. A woman faces a mirror and four Victim Advocates from the office look back at her, beside a purple ribbon."),
    ("live/vets.jpg", "Brad Miller speaking with Army and Air Force veterans at an outdoor gathering beside the American flag"),
    ("live/legion.jpg", "Brad Miller standing with seven members of an American Legion honor guard and their post flag"),
    ("live/coffee.jpg", "Brad Miller, in an office polo shirt, talking with veterans"),
    ("live/hill.jpg", "Brad Miller seated in conversation with Congressman Abraham Hamadeh between Arizona and American flags"),
    ("live/capitol.jpg", "Brad Miller, seen from behind, walking toward the United States Capitol"),
    ("live/sitdown.jpg", "Brad Miller answering questions across a table from a reporter, with a camera light behind them"),
    ("live/interview.jpg", "Brad Miller being interviewed by a local news station"),
    ("live/ktar.jpg", "Brad Miller with two people at the KTAR News studio"),
    ("live/office.jpg", "Brad Miller speaking in his office, with the American flag, Marine Corps emblems, and diplomas behind him"),
    ("live/wall.jpg", "Brad Miller in a navy suit and red tie, standing in front of the Arizona state flag"),
    ("live/trail.jpg", "A sunlit desert trail leading toward the Superstition Mountains"),
    ("live/meet.jpg", "Brad Miller meeting with residents at a community presentation"),
]


def layout(title: str, description: str, body: str, depth: int = 0, current: str = "") -> str:
    p = prefix(depth)
    desktop = []
    for label, path, external in NAV:
        if path == "index.html":
            continue
        current_attr = ' aria-current="page"' if path == current else ""
        desktop.append(f'<a href="{e(href(path, depth))}"{current_attr}>{e(label)}</a>')
    menu_items = []
    for label, path, external in NAV + MORE_NAV:
        extra = ' target="_blank" rel="noopener noreferrer"' if external else ""
        current_attr = ' aria-current="page"' if path == current else ""
        menu_items.append(f'<a href="{e(href(path, depth))}"{extra}{current_attr}>{e(label)}</a>')
    body_class = "home" if current == "index.html" else "inner"
    preload = ""
    if current == "index.html":
        preload = f"""
  <link rel="preload" as="image" href="{p}assets/images/live/plate.jpg" media="(min-width: 760px)">
  <link rel="preload" as="image" href="{p}assets/images/live/plate-m.jpg" media="(max-width: 759px)">
  <link rel="preload" as="image" href="{p}assets/images/live/podium-f.webp" media="(min-width: 760px)">
  <link rel="preload" as="image" href="{p}assets/images/live/podium-f-m.webp" media="(max-width: 759px)">"""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <link rel="icon" href="{p}assets/images/live/seal.webp">
  <link rel="apple-touch-icon" href="{p}assets/images/cropped-PCA-Primary-180x180.png">{preload}
  <link rel="stylesheet" href="{p}css/fonts.css">
  <link rel="stylesheet" href="{p}css/site.css">
  <script>
    (function () {{
      try {{
        var stored = localStorage.getItem("pcao-theme");
        if (stored === "dark") document.documentElement.classList.add("dark");
        if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) document.documentElement.classList.add("js-anim");
      }} catch (e) {{}}
    }})();
  </script>
</head>
<body class="{body_class}">
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <a class="brand" href="{p}index.html" aria-label="Pinal County Attorney home">
      <img src="{p}assets/images/live/seal.webp" alt="" width="42" height="42">
      <span class="brand-name">Pinal County<br>Attorney</span>
    </a>
    <nav class="nav-desktop" aria-label="Primary">
      {''.join(desktop)}
    </nav>
    <div class="header-tools">
      <a class="header-cta" href="{p}victim-services.html">Get help</a>
      <button type="button" class="theme-toggle" data-theme-toggle aria-pressed="false">Dark</button>
      <button type="button" class="menu-toggle" data-menu-toggle aria-expanded="false" aria-controls="mobile-menu">Menu</button>
    </div>
  </header>
  <div id="mobile-menu" class="menu-overlay" hidden>
    <nav aria-label="Site">
      {''.join(menu_items)}
    </nav>
  </div>
  <main id="main" class="site-main">
    {body}
  </main>
  <footer class="site-footer">
    <div class="footer-grid">
      <div>
        <h2>Pinal County Attorney</h2>
        <p style="margin-top:12px">971 N. Jason Lopez Circle<br>Florence, AZ 85132</p>
        <a href="tel:+15208666271">(520) 866-6271</a>
        <a href="mailto:pinalcountyattorney@pinal.gov">pinalcountyattorney@pinal.gov</a>
      </div>
      <div>
        <h2>The Office</h2>
        <a href="{p}press-releases.html">Press &amp; News</a>
        <a href="{p}victim-services.html">Victim Services</a>
        <a href="{e(JOBS_URL)}" target="_blank" rel="noopener noreferrer">Job Opportunities</a>
        <a href="{p}criminal-statistics.html">Criminal Statistics</a>
      </div>
      <div>
        <h2>Contact</h2>
        <a href="mailto:PCAO.Media@pinal.gov">Media: PCAO.Media@pinal.gov</a>
        <a href="tel:+15205177650">(520) 517-7650</a>
        <a href="{p}contact.html">Contact the office</a>
        <a href="{p}privacy-policy.html">Privacy Policy</a>
      </div>
      <div>
        <h2>Follow</h2>
        <a href="https://www.youtube.com/@PCAOAZ" target="_blank" rel="noopener noreferrer">YouTube</a>
        <a href="https://www.instagram.com/PCAOAZ" target="_blank" rel="noopener noreferrer">Instagram</a>
        <a href="https://www.facebook.com/PCAOAZ" target="_blank" rel="noopener noreferrer">Facebook</a>
        <a href="https://x.com/PCAOAZ" target="_blank" rel="noopener noreferrer">X</a>
      </div>
    </div>
    <nav class="footer-links" aria-label="Pinal County">
      <a href="https://www.pinal.gov/157/Departments" target="_blank" rel="noopener noreferrer">Offices &amp; Departments</a>
      <a href="https://www.pinal.gov/374/Board-of-Supervisors" target="_blank" rel="noopener noreferrer">Board of Supervisors</a>
      <a href="https://www.pinal.gov/473/Boards-Commissions" target="_blank" rel="noopener noreferrer">Boards &amp; Commissions</a>
      <a href="https://www.pinal.gov/1335/" target="_blank" rel="noopener noreferrer">Emergency Notifications (PENS)</a>
      <a href="https://www.pinal.gov/293/Public-Records-Request" target="_blank" rel="noopener noreferrer">Public Records Requests</a>
      <a href="https://www.pinal.gov/QuickLinks.aspx?CID=690" target="_blank" rel="noopener noreferrer">County Resources</a>
    </nav>
    <div class="footer-bar">
      <span>In an emergency, call 911.</span>
      <span>© 2026 Pinal County Attorney. All rights reserved.</span>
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
    lead_html = f'<p class="lead">{lead}</p>' if lead else ""
    return f"""
    <section class="page-hero wrap">
      <p class="kicker">{e(kicker)}</p>
      <h1>{heading}</h1>
      {lead_html}
    </section>
    """


def closer(depth: int = 0) -> str:
    p = prefix(depth)
    return f"""
    <section class="closer">
      <div class="wrap">
        <p class="kicker">Contact</p>
        <h2>Contact the office</h2>
        <p>Call, write, or visit the Pinal County Attorney’s Office in Florence. If you are in danger, call 911.</p>
        <div class="closer-grid">
          <div>
            <a href="tel:+15208666271">(520) 866-6271</a>
            <a href="mailto:pinalcountyattorney@pinal.gov">pinalcountyattorney@pinal.gov</a>
            <a href="{MAPS_URL}" target="_blank" rel="noopener noreferrer">971 N. Jason Lopez Circle, Florence, AZ 85132</a>
          </div>
          <div>
            <a class="btn btn-light" href="{p}contact.html">Contact details</a>
          </div>
        </div>
      </div>
    </section>
    """


def press_row(date_label: str, title: str, excerpt: str, url: str, external: bool) -> str:
    extra = ' target="_blank" rel="noopener noreferrer"' if external else ""
    excerpt_html = f"<p>{e(excerpt)}</p>" if excerpt else ""
    return f"""
    <a class="press-row reveal" href="{e(url)}"{extra}>
      <time>{e(date_label)}</time>
      <div>
        <h3>{e(title)}</h3>
        {excerpt_html}
      </div>
    </a>
    """


def build_home(releases: list[dict]) -> None:
    recent = []
    for item in NEW_RELEASES:
        recent.append(press_row(item["date_label"], item["title"], item["excerpt"], item["url"], True))
    by_slug = {r["slug"]: r for r in releases}
    for slug in [
        "pinal-county-attorney-announces-charges-against-man-accused-of-kidnapping-ex-girlfriend-and-fatally-shooting-her-dog",
        "pinal-county-attorney-announces-that-defendant-will-spend-the-rest-of-his-life-in-prison-for-the-double-murder-of-an-unborn-child-and-mother",
    ]:
        r = by_slug[slug]
        recent.append(press_row(r["date_label"], r["title"], r["excerpt"], f"press/{slug}.html", False))
    videos = []
    for series, title, date, url, img in VIDEOS[:3]:
        videos.append(f"""
        <a class="video-card reveal" href="{e(url)}" target="_blank" rel="noopener noreferrer">
          <img src="assets/images/{e(img)}" alt="{e(series)}: {e(title)}">
          <div>
            <p class="series">{e(series)}</p>
            <h3>{e(title)}</h3>
            <p>{e(date)}</p>
          </div>
        </a>
        """)
    body = f"""
    <section class="hero">
      <div class="hero-media">
        <picture>
          <source media="(max-width: 759px)" srcset="assets/images/live/plate-m.jpg">
          <img class="hero-plate" src="assets/images/live/plate.jpg" alt="" width="2880" height="1618" fetchpriority="high">
        </picture>
        <picture>
          <source media="(max-width: 759px)" srcset="assets/images/live/podium-f-m.webp">
          <img class="hero-figure" src="assets/images/live/podium-f.webp" alt="Brad Miller, Pinal County Attorney, speaking at an official event outside the courthouse" width="2880" height="1618" fetchpriority="high">
        </picture>
      </div>
      <div class="hero-shade"></div>
      <div class="hero-content">
        <div>
          <p class="hero-kicker">Brad Miller, Pinal County</p>
          <h1>County <em>Attorney</em></h1>
        </div>
        <div>
          <p class="hero-copy">Protecting your way of life. The office seeks the fair and impartial administration of justice for all.</p>
          <div class="hero-actions">
            <a class="btn btn-gold" href="victim-services.html">Help for victims of crime</a>
            <a class="btn btn-ghost" href="contact.html">Contact the office</a>
          </div>
        </div>
      </div>
    </section>
    <section class="intro-band">
      <div class="wrap intro-grid">
        <div>
          <p class="kicker">About the office</p>
          <h2>Protecting your way of life</h2>
        </div>
        <div>
          <p class="commitment">At the Pinal County Attorney’s Office (PCAO), our commitment to you is that we will seek the fair and impartial administration of justice for all by treating each case with the individualized attention and respect that it deserves.</p>
          <p style="margin-top:24px"><a class="btn btn-primary" href="about-the-office.html">About the office</a></p>
        </div>
      </div>
    </section>
    <section class="section" style="padding-top:0">
      <div class="wrap">
        <div class="action-grid">
          <a class="action-card reveal" href="victim-services.html"><strong>Victim Services</strong><span>Outlining the services and resources available to help you navigate the criminal justice process and begin the journey toward healing.</span><em>Get help</em></a>
          <a class="action-card reveal" href="contact.html"><strong>Contact</strong><span>Call, email, or visit the office in Florence.</span><em>Reach the office</em></a>
          <a class="action-card reveal" href="press-releases.html"><strong>Press</strong><span>Read recent releases, videos, and news from the office.</span><em>Open the newsroom</em></a>
          <a class="action-card reveal" href="{e(JOBS_URL)}" target="_blank" rel="noopener noreferrer"><strong>Careers</strong><span>Pinal County offers multiple job opportunities and values the contributions, professionalism, and personal growth of its employees.</span><em>See open jobs</em></a>
        </div>
      </div>
    </section>
    <section class="section" style="padding-top:0">
      <div class="wrap split">
        <figure class="portrait">
          <img src="assets/images/live/portrait.jpg" alt="Official portrait of Pinal County Attorney Brad Miller with the American and Arizona flags">
        </figure>
        <div>
          <p class="kicker">Serving with distinction</p>
          <h2 style="font-size:clamp(2.2rem,4vw,3.6rem);margin-top:10px">Your Pinal County Attorney</h2>
          <p class="lead" style="margin-top:16px">Brad Miller is the elected public prosecutor for Pinal County. Representing the State of Arizona, the County Attorney prosecutes persons reasonably suspected of committing public offenses. The County Attorney also acts as the legal advisor to the Board of Supervisors, defends the County against lawsuits, and may provide civil legal services to another county or political subdivision upon request.</p>
          <dl class="fact-list">
            <div><dt>In office since</dt><dd>January 2025</dd></div>
            <div><dt>Office</dt><dd>Florence, Arizona</dd></div>
            <div><dt>Military service</dt><dd>Marine Corps Reserve</dd></div>
            <div><dt>Authority</dt><dd>Arizona Revised Statutes, Title 11, Chapter 3, Article 6</dd></div>
          </dl>
          <p style="margin-top:24px"><a class="btn btn-secondary" href="about-brad-miller.html">About Brad Miller</a></p>
        </div>
      </div>
    </section>
    <section class="stats-band">
      <div class="wrap">
        <p class="kicker">Public data</p>
        <h2 style="font-size:clamp(2.4rem,5vw,4.4rem);margin-top:10px">2026 crime statistics</h2>
        <p class="lead" style="margin-top:16px">See how many cases came to our office in 2026, January through November, by type of crime, month, and law enforcement agency.</p>
        <div class="stat-grid three">
          <article class="stat-card"><strong data-count="28">28</strong><span>Homicides</span></article>
          <article class="stat-card"><strong data-count="93">93</strong><span>Sex crimes</span></article>
          <article class="stat-card"><strong data-count="1491">1,491</strong><span>Vehicular crimes</span></article>
        </div>
        <p style="margin-top:28px"><a class="btn btn-light" href="criminal-statistics.html">Explore the statistics</a></p>
      </div>
    </section>
    <section class="section">
      <div class="wrap feature-grid">
        <figure class="photo-card reveal">
          <img src="assets/images/live/alone.jpg" alt="Domestic Violence Awareness Month poster. You are not alone. Be the light, break the silence. A woman faces a mirror and four Victim Advocates from the office look back at her, beside a purple ribbon and the office seal.">
          <figcaption>In the mirror: our Victim Advocates</figcaption>
        </figure>
        <div class="feature-copy">
          <p class="kicker">Support for victims of crime</p>
          <h2>Victim Services</h2>
          <p class="lead">Outlining the services and resources available to help you navigate the criminal justice process and begin the journey toward healing.</p>
          <p style="margin-top:24px"><a class="btn btn-primary" href="victim-services.html">Get help</a></p>
        </div>
      </div>
      <div class="wrap feature-grid reverse" style="margin-top:56px">
        <div class="feature-copy">
          <p class="kicker">Careers</p>
          <h2>Job Opportunities</h2>
          <p class="lead">Pinal County offers multiple job opportunities and values the contributions, professionalism, and personal growth of its employees.</p>
          <p style="margin-top:24px"><a class="btn btn-secondary" href="{e(JOBS_URL)}" target="_blank" rel="noopener noreferrer">See open jobs</a></p>
        </div>
        <div class="photo-pair">
          <figure class="photo-card reveal"><img src="assets/images/live/table.jpg" alt="Five members of the Pinal County Attorney’s Office team behind an information table with the office seal"></figure>
          <figure class="photo-card reveal"><img src="assets/images/live/team.jpg" alt="Seven members of the Pinal County Attorney’s Office team in office shirts beside a truck decorated to thank veterans"></figure>
        </div>
      </div>
    </section>
    <section class="section" style="padding-top:0">
      <div class="wrap">
        <div class="section-head">
          <div>
            <p class="kicker">In the county</p>
            <h2>With law enforcement across Pinal County</h2>
          </div>
        </div>
        <div class="photo-grid">
          <figure class="photo-card reveal"><img src="assets/images/live/eloy.jpg" alt="Brad Miller with three Eloy police officers in front of the City of Eloy Police badge"><figcaption>With the Eloy Police Department</figcaption></figure>
          <figure class="photo-card reveal"><img src="assets/images/live/range.jpg" alt="Brad Miller at an outdoor firing range, wearing an office shirt and hearing protection with a slung rifle"><figcaption>At the range</figcaption></figure>
          <figure class="photo-card reveal"><img src="assets/images/live/aj.jpg" alt="Brad Miller with two Apache Junction police officers under the department's tent"><figcaption>With the Apache Junction Police Department</figcaption></figure>
          <figure class="photo-card wide reveal"><img src="assets/images/live/memorial.jpg" alt="Two fire truck ladders holding an American flag above the crowd at a Pinal County Sheriff’s Office memorial ceremony"><figcaption>Pinal County Sheriff’s Office memorial ceremony, 2025</figcaption></figure>
        </div>
      </div>
    </section>
    <section class="section" style="padding-top:0">
      <div class="wrap">
        <div class="section-head">
          <div>
            <p class="kicker">Newsroom</p>
            <h2>Recent press releases</h2>
          </div>
          <a class="btn btn-secondary" href="press-releases.html">View all press releases</a>
        </div>
        <div class="press-list">{''.join(recent)}</div>
      </div>
    </section>
    <section class="section" style="padding-top:0">
      <div class="wrap">
        <div class="section-head">
          <div>
            <p class="kicker">Watch</p>
            <h2>Latest videos</h2>
          </div>
          <a class="btn btn-secondary" href="https://www.youtube.com/@PCAOAZ" target="_blank" rel="noopener noreferrer">All videos on YouTube</a>
        </div>
        <div class="video-grid">{''.join(videos)}</div>
      </div>
    </section>
    {closer(0)}
    """
    write(ROOT / "index.html", layout("Pinal County Attorney's Office | Brad Miller, County Attorney", "Official website of the Pinal County Attorney's Office in Florence, Arizona. Help for crime victims, press releases, crime statistics and contact information.", body, 0, "index.html"))


def build_about() -> None:
    values = [
        ("Honor", "Upholding integrity, respect, and ethical conduct in all actions, maintaining a steadfast commitment to truth, dignity, and principled behavior."),
        ("Boldness", "The fearless initiative to take decisive action, embrace challenges, and pursue transformative goals with confidence and determination."),
        ("Justice", "The commitment to fairness and moral rightness, ensuring equitable treatment, protecting victim rights, and promoting truth through impartial and ethical decisions."),
        ("Service", "The selfless dedication to supporting and uplifting others, prioritizing community needs and fostering well-being through compassionate and impactful actions."),
        ("Fairness", "The practice of treating all individuals impartially and equally, ensuring decisions and actions are just, unbiased, and respectful of diverse perspectives."),
        ("Bravery", "The courage to confront fear, danger, or adversity with resilience and conviction, standing firm in defense of what is right and inspiring others through bold action."),
    ]
    cards = "".join(f'<article class="value-card reveal"><h2>{e(name)}</h2><p>{e(text)}</p></article>' for name, text in values)
    body = page_hero("About the office", "Mission Statement", "Our mission is to uphold justice, embody courage, and dedicate ourselves to selfless service, fostering an office where fairness prevails, bravery inspires, and communities thrive through compassionate action.")
    body += f"""
    <section class="page-section wrap">
      <p class="kicker">What we stand for</p>
      <div class="value-grid" style="margin-top:22px">{cards}</div>
    </section>
    <section class="page-section wrap">
      <div class="photo-grid">
        <figure class="photo-card"><img src="assets/images/live/staff.jpg" alt="The Pinal County Attorney’s Office team together at an outdoor training range"><figcaption>The team at an outdoor training range</figcaption></figure>
        <figure class="photo-card"><img src="assets/images/live/academy.jpg" alt="Brad Miller speaking to residents seated at tables, beside a screen that reads Citizens Academy"><figcaption>Brad Miller speaks at the Citizens Academy</figcaption></figure>
        <figure class="photo-card"><img src="assets/images/live/welcome.jpg" alt="Brad Miller and a guest beside a sign that reads Welcome to the Pinal County Attorney’s Office Citizens Academy"><figcaption>Welcoming guests to the Citizens Academy</figcaption></figure>
      </div>
      <div class="prose" style="margin-top:36px">
        <h2>Citizens Academy</h2>
        <p>Residents joined Brad Miller at the office’s Citizens Academy on October 10, 2026, for a look inside the mission of the Pinal County Attorney’s Office.</p>
        <h2>Serving Pinal County Since 1875</h2>
        <p>Headquartered in Florence, the Pinal County Attorney’s Office has been serving the community since the founding of Pinal County on February 1, 1875.</p>
        <p>The official organizational chart shows the structure and reporting relationships across our departments.</p>
        <p><a class="btn btn-primary" href="org-chart.html">View org chart</a></p>
        <h2>In the Community</h2>
        <p>Brad Miller and the office spend time with the veterans, neighbors, and local organizations who make Pinal County home.</p>
      </div>
      <div class="photo-grid" style="margin-top:28px">
        <figure class="photo-card"><img src="assets/images/live/vets.jpg" alt="Brad Miller speaking with Army and Air Force veterans at an outdoor gathering beside the American flag"><figcaption>Talking with veterans</figcaption></figure>
        <figure class="photo-card"><img src="assets/images/live/legion.jpg" alt="Brad Miller standing with seven members of an American Legion honor guard and their post flag"><figcaption>With an American Legion honor guard from Florence</figcaption></figure>
      </div>
    </section>
    {closer(0)}
    """
    write(ROOT / "about-the-office.html", layout("About the Pinal County Attorney's Office | Florence, Arizona", "Mission, values, and community work of the Pinal County Attorney's Office.", body, 0, "about-the-office.html"))


def build_bio() -> None:
    body = page_hero("Your Pinal County Attorney", "Brad Miller", "Brad Miller has served as Pinal County Attorney since January 2025. Based in Florence, Arizona, he is an experienced trial attorney and a lieutenant colonel in the Marine Corps Reserve, with a career that spans both legal practice and military service.")
    body += """
    <section class="page-section wrap bio-grid">
      <img src="assets/images/live/portrait.jpg" alt="Official portrait of Brad Miller" style="border-radius:24px">
      <div class="prose">
        <h2>Early Career</h2>
        <p>Starting his legal career in 2007, Brad initially worked as a Tax Associate Attorney at Helm, Livesay, Worthington, Ltd., where he specialized in property tax matters for Maricopa County.</p>
        <p>From 2008 to 2017, he served in the Special Victims Unit of the Maricopa County Attorney’s Office, where he prosecuted high-profile cases involving sexual crimes, securing numerous jury verdicts and receiving the Justice Achievement Award for seven consecutive lifetime convictions.</p>
        <h2>Private Practice</h2>
        <p class="award">Top 10 Defense Verdicts, State Bar of Arizona, 2019</p>
        <p>In 2017, Brad founded his own law firm, Brad Miller Law Office, where he handled civil litigation and criminal defense. In 2019, the State Bar of Arizona recognized his work with an award for one of the Top 10 Defense Verdicts. Notable achievements include successful jury verdicts in complex federal cases, significant settlements, and pro bono work for veterans and educational institutions in Phoenix.</p>
        <h2>United States Marine Corps</h2>
        <p>Parallel to his civilian legal career, Brad has served in the United States Marine Corps since 2010. He is Headquarters Detachment Commander for 4th Civil Affairs Group. He has also served as Staff Judge Advocate for 4th Marine Division, based in New Orleans, Louisiana, and has provided legal advice on rules of engagement, the law of war, and policy in ethics, financial management, and risk assessment.</p>
        <p>Brad Miller continues to serve both his country and his community, balancing his roles as County Attorney and Marine Corps officer.</p>
        <h2>Education</h2>
        <p>Bachelor of Science in Business with a focus on Finance, Liberty University, 2004</p>
        <p>Juris Doctor, Liberty University School of Law, 2007</p>
        <p>Officer Candidates School, The Basic School, and the Command and Staff College at Marine Corps University</p>
      </div>
    </section>
    <section class="page-section wrap">
      <div class="photo-grid">
        <figure class="photo-card"><img src="assets/images/live/coffee.jpg" alt="Brad Miller, in an office polo shirt, talking with veterans"><figcaption>Speaking with veterans</figcaption></figure>
        <figure class="photo-card"><img src="assets/images/live/hill.jpg" alt="Brad Miller seated in conversation with Congressman Abraham Hamadeh between Arizona and American flags"><figcaption>Meeting with Congressman Abraham Hamadeh</figcaption></figure>
        <figure class="photo-card"><img src="assets/images/live/capitol.jpg" alt="Brad Miller, seen from behind, walking toward the United States Capitol"><figcaption>Walking toward the U.S. Capitol</figcaption></figure>
      </div>
    </section>
    """
    write(ROOT / "about-brad-miller.html", layout("Brad Miller, Pinal County Attorney | Biography", "Biography of Pinal County Attorney Brad Miller.", body, 0, "about-brad-miller.html"))


def build_org() -> None:
    body = page_hero("Pinal County Attorney's Office", "Organizational Chart", "For the Pinal County Attorney’s Office")
    body += """
    <section class="page-section wrap">
      <div class="office-list">
        <article class="office-row"><h3>County Attorney</h3><p><strong>Brad Miller</strong></p></article>
        <article class="office-row"><h3>Assistant to County Attorney</h3><p><strong>Teryn Rice</strong></p></article>
      </div>
      <h2 style="margin:48px 0 8px;font-size:2rem">Reporting directly to the County Attorney</h2>
      <div class="office-list">
        <article class="office-row"><h3>Chief Deputy County Attorney</h3><p><strong>William Wallace</strong></p></article>
        <article class="office-row"><h3>Chief of Staff</h3><p><strong>Jeremiah Brosowske</strong></p></article>
        <article class="office-row"><h3>Public Information Officer</h3><p><strong>Christy Kelly</strong></p></article>
      </div>
      <h2 style="margin:48px 0 8px;font-size:2rem">Reporting directly to the Chief Deputy County Attorney</h2>
      <div class="office-list">
        <article class="office-row"><h3>Civil Division</h3><p></p></article>
        <article class="office-row"><h3>Criminal Division</h3><p>Major Offenders<br>Vehicular Crimes<br>Community Based Prosecution<br>Juvenile &amp; Specialty<br>Special Victims Unit</p></article>
        <article class="office-row"><h3>Investigations Division</h3><p><strong>Chris Lapre</strong><br>Chief of Investigations</p></article>
        <article class="office-row"><h3>Victim Services</h3><p></p></article>
        <article class="office-row"><h3>Diversion</h3><p></p></article>
      </div>
    </section>
    """
    write(ROOT / "org-chart.html", layout("Organizational Chart | Pinal County Attorney's Office", "Organization chart for the Pinal County Attorney's Office.", body, 0, "org-chart.html"))


def build_victim() -> None:
    body = page_hero("Support for victims of crime", "Victim Services", "The Pinal County Attorney’s Office strives to ensure that victims of crime are treated with fairness, respect, and dignity through its Victim Services programs.")
    body += """
    <section class="page-section wrap">
      <p class="quick-exit"><span>If you need to leave this page quickly, use this button.</span><a href="https://www.google.com/" rel="noopener noreferrer">Leave this page quickly</a></p>
      <div class="two-col" style="margin-top:28px">
        <div class="prose">
          <p>The office is staffed with victim advocates and legal assistants dedicated to ensuring victims’ rights are upheld and assisting victims of crime in navigating the criminal and juvenile justice systems.</p>
          <p>If you are in immediate danger, call <a href="tel:911">911</a>.</p>
        </div>
        <div class="info-card">
          <p class="series">Speak with a victim advocate</p>
          <h2><a href="tel:+15208666813">(520) 866-6813</a></h2>
          <p>Toll-free: <a href="tel:+18002086897">1 (800) 208-6897</a>, ext. 6813</p>
        </div>
      </div>
      <p class="todo" style="margin-top:24px"><strong>TODO:</strong> The current PCAO website publishes Victim Services phone numbers, but it does not publish a separate Victim Services email, office hours, or street address.</p>
      <figure class="photo-card" style="margin-top:28px">
        <img src="assets/images/live/alone.jpg" alt="You are not alone. Be the light, break the silence. A woman faces a mirror and four Victim Advocates from the office look back at her, beside a purple ribbon.">
        <figcaption>In the mirror: our Victim Advocates</figcaption>
      </figure>
      <div class="prose" style="margin-top:36px">
        <h2>How an Advocate Can Help You</h2>
        <ul>
          <li>Informing you of your rights</li>
          <li>Explaining court processes and the roles of other parties</li>
          <li>Obtaining your input regarding the case</li>
          <li>Accompanying you to court</li>
          <li>Notifying you of hearings, proceedings, and case outcomes</li>
          <li>Providing referrals to services</li>
          <li>Assisting with claims for restitution and victim compensation</li>
          <li>Arranging a Court Facility Dog for comfort and support</li>
          <li>Assisting with Orders of Protection or Injunctions Against Harassment</li>
        </ul>
        <h2>Advocate Role</h2>
        <p>Victim advocates are trained professionals who assist and support victims of crime. The primary role of the advocate is to provide emotional support and assistance during the criminal justice process, while ensuring that the victim’s voice is heard. The advocate serves as a liaison between the victim and the prosecutor.</p>
        <p>Before charges are formally filed against a suspect, please speak with the reporting law enforcement agency for updates on the incident. After charges are formally filed, a victim advocate is assigned to assist you with your case.</p>
        <p><a href="https://www.pinal.gov/1686/Advocate-Role" target="_blank" rel="noopener noreferrer">Full page on pinal.gov</a></p>
        <h2>Victim Rights at Court</h2>
        <p>Cases that have charges approved fall into one of two categories: felony or misdemeanor. Felony charges are heard in Superior Court. Misdemeanor charges are filed in Justice Court. You are not required to attend court unless you receive a subpoena. Your rights include the right to:</p>
        <ul>
          <li>Be present at any court proceeding the defendant has a right to attend. <a href="https://www.azleg.gov/ars/13/04420.htm" target="_blank" rel="noopener noreferrer">ARS 13-4420</a> &amp; <a href="https://www.azleg.gov/ars/8/00400.htm" target="_blank" rel="noopener noreferrer">8-400</a></li>
          <li>Be accompanied by a support person, unless that person is a witness in the case</li>
          <li>Make a statement when the court considers the defendant’s release, a change of plea, or sentencing. <a href="https://www.azleg.gov/ars/13/04428.htm" target="_blank" rel="noopener noreferrer">ARS 13-4428</a> &amp; <a href="https://www.azleg.gov/ars/8/00407.htm" target="_blank" rel="noopener noreferrer">8-407</a></li>
          <li>Have safeguards that minimize contact with the defendant. <a href="https://www.azleg.gov/ars/13/04431.htm" target="_blank" rel="noopener noreferrer">ARS 13-4431</a> &amp; <a href="https://www.azleg.gov/ars/8/00410.htm" target="_blank" rel="noopener noreferrer">8-410</a></li>
          <li>Keep your address, phone numbers, and place of employment out of your testimony, unless you consent or the court finds a compelling need. <a href="https://www.azleg.gov/ars/13/04434.htm" target="_blank" rel="noopener noreferrer">ARS 13-4434</a> &amp; <a href="https://www.azleg.gov/ars/8/00413.htm" target="_blank" rel="noopener noreferrer">8-413</a></li>
          <li>Ask the prosecutor to have the court reconsider the defendant’s release. <a href="https://www.azleg.gov/ars/13/04432.htm" target="_blank" rel="noopener noreferrer">ARS 13-4432</a> &amp; <a href="https://www.azleg.gov/ars/8/00411.htm" target="_blank" rel="noopener noreferrer">8-411</a></li>
          <li>Have appropriate action taken to ensure a speedy trial. <a href="https://www.azleg.gov/ars/13/04435.htm" target="_blank" rel="noopener noreferrer">ARS 13-4435</a> &amp; <a href="https://www.azleg.gov/ars/8/00414.htm" target="_blank" rel="noopener noreferrer">8-414</a></li>
        </ul>
        <p><a href="https://www.pinal.gov/1689/Victim-Rights-at-Court" target="_blank" rel="noopener noreferrer">Full page on pinal.gov</a></p>
        <h2>Explanation of Court Hearings</h2>
        <p>Adult criminal justice system and juvenile court system. In the adult system, these are the hearings you may hear about. Cases in Early Disposition Court move faster, and the same rights may apply at any hearing.</p>
        <p><strong>Initial appearance.</strong> If the suspect is in custody, the judge explains the charges and sets release conditions. You have a right to be notified, present, and heard.</p>
        <p><strong>Grand jury or preliminary hearing.</strong> A grand jury, or a judge at a preliminary hearing, decides whether there is probable cause. Grand jury hearings are closed. You may attend a preliminary hearing.</p>
        <p><strong>Arraignment.</strong> The defendant is formally advised of the charges and of their rights. The court usually enters a “not guilty” plea.</p>
        <p><strong>Pretrial conference.</strong> A plea agreement, a trial date, release conditions, or pending motions may be addressed. These hearings are often rescheduled.</p>
        <p><strong>Trial.</strong> Only a small percentage of cases go to trial. You have the right to be present throughout, whether or not you testify.</p>
        <p><strong>Sentencing.</strong> You may give a written or oral victim impact statement and ask the court to order restitution.</p>
        <p><a href="https://www.pinal.gov/1690/Explanation-of-Court-Hearings" target="_blank" rel="noopener noreferrer">Full page on pinal.gov</a></p>
        <h2>Restitution</h2>
        <p>Restitution is paid to a victim after an economic loss incurred as a direct result of the crime. It may include medical expenses, mental health counseling, funeral costs, stolen or damaged property, lost wages, and travel expenses. It cannot cover pain and suffering or legal or attorney fees.</p>
        <p>Arizona law requires a person convicted of a crime to pay restitution for out-of-pocket losses. The judge sets the amount at sentencing or at a restitution hearing, and the Clerk of the Court sends payments to you. Your advocate can help you complete the notarized Victim Loss Statement.</p>
        <p><a href="https://www.pinal.gov/1683/Restitution" target="_blank" rel="noopener noreferrer">Full page on pinal.gov</a></p>
        <h2>Victim Compensation Program</h2>
        <p>A reimbursement program for victims of reported crimes who are physically or mentally harmed. No charges or conviction are required, but law enforcement must provide enough information to substantiate that a crime occurred. The Crime Victim Compensation Board decides eligibility. Applications must be submitted within two years of the crime or its discovery. The total award limit is $25,000.</p>
        <ul>
          <li>Medical and dental care up to $25,000</li>
          <li>Loss of wages up to $25,000</li>
          <li>Funeral expenses up to $10,000</li>
          <li>Mental health counseling up to $5,000</li>
          <li>Travel to court, medical, or mental health appointments up to $2,000</li>
          <li>Crime scene cleanup, for homicide, sexual assault, and aggravated assault only, up to $2,000</li>
        </ul>
        <p>To qualify, the crime must have happened in Pinal County and been reported to law enforcement within 72 hours, and you must cooperate with the investigation and prosecution. The state program may allow a later report or application when there is good cause for the delay. Other conditions apply. Stolen property, pain and suffering, attorney’s fees, and expenses already paid by insurance are not covered.</p>
        <p><a href="https://www.pinal.gov/DocumentCenter/View/22220/Crime-Victim-Compensation-Application-PDF" target="_blank" rel="noopener noreferrer">Crime Victim Compensation Application (PDF)</a></p>
        <p><a href="https://www.pinal.gov/1710/Crime-Victim-Compensation-Program" target="_blank" rel="noopener noreferrer">Full page on pinal.gov</a></p>
        <h2>Forms &amp; Surveys</h2>
        <p>Downloadable forms such as victim impact statements, surveys, and other documents.</p>
        <h3>Impact and loss statements</h3>
        <ul>
          <li><a href="https://www.pinal.gov/DocumentCenter/View/22214/Criminal-Victim-Impact-Statement-PDF" target="_blank" rel="noopener noreferrer">Criminal Victim Impact Statement (PDF)</a></li>
          <li><a href="https://www.pinal.gov/DocumentCenter/View/28041/Juvenile-Victim-Impact-Statement-PDF" target="_blank" rel="noopener noreferrer">Juvenile Victim Impact Statement (PDF)</a></li>
          <li><a href="https://www.pinal.gov/DocumentCenter/View/22212/Criminal-Victim-Loss-Statement-PDF" target="_blank" rel="noopener noreferrer">Criminal Victim Loss Statement (PDF)</a></li>
          <li><a href="https://www.pinal.gov/DocumentCenter/View/22215/Juvenile-Victim-Loss-Statement-PDF" target="_blank" rel="noopener noreferrer">Juvenile Victim Loss Statement (PDF)</a></li>
        </ul>
        <h3>Notification after conviction or adjudication</h3>
        <ul>
          <li><a href="https://www.pinal.gov/DocumentCenter/View/22217/Post-Conviction-Notification-Request---Probation-PDF" target="_blank" rel="noopener noreferrer">Adult: probation (PDF)</a></li>
          <li><a href="https://www.pinal.gov/DocumentCenter/View/22216/Post-Conviction-Notification-Request-Prison---Probation-PDF" target="_blank" rel="noopener noreferrer">Adult: prison and probation (PDF)</a></li>
          <li><a href="https://www.pinal.gov/DocumentCenter/View/22219/Post-Adjudication-Juvenile-Probation-PDF" target="_blank" rel="noopener noreferrer">Juvenile: probation (PDF)</a></li>
          <li><a href="https://www.pinal.gov/DocumentCenter/View/22218/Post-Adjudication-Juvenile-DOJC-Probation-PDF" target="_blank" rel="noopener noreferrer">Juvenile: corrections and probation (PDF)</a></li>
        </ul>
        <h3>Surveys</h3>
        <ul>
          <li><a href="https://forms.pinal.gov/ng/fa/VictimSatisfactionSurvey" target="_blank" rel="noopener noreferrer">Victim Satisfaction Survey</a></li>
          <li><a href="https://forms.pinal.gov/ng/fa/VictimCompensationSurvey" target="_blank" rel="noopener noreferrer">Crime Victim Compensation Survey</a></li>
        </ul>
        <p><a href="https://www.pinal.gov/1691/Forms-and-Surveys" target="_blank" rel="noopener noreferrer">All forms on pinal.gov</a></p>
        <h2>Investigations &amp; Seizures of Property</h2>
        <p>When law enforcement becomes involved, officers document the incident and may investigate. Police interview witnesses, preserve evidence, and send their reports to our office for charging review. The investigating agency must also explain your rights, tell you whether the suspect is in custody, notify you of the initial appearance, and tell you about emergency and support services. <a href="https://www.azleg.gov/ars/13/04405.htm" target="_blank" rel="noopener noreferrer">ARS 13-4405</a> &amp; <a href="https://www.azleg.gov/ars/8/00386.htm" target="_blank" rel="noopener noreferrer">8-386</a></p>
        <p>Property may be seized during an investigation. In many cases it is returned in a timely manner. Sometimes it cannot be released until the case concludes, and the police or prosecutor will tell you why. <a href="https://www.azleg.gov/ars/13/04429.htm" target="_blank" rel="noopener noreferrer">ARS 13-4429</a> &amp; <a href="https://www.azleg.gov/ars/8/00408.htm" target="_blank" rel="noopener noreferrer">8-408</a></p>
        <p><a href="https://www.pinal.gov/1688/Investigations-Seizure-of-Property" target="_blank" rel="noopener noreferrer">Full page on pinal.gov</a></p>
        <h2>County Attorney Role</h2>
        <p>Once the law enforcement agency submits the results of its investigation to the Pinal County Attorney’s Office, a Deputy County Attorney (DCA) will review the police report and evidence. The DCA then makes a decision as to whether the case meets the standard required by the “special responsibilities of a prosecutor” ethical rule, which is a “reasonable likelihood of conviction at trial.”</p>
        <p>The DCA has several different options at this point. The DCA can decline charges but request that the law enforcement agency conduct further investigation. This means the DCA submits a request for specific tasks to be completed by the law enforcement agency. Once the requests are completed, the law enforcement agency could resubmit the case to the DCA. How each law enforcement agency prioritizes and completes follow-up work is at its discretion.</p>
        <p>The DCA could also elect to decline or dismiss charges under this ethical rule. The victim has a right to confer with the DCA prior to any final charging decisions.</p>
        <p>Should the DCA decide not to prosecute the case, the listed victim(s) will be advised of their right to speak with the prosecutor prior to the decision becoming final pursuant to ARS <a href="https://www.azleg.gov/ars/13/04408.htm" target="_blank" rel="noopener noreferrer">13-4408 (B)</a> &amp; <a href="https://www.azleg.gov/ars/8/00389.htm" target="_blank" rel="noopener noreferrer">8-389</a> (Pretrial notice) and <a href="https://www.azleg.gov/ars/13/04419.htm" target="_blank" rel="noopener noreferrer">13-4419</a> &amp; <a href="https://www.azleg.gov/ars/8/00399.htm" target="_blank" rel="noopener noreferrer">8-399</a> (Victim conference with prosecuting attorney).</p>
        <p>The victim also has the right to confer with the DCA if a plea agreement is offered pursuant to ARS <a href="https://www.azleg.gov/ars/13/04419.htm" target="_blank" rel="noopener noreferrer">13-4419</a> &amp; <a href="https://www.azleg.gov/ars/8/00399.htm" target="_blank" rel="noopener noreferrer">8-399</a> (Victim conference with prosecuting attorney) and <a href="https://www.azleg.gov/ars/13/04423.htm" target="_blank" rel="noopener noreferrer">13-4423</a> &amp; <a href="https://www.azleg.gov/ars/8/00403.htm" target="_blank" rel="noopener noreferrer">8-403</a> (Plea negotiation proceedings). Although the victim has the right to confer with the DCA prior to any final charging decisions or plea agreements, the victim does not have the authority to direct the prosecution of the case. Decisions regarding the charging of the case, dismissals, diversion, and plea agreements are at the discretion of the assigned DCA.</p>
        <h2>Victim Services FAQs</h2>
        <p><strong>What can I do if the defendant is harassing me?</strong> If you are in immediate danger, call 911. If the judge ordered no contact and the defendant is still contacting you, notify your local law enforcement agency and your assigned victim advocate at (520) 866-6813 or 1 (800) 208-6897, ext. 6813. If you have not already done so, we encourage you to obtain an <a href="https://azpoint.azcourts.gov/" target="_blank" rel="noopener noreferrer">Order of Protection or Injunction Against Harassment</a>. If the defendant violates the release conditions or the order, the Deputy County Attorney may ask the court to revoke their release.</p>
        <p><strong>How will I receive information on my case?</strong> Once the case is charged, a victim advocate is assigned and you are mailed an initial contact packet with the case number, the charges, the defendant’s name, and your advocate’s contact information. It also contains the Victim Loss Statement and Victim Impact Statement forms. You may choose to receive notifications by mail or email. If you move or change your number, please tell us.</p>
        <p><strong>Are all victims’ rights automatic?</strong> Many are. Some are available only upon request. You can opt in at any time by contacting Victim Services. <a href="https://www.azleg.gov/ars/13/04402.htm" target="_blank" rel="noopener noreferrer">ARS 13-4402</a> &amp; <a href="https://www.azleg.gov/ars/8/00383.htm" target="_blank" rel="noopener noreferrer">8-383</a>, <a href="https://www.azleg.gov/ars/13/04417.htm" target="_blank" rel="noopener noreferrer">13-4417</a> &amp; <a href="https://www.azleg.gov/ars/8/00398.htm" target="_blank" rel="noopener noreferrer">8-398</a></p>
        <p><strong>Can I drop the charges?</strong> You may provide input, and you have the right to confer with the prosecutor. The decision to file or dismiss charges is at the discretion of the Deputy County Attorney.</p>
        <p><strong>How do I give input on a case?</strong> You can give an oral statement, a written statement, or digital or audio media. You may complete a Victim Impact Statement, address the court on release conditions, plea agreements, and sentencing, or have your advocate read a statement on your behalf. <a href="https://www.azleg.gov/ars/13/04428.htm" target="_blank" rel="noopener noreferrer">ARS 13-4428</a> &amp; <a href="https://www.azleg.gov/ars/8/00407.htm" target="_blank" rel="noopener noreferrer">8-407</a></p>
        <p><strong>What should my Victim Impact Statement include?</strong> Describe the psychological, emotional, economic, or physical harm directly related to the crime. You may also include sentencing recommendations, your opinion on restitution, whether you have applied for or received compensation, and anything else you believe the court should consider.</p>
        <p><strong>Why was my case continued?</strong> Heavy court calendars, conflicts in schedules, and statutes related to court processes and discovery can all delay a case. The Deputy County Attorney does their best to reduce continuances, but they are sometimes unavoidable.</p>
        <p><strong>How can I get a copy of the police report?</strong> A victim of a Part I crime under the statewide uniform crime reporting program has the right to one copy of the police report from the investigating law enforcement agency at no charge. <a href="https://www.azleg.gov/ars/39/00127.htm" target="_blank" rel="noopener noreferrer">ARS 39-127</a></p>
        <p><strong>What is the difference between a declination and a dismissal?</strong> A declination is a decision not to charge a case. A dismissal happens after a case has been charged. In both, you will be advised of your right to speak with the prosecutor before the decision becomes final.</p>
        <p><strong>The defendant has been sentenced. What happens now?</strong> Within 15 days, Victim Services will send you notice of the sentence and a notification request form. To keep receiving updates on custody, probation, hearings, and appeals, complete the form and return it to each agency listed. <a href="https://www.azleg.gov/ars/13/04417.htm" target="_blank" rel="noopener noreferrer">ARS 13-4417</a>, <a href="https://www.azleg.gov/ars/13/04411.htm" target="_blank" rel="noopener noreferrer">13-4411</a> &amp; <a href="https://www.azleg.gov/ars/8/00392.htm" target="_blank" rel="noopener noreferrer">8-392</a></p>
        <p><a href="https://www.pinal.gov/1708/Victim-Services-FAQs" target="_blank" rel="noopener noreferrer">All FAQs on pinal.gov</a></p>
      </div>
    </section>
    """
    write(ROOT / "victim-services.html", layout("Victim Services | Pinal County Attorney's Office", "Victim services, rights, and resources from the Pinal County Attorney's Office.", body, 0, "victim-services.html"))


def build_press_index(releases: list[dict]) -> None:
    items = [press_row(item["date_label"], item["title"], item["excerpt"], item["url"], True) for item in NEW_RELEASES]
    for r in releases:
        items.append(press_row(r["date_label"], r["title"], r["excerpt"], f"press/{r['slug']}.html", False))
    videos = []
    for series, title, date, url, img in VIDEOS:
        videos.append(f"""
        <a class="video-card reveal" href="{e(url)}" target="_blank" rel="noopener noreferrer">
          <img src="assets/images/{e(img)}" alt="{e(series)}: {e(title)}">
          <div><p class="series">{e(series)}</p><h3>{e(title)}</h3><p>{e(date)}</p></div>
        </a>
        """)
    social = []
    for network, date, text, url in SOCIAL:
        social.append(press_row(f"{network} · {date}", text, "", url, True))
    body = page_hero("Newsroom", "Press &amp; News", "Media inquiries: PCAO.Media@pinal.gov or (520) 517-7650.")
    body += f"""
    <section class="page-section wrap">
      <div class="photo-grid">
        <figure class="photo-card"><img src="assets/images/live/sitdown.jpg" alt="Brad Miller answering questions across a table from a reporter, with a camera light behind them"><figcaption>Sitting down for a news interview</figcaption></figure>
        <figure class="photo-card"><img src="assets/images/live/presser.jpg" alt="Brad Miller speaking at a podium bearing the office seal, with a police officer beside him"><figcaption>Speaking at the office podium</figcaption></figure>
      </div>
      <h2 style="margin:48px 0 8px;font-size:2.2rem">Press releases</h2>
      <div class="press-list">{''.join(items)}</div>
      <h2 style="margin:48px 0 18px;font-size:2.2rem">Latest videos</h2>
      <div class="video-grid">{''.join(videos)}</div>
      <h2 style="margin:48px 0 8px;font-size:2.2rem">From our social media</h2>
      <div class="press-list">{''.join(social)}</div>
      <figure class="photo-card" style="margin-top:36px">
        <img src="assets/images/live/ktar.jpg" alt="Brad Miller with two people at the KTAR News studio">
        <figcaption>At KTAR News</figcaption>
      </figure>
      <p style="margin-top:28px"><a class="btn btn-secondary" href="in-the-news.html">More in the news</a></p>
    </section>
    """
    write(ROOT / "press-releases.html", layout("Press & News | Pinal County Attorney's Office", "Press releases, videos, and news from the Pinal County Attorney's Office.", body, 0, "press-releases.html"))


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
            pdf = f'<p style="margin-top:32px"><a class="btn btn-primary" href="../assets/docs/{e(r["pdf"])}" target="_blank" rel="noopener noreferrer">Download Press Release</a></p>'
        body = f"""
        <article class="article-page">
          <p class="kicker">For Immediate Release</p>
          <h1>{e(r["title"])}</h1>
          <p style="margin-top:18px;color:var(--fg-soft)">{e(r["meta"])}</p>
          <div class="prose" style="margin-top:32px">{''.join(parts)}</div>
          {pdf}
          <div class="prose" style="margin-top:40px;padding-top:28px;border-top:1px solid var(--line)">
            <p>{e(r["boilerplate"])}</p>
          </div>
          <p style="margin-top:32px"><a class="btn btn-secondary" href="../press-releases.html">Back to Press &amp; News</a></p>
        </article>
        """
        write(ROOT / "press" / f"{r['slug']}.html", layout(f"{r['title']} | Pinal County Attorney", r["excerpt"] or r["title"], body, 1, "press-releases.html"))


def news_rows(items: list[tuple[str, str, str, str]]) -> str:
    rows = []
    for title, outlet, date, url in items:
        rows.append(f"""
        <a class="press-row reveal" href="{e(url)}" target="_blank" rel="noopener noreferrer">
          <p class="meta">{e(outlet)}<br>{e(date)}</p>
          <h2>{e(title)}</h2>
        </a>
        """)
    return "".join(rows)


def build_news() -> None:
    body = page_hero("Media coverage", "In The News", "News articles and commentary featuring Brad Miller and the Pinal County Attorney’s Office.")
    body += f"""
    <section class="page-section wrap">
      <h2 style="font-size:2.2rem;margin-bottom:8px">Kratom and 7-OH coverage</h2>
      <div class="press-list">{news_rows(KRATOM_NEWS)}</div>
      <h2 style="font-size:2.2rem;margin:48px 0 8px">Earlier coverage</h2>
      <div class="press-list">{news_rows(NEWS)}</div>
    </section>
    """
    write(ROOT / "in-the-news.html", layout("In The News | Pinal County Attorney's Office", "News articles and media mentions featuring the Pinal County Attorney's Office.", body, 0, "in-the-news.html"))


def build_contact() -> None:
    links = "".join(
        f'<article class="office-row"><h3>{e(name)}</h3><p><a href="{e(url)}" target="_blank" rel="noopener noreferrer">Visit</a></p></article>'
        for name, url in RESOURCES
    )
    body = page_hero("Contact", "Contact Us", "Headquartered in Florence, the Pinal County Attorney’s Office has been serving the community since the founding of Pinal County on February 1, 1875.")
    body += f"""
    <section class="page-section wrap contact-grid">
      <div class="office-list">
        <div class="office-row"><h3>Call the office</h3><p><a href="tel:+15208666271">(520) 866-6271</a></p></div>
        <div class="office-row"><h3>Emergency</h3><p>If you are in danger, call <a href="tel:911">911</a>.</p></div>
        <div class="office-row"><h3>Email</h3><p><a href="mailto:pinalcountyattorney@pinal.gov">pinalcountyattorney@pinal.gov</a></p></div>
        <div class="office-row"><h3>Victim Services</h3><p><a href="tel:+15208666813">(520) 866-6813</a><br>Toll-free: <a href="tel:+18002086897">1 (800) 208-6897</a>, ext. 6813<br><a href="victim-services.html">Help for victims of crime</a></p></div>
        <div class="office-row"><h3>Media contact</h3><p><a href="mailto:PCAO.Media@pinal.gov">PCAO.Media@pinal.gov</a><br><a href="tel:+15205177650">(520) 517-7650</a></p></div>
        <div class="office-row"><h3>Physical address</h3><p><a href="{MAPS_URL}" target="_blank" rel="noopener noreferrer">971 N. Jason Lopez Circle<br>Florence, AZ 85132</a><br><a href="{MAPS_URL}" target="_blank" rel="noopener noreferrer">Get directions</a></p></div>
        <div class="office-row"><h3>Mailing address</h3><p>P.O. Box 887<br>Florence, AZ 85132</p></div>
        <div class="office-row"><h3>Office hours</h3><p class="todo"><strong>TODO:</strong> Office hours were not published on pinalcountyattorney.org and could not be retrieved.</p></div>
      </div>
      <figure class="photo-card">
        <img src="assets/images/live/welcome.jpg" alt="Brad Miller and a guest beside a sign that reads Welcome to the Pinal County Attorney’s Office Citizens Academy">
        <figcaption>Welcoming guests to the office’s Citizens Academy</figcaption>
      </figure>
    </section>
    <section class="page-section wrap">
      <h2 style="font-size:2.2rem">Resources</h2>
      <div class="office-list" style="margin-top:12px">{links}</div>
    </section>
    """
    write(ROOT / "contact.html", layout("Contact the Pinal County Attorney's Office | (520) 866-6271", "Contact the Pinal County Attorney's Office in Florence, Arizona.", body, 0, "contact.html"))


def build_gallery() -> None:
    figs = "".join(
        f'<figure class="reveal"><img src="assets/images/{e(src)}" alt="{e(alt)}"><figcaption>{e(alt)}</figcaption></figure>'
        for src, alt in GALLERY
    )
    body = page_hero("Photographs", "From the office", "Photographs published on the current Pinal County Attorney’s Office website.")
    body += f"""
    <section class="page-section wrap">
      <div class="gallery-grid">{figs}</div>
    </section>
    """
    write(ROOT / "gallery.html", layout("Photographs | Pinal County Attorney", "Photographs from the Pinal County Attorney's Office.", body, 0, "gallery.html"))


def stats_table(table: dict) -> str:
    rows = table["rows"]
    head = "".join(f"<th scope='col'>{e(cell)}</th>" for cell in rows[0])
    body_rows = []
    for row in rows[1:]:
        klass = ' class="total"' if row and row[0] == "All agencies" else ""
        cells = "".join(
            (f"<th scope='row'>{e(cell)}</th>" if i == 0 else f"<td>{e(cell)}</td>")
            for i, cell in enumerate(row)
        )
        body_rows.append(f"<tr{klass}>{cells}</tr>")
    return f"""
    <div class="table-wrap" style="margin-top:28px">
      <table>
        <caption>{e(table["caption"])}</caption>
        <thead><tr>{head}</tr></thead>
        <tbody>{''.join(body_rows)}</tbody>
      </table>
    </div>
    """


def build_stats() -> None:
    tables = json.loads(STATS_JSON.read_text(encoding="utf-8"))
    table_html = "".join(stats_table(table) for table in tables)
    body = page_hero("Public data", "Crime Statistics", "Court cases handled by the Pinal County Attorney’s Office in 2026, January through November.")
    body += f"""
    <section class="page-section wrap">
      <p class="lead">Disclaimer: These numbers are for the year 2026 through November. December cases are not included.</p>
      <div class="stat-grid" style="margin-top:28px">
        <article class="info-card"><p class="series">Homicides</p><h2>28</h2></article>
        <article class="info-card"><p class="series">Sex crimes</p><h2>93</h2></article>
        <article class="info-card"><p class="series">Vehicular crimes</p><h2>1,491</h2></article>
        <article class="info-card"><p class="series">Fentanyl-related</p><h2>13</h2></article>
      </div>
      <div class="prose" style="margin-top:36px">
        <h2>What this counts</h2>
        <p>Homicides include first degree murder (<a href="https://www.azleg.gov/ars/13/01105.htm" target="_blank" rel="noopener noreferrer">13-1105</a>), second degree murder (<a href="https://www.azleg.gov/ars/13/01104.htm" target="_blank" rel="noopener noreferrer">13-1104</a>), manslaughter (<a href="https://www.azleg.gov/ars/13/01103.htm" target="_blank" rel="noopener noreferrer">13-1103</a>), and negligent homicide (<a href="https://www.azleg.gov/ars/13/01102.htm" target="_blank" rel="noopener noreferrer">13-1102</a>), including attempts and conspiracies charged under those laws. Deaths caused by a driver are counted here when they are charged as manslaughter or negligent homicide.</p>
        <p>Lead charge: first degree murder 15, manslaughter 8, negligent homicide 2, second degree murder 2, attempted second degree murder 1.</p>
        <p>Sex crimes include sexual offenses in Title 13, Chapter 14 of Arizona law, sexual exploitation of a minor (<a href="https://www.azleg.gov/ars/13/03552.htm" target="_blank" rel="noopener noreferrer">13-3552</a>, <a href="https://www.azleg.gov/ars/13/03553.htm" target="_blank" rel="noopener noreferrer">13-3553</a>, <a href="https://www.azleg.gov/ars/13/03554.htm" target="_blank" rel="noopener noreferrer">13-3554</a>), and sex trafficking, including child sex trafficking (<a href="https://www.azleg.gov/ars/13/01307.htm" target="_blank" rel="noopener noreferrer">13-1307</a>, <a href="https://www.azleg.gov/ars/13/03212.htm" target="_blank" rel="noopener noreferrer">13-3212</a>). Sex offender registration violations (<a href="https://www.azleg.gov/ars/13/03821.htm" target="_blank" rel="noopener noreferrer">13-3821</a>) are not included.</p>
        <p>Vehicular crimes include DUI, extreme DUI, and aggravated DUI (<a href="https://www.azleg.gov/ars/28/01381.htm" target="_blank" rel="noopener noreferrer">28-1381</a>, <a href="https://www.azleg.gov/ars/28/01382.htm" target="_blank" rel="noopener noreferrer">28-1382</a>, <a href="https://www.azleg.gov/ars/28/01383.htm" target="_blank" rel="noopener noreferrer">28-1383</a>), leaving the scene of a collision (<a href="https://www.azleg.gov/ars/28/00661.htm" target="_blank" rel="noopener noreferrer">28-661</a>, <a href="https://www.azleg.gov/ars/28/00662.htm" target="_blank" rel="noopener noreferrer">28-662</a>), unlawful flight (<a href="https://www.azleg.gov/ars/28/00622.htm" target="_blank" rel="noopener noreferrer">28-622</a>, <a href="https://www.azleg.gov/ars/28/00622-01.htm" target="_blank" rel="noopener noreferrer">28-622.01</a>), reckless driving (<a href="https://www.azleg.gov/ars/28/00693.htm" target="_blank" rel="noopener noreferrer">28-693</a>), and driving on a suspended or revoked license (<a href="https://www.azleg.gov/ars/28/03473.htm" target="_blank" rel="noopener noreferrer">28-3473</a>). Vehicle theft (<a href="https://www.azleg.gov/ars/13/01814.htm" target="_blank" rel="noopener noreferrer">13-1814</a>) is not included.</p>
        <p>Fentanyl-related cases are those whose record contains the word “fentanyl.” Narcotic drug charges (<a href="https://www.azleg.gov/ars/13/03408.htm" target="_blank" rel="noopener noreferrer">13-3408</a>) that do not name fentanyl are not counted, so the true number is likely higher.</p>
        <h2>About these numbers</h2>
        <p>Every person charged with a crime is presumed innocent unless and until proven guilty in court. These numbers count cases, not convictions.</p>
        <p>Each number is a court case, not an individual charge, a victim, or an incident. One case can include more than one type of crime, so the four totals should not be added together.</p>
        <p>Months are based on the date the case was entered into the office’s records. No December cases had been entered when this report was prepared on December 31, 2026.</p>
        <p>The agency is the one recorded on the case. The Department of Public Safety (DPS) appears under several district names, shown separately.</p>
      </div>
      {table_html}
    </section>
    """
    write(ROOT / "criminal-statistics.html", layout("Pinal County Crime Statistics 2026 | County Attorney's Office", "2026 court cases handled by the Pinal County Attorney's Office, January through November.", body, 0, "criminal-statistics.html"))


def build_privacy() -> None:
    body = page_hero("Legal", "Regarding Your Privacy")
    body += """
    <section class="page-section wrap">
      <div class="prose">
        <p>Our website can be used without submitting any private information, but users may engage in interactive features where consumer information is voluntary supplied. Our voluntary collection procedure does not intentionally target minors. Please find detailed information below.</p>
        <h2>Information Collection</h2>
        <p>This website may collect voluntarily submitted information including a user's email address, phone number and first and last name upon completing a contact form. We do not collect credit card information on this website site. There won't be a difference in site experience or data collection practices when the user chooses to turn on the "Do Not Track" option, as this site does not collect any involuntary information.</p>
        <h2>Data Usage and Sharing</h2>
        <p>Any of the voluntarily submitted information is used to provide a service to community members.</p>
        <h2>Data Protection</h2>
        <p>The protection of your personal data is extremely important to us. We follow generally accepted standards for data protection and maintain best practice safeguards. When users submit personal data, additional safeguards are deployed as an additional protective measure. All safeguards are continually updated and monitored by our professional Internet security team.</p>
        <h2>Web Accessibility</h2>
        <p>We value digital inclusion and strive to provide an outstanding online experience for all of our website guests, including those with sight, hearing, and other disabilities. In our effort to provide a fully accessible and optimized user experience for all site visitors, the Pinal County Attorney's office has taken careful measure to ensure an excellent user experience, regardless of the assistive technology being used to access this site or the specific abilities of those individuals seeking access to this site. The Pinal County Attorney's office is committed to complying with the Level AA success criteria of the World Wide Web Consortium’s (W3C) Web content Accessibility Guidelines 2.0 (WCAG 2.0). If you see any opportunities to make our website more digitally inclusive, please contact us at <a href="mailto:pinalcountyattorney@pinal.gov">pinalcountyattorney@pinal.gov</a> to provide your feedback.</p>
        <p>In addition to our commitment to digital inclusion, we are equally committed to making our properties accessible for all guests. All of our public spaces meet the requirements of the American with Disabilities Act (ADA). Our properties offer wheelchair accessible paths of travel and an accessible check-in reception counter. All of our public restrooms meet ADA requirements.</p>
        <p class="todo" style="margin-top:32px"><strong>TODO:</strong> The published privacy policy refers to a contact form. The current public Contact page does not include a form, so this static site uses email and phone contact only. Update this policy if a form is added later. This redesign is a static site and does not include the previous analytics or spam-protection scripts.</p>
      </div>
    </section>
    """
    write(ROOT / "privacy-policy.html", layout("Privacy Policy | Pinal County Attorney", "Privacy policy for the Pinal County Attorney's Office website.", body, 0, "privacy-policy.html"))


def build_404() -> None:
    body = """
    <section class="page-hero wrap">
      <p class="kicker">Page not found</p>
      <h1>This page is not available</h1>
      <p class="lead">The page may have moved. Use the navigation or return to the home page.</p>
      <p style="margin-top:28px"><a class="btn btn-primary" href="index.html">Return home</a></p>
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
