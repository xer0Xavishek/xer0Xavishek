"""Regenerates every SVG in ./assets (light + dark) and README.md.
Edit the CONTENT section below, then run:  python3 build_assets.py
Live GitHub numbers (repos, followers, stars, activity, languages) are pulled from the
public GitHub API on every run; the GitHub Action runs this daily. If the API is
unreachable the last saved data.json is used. Panels are transparent so they sit on
GitHub's own page colour in either theme."""
import os, html, json, urllib.request, datetime as dt

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)

# ───────────────────────── CONTENT (edit me) ─────────────────────────
GH_USER = "xer0Xavishek"
NAME = "Avishek Biswas"
TAGLINE = "AI/ML  ·  NLP  ·  Human-centered technology"
SUBLINE = "CSE undergraduate  ·  BRAC University  ·  Dhaka"

ABOUT = [
    "Computer science student at BRAC University in Dhaka. Most of my time goes into",
    "Python, machine learning and NLP, and lately into HCI, because I keep running into",
    "the gap between a system that works and a system people can actually use.",
    "I also run BYTE KLUB, a developer community in Bangladesh.",
]

# the design cycle map: (title, [up to 3 short lines])
CYCLE = [
    ("Observe",  ["Listening to learners", "User research (learning)", "Surveys, interviews (learning)"]),
    ("Define",   ["Framing the problem", "Wireframes in Figma", "Prototyping"]),
    ("Build",    ["Python, JavaScript, TypeScript", "REST APIs", "ML and NLP models"]),
    ("Evaluate", ["pandas, scikit-learn", "Charts and data analysis", "Usability testing (learning)"]),
]

TOOLBOX = [
    ("Languages", ["Python", "JavaScript", "TypeScript", "SQL", "Rust  (learning)"]),
    ("Data, ML and NLP", ["pandas, NumPy", "scikit-learn", "NLTK, spaCy", "Jupyter"]),
    ("Design and tools", ["Figma", "Git, Linux", "Postman", "REST APIs"]),
]
LEARNING = "Machine learning  ·  DevOps  ·  UX research methods"

# desc is optional; leave "" to show the card without a description
PROJECTS = [
    dict(slug="x-ploit", name="X-ploit", lang="Jupyter Notebook",
         repo="xer0Xavishek/X-ploit", desc=""),
    dict(slug="quantum-viz", name="QuantumComputingVisualization-", lang="Jupyter Notebook",
         repo="xer0Xavishek/QuantumComputingVisualization-", desc=""),
]

# route: (title, subtitle, dates, ongoing?)
ROUTE = [
    ("BRAC University", "BSc, Computer Science", "Sep 2023 – present", True),
    ("Quantum program", "The Coding School", "Dec 2023 – Apr 2024", False),
    ("Aspire Leaders", "Harvard Business School", "Jan – Sep 2024", False),
    ("BYTE KLUB", "Founder, Bangladesh", "Apr 2024 – present", True),
]

BACKGROUND = [
    "Postman API Student Expert",
    "Scholar, Aspire Leaders Program, Harvard Business School",
    "Quantum computing program, The Coding School with Google Quantum AI",
    "Linux Foundation courses in secure software, cybersecurity and Rust",
]

CONTACT_LINE = "Looking to build ML projects with other people. If that's you, get in touch."
CONTACTS = [
    ("LinkedIn", "linkedin.com/in/xer0xavishek"),
    ("Portfolio", "xer0xavishek.github.io/avishek.io"),
    ("Email", "xeroxavishek@gmail.com"),
]
BADGES = [
    ("LinkedIn", "2A6FDB", "linkedin", "https://www.linkedin.com/in/xer0xavishek"),
    ("Portfolio", "0B8F80", "googlechrome", "https://xer0xavishek.github.io/avishek.io/"),
    ("Email", "2A6FDB", "gmail", "mailto:xeroxavishek@gmail.com"),
]
# ─────────────────────────────────────────────────────────────────────

THEMES = {
    "light": dict(text="#1b2433", muted="#5b6678", card="#f2f6fc", line="#cfd9ea",
                  accent="#2a6fdb", accent2="#0b8f80", c3="#c27c00", c4="#7a5af8", c5="#d6456b"),
    "dark":  dict(text="#e6edf7", muted="#9aa7bd", card="#151c2b", line="#2a364d",
                  accent="#6fa8ff", accent2="#3ccfb9", c3="#f0b429", c4="#a78bfa", c5="#f472b6"),
}
FONT = "Segoe UI, Helvetica Neue, Helvetica, Arial, sans-serif"
e = html.escape

# ───────────────────────── live GitHub data ─────────────────────────
import time

def _call(url, body=None):
    headers = {"User-Agent": "profile-readme-builder", "Accept": "application/vnd.github+json"}
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    last = None
    for attempt in range(3):                      # retry transient failures
        try:
            req = urllib.request.Request(url, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as ex:
            last = ex
            time.sleep(2 * (attempt + 1))
    raise last

def _get(path):
    return _call(f"https://api.github.com{path}")

GQL = """query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){
 contributionsCollection(from:$f,to:$t){contributionCalendar{totalContributions
  weeks{contributionDays{date contributionCount}}}}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false){nodes{name stargazerCount
  languages(first:10){edges{size node{name}}}}}}}"""

def parse_graphql(resp, today):
    """Turn a GraphQL response into the fields the panels use."""
    u = resp["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    by_day = {d["date"]: d["contributionCount"]
              for w in cal["weeks"] for d in w["contributionDays"]}
    days = [(today - dt.timedelta(days=29 - i)).isoformat() for i in range(30)]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for ed in repo["languages"]["edges"]:
            langs[ed["node"]["name"]] = langs.get(ed["node"]["name"], 0) + ed["size"]
    return dict(days=days, activity=[by_day.get(x, 0) for x in days],
                contrib_year=cal["totalContributions"],
                langs=sorted(langs.items(), key=lambda kv: -kv[1]),
                original=len(u["repositories"]["nodes"]),
                stars=sum(n["stargazerCount"] for n in u["repositories"]["nodes"]))

def fetch_data():
    cache = os.path.join(ROOT, "data.json")
    try:
        user = _get(f"/users/{GH_USER}")
        repos = _get(f"/users/{GH_USER}/repos?per_page=100&type=owner")
        today = dt.datetime.now(dt.timezone.utc).date()
        d = dict(updated=today.isoformat(), public_repos=user["public_repos"], followers=user["followers"],
                 repos=[dict(name=r["name"], stars=r["stargazers_count"]) for r in repos])
        extra = None
        if os.environ.get("GITHUB_TOKEN"):        # GraphQL needs a token (the Action provides one)
            try:
                frm = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=364)).strftime("%Y-%m-%dT%H:%M:%SZ")
                to = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                resp = _call("https://api.github.com/graphql",
                             {"query": GQL, "variables": {"u": GH_USER, "f": frm, "t": to}})
                if "errors" in resp:
                    raise RuntimeError(resp["errors"])
                extra = parse_graphql(resp, today)
                print("graphql data fetched")
            except Exception as ex:
                print("graphql failed, using public events instead:", ex)
        if extra is None:                         # fallback: public events + per-repo language
            events = []
            for page in (1, 2, 3):
                chunk = _get(f"/users/{GH_USER}/events/public?per_page=100&page={page}")
                if not chunk:
                    break
                events += chunk
            days = [(today - dt.timedelta(days=29 - i)).isoformat() for i in range(30)]
            counts = {x: 0 for x in days}
            for ev in events:
                if ev["created_at"][:10] in counts:
                    counts[ev["created_at"][:10]] += 1
            own = [r for r in repos if not r["fork"]]
            langs = {}
            for r in own:
                if r["language"]:
                    langs[r["language"]] = langs.get(r["language"], 0) + 1
            extra = dict(days=days, activity=[counts[x] for x in days], contrib_year=None,
                         langs=sorted(langs.items(), key=lambda kv: -kv[1]),
                         original=len(own), stars=sum(r["stargazers_count"] for r in own))
        d.update(extra)
        json.dump(d, open(cache, "w"), indent=1)
        print("live data fetched")
        return d
    except Exception as ex:
        print("GitHub API unavailable:", ex)
        if os.path.exists(cache):
            print("using cached data.json")
            return json.load(open(cache))
        return None

DATA = fetch_data()

def stats(d):
    return dict(original=d["original"], stars=d["stars"], contrib=d.get("contrib_year"),
                active=sum(1 for v in d["activity"] if v > 0), langs=[tuple(x) for x in d["langs"]])

def repo_stars(name):
    if not DATA:
        return None
    for r in DATA["repos"]:
        if r["name"].lower() == name.lower():
            return r["stars"]
    return None

# ───────────────────────── svg helpers ─────────────────────────
def wrap(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}" '
            f'font-family="{FONT}">{body}</svg>')

def heading(t, num, title, w=1200, y=44, end=None):
    x0 = 30 + 62 + len(title) * 17 + 28
    end = end or (w - 30)
    return (f'<text x="30" y="{y}" font-size="26" font-weight="700" fill="{t["accent2"]}">{num}</text>'
            f'<text x="82" y="{y}" font-size="32" font-weight="700" fill="{t["text"]}">{e(title)}</text>'
            f'<line x1="{x0}" y1="{y-10}" x2="{end}" y2="{y-10}" stroke="{t["line"]}" stroke-width="2"/>')

def card(t, x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="2"/>'

# ───────────────────────── panels ─────────────────────────
def about(t):
    b = [heading(t, "01", "About")]
    for i, line in enumerate(ABOUT):
        b.append(f'<text x="30" y="{112 + i*42}" font-size="26" fill="{t["text"]}">{e(line)}</text>')
    h = 112 + (len(ABOUT) - 1) * 42 + 36
    return wrap(1200, h, "".join(b), "About: " + " ".join(ABOUT))

def cycle_map(t):
    cw, ch = 440, 200
    pos = [(30, 90), (730, 90), (730, 330), (30, 330)]   # Observe, Define, Build, Evaluate (clockwise)
    cx, cy, r = 600, 320, 74
    b = [heading(t, "02", "How I work")]
    # ring + connectors
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r+22}" fill="none" stroke="{t["accent"]}" stroke-opacity="0.45" stroke-width="2" stroke-dasharray="6 9"/>')
    anchors = [(470, 190), (730, 190), (730, 430), (470, 430)]
    for (ax, ay) in anchors:
        b.append(f'<line x1="{ax}" y1="{ay}" x2="{cx + (ax-cx)*0.36}" y2="{cy + (ay-cy)*0.36}" stroke="{t["line"]}" stroke-width="2"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{t["card"]}" stroke="{t["accent"]}" stroke-width="3"/>')
    b.append(f'<text x="{cx}" y="{cy-4}" font-size="34" font-weight="700" text-anchor="middle" fill="{t["text"]}">HCI</text>')
    b.append(f'<text x="{cx}" y="{cy+24}" font-size="19" text-anchor="middle" fill="{t["muted"]}">design cycle</text>')
    for i, ((x, y), (title, lines)) in enumerate(zip(pos, CYCLE)):
        col = t["accent"] if i % 2 == 0 else t["accent2"]
        b.append(card(t, x, y, cw, ch))
        b.append(f'<circle cx="{x+38}" cy="{y+42}" r="18" fill="{col}"/>')
        b.append(f'<text x="{x+38}" y="{y+49}" font-size="20" font-weight="700" text-anchor="middle" fill="{"#ffffff" if t["text"]=="#1b2433" else "#0d1117"}">{i+1}</text>')
        b.append(f'<text x="{x+70}" y="{y+50}" font-size="30" font-weight="700" fill="{t["text"]}">{e(title)}</text>')
        for j, ln in enumerate(lines):
            b.append(f'<circle cx="{x+36}" cy="{y+97+j*40-7}" r="4" fill="{col}"/>')
            b.append(f'<text x="{x+54}" y="{y+97+j*40}" font-size="23" fill="{t["text"]}">{e(ln)}</text>')
    alt = "How I work, a design cycle: " + "; ".join(f"{a}: {', '.join(l)}" for a, l in CYCLE)
    return wrap(1200, 550, "".join(b), alt)

def toolbox(t):
    b = [heading(t, "03", "Toolbox")]
    cw, gap, top, ch = 360, 30, 84, 270
    for i, (title, items) in enumerate(TOOLBOX):
        x = 30 + i * (cw + gap)
        b.append(card(t, x, top, cw, ch))
        b.append(f'<rect x="{x}" y="{top+22}" width="6" height="30" rx="3" fill="{t["accent"]}"/>')
        b.append(f'<text x="{x+26}" y="{top+46}" font-size="24" font-weight="700" fill="{t["accent"]}">{e(title)}</text>')
        for j, it in enumerate(items):
            b.append(f'<circle cx="{x+32}" cy="{top+98+j*40-8}" r="4" fill="{t["accent2"]}"/>')
            b.append(f'<text x="{x+50}" y="{top+98+j*40}" font-size="26" fill="{t["text"]}">{e(it)}</text>')
    y = top + ch + 24
    b.append(card(t, 30, y, 1140, 66))
    b.append(f'<text x="56" y="{y+42}" font-size="24" font-weight="700" fill="{t["accent2"]}">Learning</text>')
    b.append(f'<text x="190" y="{y+42}" font-size="25" fill="{t["text"]}">{e(LEARNING)}</text>')
    alt = "Toolbox: " + "; ".join(f"{a}: {', '.join(i)}" for a, i in TOOLBOX) + ". Learning: " + LEARNING
    return wrap(1200, y + 66 + 10, "".join(b), alt)

def projects_heading(t):
    return wrap(1200, 70, heading(t, "04", "Projects"), "Projects")

def project_card(t, p):
    w, h = 590, 170
    b = [f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="16" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="2"/>',
         f'<rect x="2" y="30" width="7" height="48" rx="3" fill="{t["accent2"]}"/>',
         f'<text x="32" y="62" font-size="27" font-weight="700" fill="{t["text"]}">{e(p["name"])}</text>']
    lw = 40 + len(p["lang"]) * 11
    b.append(f'<rect x="32" y="82" width="{lw}" height="30" rx="15" fill="none" stroke="{t["accent"]}" stroke-width="1.5"/>')
    b.append(f'<text x="{32+lw/2}" y="103" font-size="17" text-anchor="middle" fill="{t["accent"]}">{e(p["lang"])}</text>')
    s = repo_stars(p["name"])
    if s is not None:
        b.append(f'<text x="{32+lw+16}" y="103" font-size="19" fill="{t["c3"]}">★ {s}</text>')
    if p["desc"]:
        b.append(f'<text x="32" y="138" font-size="20" fill="{t["text"]}">{e(p["desc"])}</text>')
    b.append(f'<text x="32" y="{150 if not p["desc"] else 160}" font-size="18" fill="{t["muted"]}">github.com/{e(p["repo"])}</text>')
    return wrap(w, h, "".join(b), f'{p["name"]} ({p["lang"]})')

def telemetry(t):
    if not DATA:
        body = heading(t, "05", "Telemetry") + f'<text x="30" y="110" font-size="24" fill="{t["muted"]}">Live GitHub data unavailable at build time.</text>'
        return wrap(1200, 150, body, "Telemetry unavailable"), "Telemetry unavailable"
    d, s = DATA, stats(DATA)
    b = [heading(t, "05", "Telemetry", end=780),
         f'<text x="1170" y="44" font-size="18" text-anchor="end" fill="{t["muted"]}">live from GitHub · updated {e(d["updated"])}</text>']
    items = [("repositories", d["public_repos"], f'{s["original"]} original'),
             ("followers", d["followers"], "on GitHub"),
             ("stars earned", s["stars"], "on original repos"),
             (("contributions", s["contrib"], f'{s["active"]} active days in 30') if s["contrib"] is not None
              else ("active days", s["active"], "in the last 30"))]
    for i, (lab, val, sub) in enumerate(items):
        x = 30 + i * 285
        b.append(f'<text x="{x}" y="100" font-size="20" fill="{t["muted"]}" letter-spacing="1">{e(lab)}</text>')
        b.append(f'<text x="{x}" y="160" font-size="60" font-weight="700" fill="{t["text"]}">{val}</text>')
        b.append(f'<text x="{x}" y="188" font-size="19" fill="{t["muted"]}">{e(sub)}</text>')
    # activity chart
    b.append(card(t, 30, 216, 1140, 196))
    act = d["activity"]; mx = max(1, max(act))
    x0, x1, top, bot = 64, 1136, 276, 380
    b.append(f'<text x="60" y="250" font-size="20" fill="{t["muted"]}">{"Contributions" if s["contrib"] is not None else "Public activity"}, last 30 days</text>')
    b.append(f'<text x="1140" y="250" font-size="18" text-anchor="end" fill="{t["muted"]}">peak {max(act)} a day</text>')
    pts = [(x0 + i * (x1 - x0) / (len(act) - 1), bot - (v / mx) * (bot - top)) for i, v in enumerate(act)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    b.append(f'<line x1="{x0}" y1="{bot}" x2="{x1}" y2="{bot}" stroke="{t["line"]}" stroke-width="2"/>')
    b.append(f'<polygon points="{x0},{bot} {line} {x1},{bot}" fill="{t["accent"]}" fill-opacity="0.16"/>')
    b.append(f'<polyline points="{line}" fill="none" stroke="{t["accent"]}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')
    b.append(f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="6" fill="{t["accent2"]}"/>')
    f = lambda iso: dt.date.fromisoformat(iso).strftime("%b %d").replace(" 0", " ")
    b.append(f'<text x="{x0}" y="403" font-size="17" fill="{t["muted"]}">{f(d["days"][0])}</text>')
    b.append(f'<text x="{x1}" y="403" font-size="17" text-anchor="end" fill="{t["muted"]}">{f(d["days"][-1])}</text>')
    # language bar
    b.append(card(t, 30, 432, 1140, 100))
    langs = s["langs"]
    b.append(f'<text x="60" y="466" font-size="20" fill="{t["muted"]}">Languages across original repos</text>')
    if langs:
        cols = [t["accent"], t["accent2"], t["c3"], t["c4"], t["c5"]]
        top5, rest = langs[:5], sum(c for _, c in langs[5:])
        segs = top5 + ([("other", rest)] if rest else [])
        total = sum(c for _, c in segs)
        bx, bw = 60, 1080
        b.append(f'<clipPath id="lb"><rect x="{bx}" y="480" width="{bw}" height="14" rx="7"/></clipPath><g clip-path="url(#lb)">')
        cx_ = bx
        for i, (n, c) in enumerate(segs):
            w_ = bw * c / total
            b.append(f'<rect x="{cx_:.1f}" y="480" width="{w_+0.5:.1f}" height="14" fill="{cols[i] if i < 5 else t["line"]}"/>')
            cx_ += w_
        b.append('</g>')
        lx = 60
        for i, (n, c) in enumerate(segs):
            b.append(f'<circle cx="{lx+6}" cy="516" r="6" fill="{cols[i] if i < 5 else t["line"]}"/>')
            share = 100 * c / total
            lab = f"{n} {share:.0f}%" if share >= 1 else f"{n} <1%"
            b.append(f'<text x="{lx+20}" y="522" font-size="18" fill="{t["text"]}">{e(lab)}</text>')
            lx += 40 + len(lab) * 10.5
    alt = (f'Telemetry, live from GitHub: {d["public_repos"]} public repositories, {d["followers"]} followers, '
           f'{s["stars"]} stars on original repos, ' + (f'{s["contrib"]} contributions in the last 12 months, ' if s["contrib"] is not None else '') + f'active on {s["active"]} of the last 30 days.')
    return wrap(1200, 548, "".join(b), alt), alt

def route(t):
    b = [heading(t, "06", "Route")]
    n = len(ROUTE); y = 178
    xs = [150 + i * 300 for i in range(n)]
    b.append(f'<line x1="{xs[0]}" y1="{y}" x2="{xs[-1]}" y2="{y}" stroke="{t["accent"]}" stroke-width="3"/>')
    b.append(f'<line x1="{xs[-1]}" y1="{y}" x2="1170" y2="{y}" stroke="{t["accent"]}" stroke-width="3" stroke-dasharray="4 10" stroke-opacity="0.6"/>')
    for x, (title, sub, dates, ongoing) in zip(xs, ROUTE):
        if ongoing:
            b.append(f'<circle cx="{x}" cy="{y}" r="17" fill="{t["accent2"]}" fill-opacity="0.22"/>')
            b.append(f'<circle cx="{x}" cy="{y}" r="9" fill="{t["accent2"]}"/>')
        else:
            b.append(f'<circle cx="{x}" cy="{y}" r="9" fill="{t["card"]}" stroke="{t["accent"]}" stroke-width="3"/>')
        b.append(f'<text x="{x}" y="{y-60}" font-size="26" font-weight="700" text-anchor="middle" fill="{t["text"]}">{e(title)}</text>')
        b.append(f'<text x="{x}" y="{y-30}" font-size="21" text-anchor="middle" fill="{t["muted"]}">{e(sub)}</text>')
        b.append(f'<text x="{x}" y="{y+46}" font-size="21" text-anchor="middle" fill="{t["accent2"] if ongoing else t["accent"]}">{e(dates)}</text>')
    alt = "Route: " + "; ".join(f"{a}, {s}, {dd}" for a, s, dd, _ in ROUTE)
    return wrap(1200, 250, "".join(b), alt)

def background(t):
    b = [heading(t, "07", "Background")]
    for i, line in enumerate(BACKGROUND):
        y = 112 + i * 46
        b.append(f'<circle cx="38" cy="{y-9}" r="5" fill="{t["accent2"]}"/>')
        b.append(f'<text x="62" y="{y}" font-size="25" fill="{t["text"]}">{e(line)}</text>')
    h = 112 + (len(BACKGROUND) - 1) * 46 + 36
    return wrap(1200, h, "".join(b), "Background: " + "; ".join(BACKGROUND))

def contact(t):
    b = [heading(t, "08", "Contact"),
         f'<text x="30" y="110" font-size="26" fill="{t["text"]}">{e(CONTACT_LINE)}</text>']
    for i, (k, v) in enumerate(CONTACTS):
        y = 164 + i * 40
        b.append(f'<text x="30" y="{y}" font-size="22" font-weight="700" fill="{t["accent2"]}">{e(k)}</text>')
        b.append(f'<text x="170" y="{y}" font-size="23" fill="{t["accent"]}">{e(v)}</text>')
    y = 164 + len(CONTACTS) * 40 + 22
    b.append(f'<line x1="30" y1="{y-18}" x2="1170" y2="{y-18}" stroke="{t["line"]}" stroke-width="2"/>')
    cyc = "  ·  ".join(c[0] for c in CYCLE)
    b.append(f'<text x="600" y="{y+12}" font-size="20" text-anchor="middle" fill="{t["muted"]}">{cyc}  ·  repeat</text>')
    return wrap(1200, y + 36, "".join(b), "Contact: " + ", ".join(f"{k} {v}" for k, v in CONTACTS))

# ───────────────────────── write files ─────────────────────────
TELE_ALT = ""
for name, t in THEMES.items():
    tele_svg, TELE_ALT = telemetry(t)
    files = {"about": about(t), "map": cycle_map(t), "toolbox": toolbox(t), "projects": projects_heading(t),
             "telemetry": tele_svg, "route": route(t), "background": background(t), "contact": contact(t)}
    for p in PROJECTS:
        files[f"proj-{p['slug']}"] = project_card(t, p)
    for key, content in files.items():
        with open(os.path.join(OUT, f"{key}-{name}.svg"), "w", encoding="utf-8") as f:
            f.write(content)
print("svg panels written:", len(os.listdir(OUT)))

# ───────────────────────── README ─────────────────────────
def _pic(name, alt, extra='width="100%"'):
    return (f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">\n'
            f'  <source media="(prefers-color-scheme: light)" srcset="assets/{name}-light.svg">\n'
            f'  <img src="assets/{name}-light.svg" {extra} alt="{e(alt)}">\n</picture>')

def _card(p):
    return (f'  <a href="https://github.com/{p["repo"]}"><picture>'
            f'<source media="(prefers-color-scheme: dark)" srcset="assets/proj-{p["slug"]}-dark.svg">'
            f'<source media="(prefers-color-scheme: light)" srcset="assets/proj-{p["slug"]}-light.svg">'
            f'<img src="assets/proj-{p["slug"]}-light.svg" width="49%" alt="{e(p["name"])}"></picture></a>')

badge_html = "\n".join(
    f'  <a href="{u}"><img src="https://img.shields.io/badge/{n}-{c}?style=flat-square&logo={l}&logoColor=white" alt="{n}"></a>'
    for n, c, l, u in BADGES)
readme = "\n\n".join([
    "<!-- Generated by build_assets.py. Edit that file, not this one. -->",
    f'<h1 align="center">{e(NAME)}</h1>\n\n<p align="center">{e(TAGLINE.replace("  ", " "))}<br>{e(SUBLINE.replace("  ", " "))}</p>',
    f'<p align="center">\n{badge_html}\n</p>',
    _pic("about", "About: " + " ".join(ABOUT)),
    _pic("map", "How I work, a design cycle: " + "; ".join(f"{a}: {', '.join(l)}" for a, l in CYCLE)),
    _pic("toolbox", "Toolbox: " + "; ".join(f"{a}: {', '.join(i)}" for a, i in TOOLBOX) + ". Learning: " + LEARNING),
    _pic("projects", "Projects"),
    '<p align="center">\n' + "\n".join(_card(p) for p in PROJECTS) + "\n</p>",
    _pic("telemetry", TELE_ALT),
    _pic("route", "Route: " + "; ".join(f"{a}, {s}, {dd}" for a, s, dd, _ in ROUTE)),
    _pic("background", "Background: " + "; ".join(BACKGROUND)),
    _pic("contact", "Contact: " + ", ".join(f"{k} {v}" for k, v in CONTACTS)),
]) + "\n"
with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
    f.write(readme)
print("README.md written")
