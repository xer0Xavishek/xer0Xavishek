"""Regenerates every SVG in ./assets (light + dark variants).
Edit the CONTENT section below, then run:  python3 build_assets.py
Panels have transparent backgrounds so they sit on GitHub's own page colour."""
import os, html

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(OUT, exist_ok=True)

# ───────────────────────── CONTENT (edit me) ─────────────────────────
NAME = "Avishek Biswas"
TAGLINE = "AI/ML  ·  NLP  ·  Human-centered technology"
SUBLINE = "CSE undergraduate  ·  BRAC University  ·  Dhaka"
CYCLE = ["Observe", "Define", "Build", "Evaluate"]

ABOUT = [
    "Computer science student at BRAC University in Dhaka. Most of my time goes into",
    "Python, machine learning and NLP, and lately into HCI, because I keep running into",
    "the gap between a system that works and a system people can actually use.",
    "I also run BYTE KLUB, a developer community in Bangladesh.",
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
# ─────────────────────────────────────────────────────────────────────

THEMES = {
    "light": dict(text="#1b2433", muted="#5b6678", card="#f2f6fc", line="#cfd9ea",
                  accent="#2a6fdb", accent2="#0b8f80"),
    "dark":  dict(text="#e6edf7", muted="#9aa7bd", card="#151c2b", line="#2a364d",
                  accent="#6fa8ff", accent2="#3ccfb9"),
}
FONT = "Segoe UI, Helvetica Neue, Helvetica, Arial, sans-serif"
e = html.escape

def wrap(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}" '
            f'font-family="{FONT}">{body}</svg>')

def heading(t, num, title, w=1200, y=44):
    x0 = 30 + 62 + len(title) * 17 + 28
    return (f'<text x="30" y="{y}" font-size="26" font-weight="700" fill="{t["accent2"]}">{num}</text>'
            f'<text x="82" y="{y}" font-size="32" font-weight="700" fill="{t["text"]}">{e(title)}</text>'
            f'<line x1="{x0}" y1="{y-10}" x2="{w-30}" y2="{y-10}" stroke="{t["line"]}" stroke-width="2"/>')

def header(t):
    cx, cy, r = 985, 150, 82
    pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    cols = [t["accent"], t["accent2"], t["accent"], t["accent2"]]
    b = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["accent"]}" '
         f'stroke-opacity="0.55" stroke-width="2" stroke-dasharray="6 9"/>']
    for (x, y), c in zip(pts, cols):
        b.append(f'<circle cx="{x}" cy="{y}" r="12" fill="{c}"/>')
    b.append(f'<text x="{cx}" y="{cy-r-26}" font-size="21" text-anchor="middle" fill="{t["muted"]}">{CYCLE[0]}</text>')
    b.append(f'<text x="{cx+r+26}" y="{cy+7}" font-size="21" fill="{t["muted"]}">{CYCLE[1]}</text>')
    b.append(f'<text x="{cx}" y="{cy+r+42}" font-size="21" text-anchor="middle" fill="{t["muted"]}">{CYCLE[2]}</text>')
    b.append(f'<text x="{cx-r-26}" y="{cy+7}" font-size="21" text-anchor="end" fill="{t["muted"]}">{CYCLE[3]}</text>')
    b.append(f'<text x="{cx}" y="{cy+7}" font-size="20" text-anchor="middle" fill="{t["muted"]}" font-style="italic">repeat</text>')
    b.append(f'<text x="30" y="128" font-size="74" font-weight="700" fill="{t["text"]}">{e(NAME)}</text>')
    b.append(f'<rect x="32" y="150" width="70" height="6" rx="3" fill="{t["accent2"]}"/>')
    b.append(f'<text x="30" y="208" font-size="29" fill="{t["accent"]}" font-weight="600">{e(TAGLINE)}</text>')
    b.append(f'<text x="30" y="250" font-size="22" fill="{t["muted"]}">{e(SUBLINE)}</text>')
    return wrap(1200, 300, "".join(b), f"{NAME}: {TAGLINE}")

def about(t):
    b = [heading(t, "01", "About")]
    for i, line in enumerate(ABOUT):
        b.append(f'<text x="30" y="{112 + i*42}" font-size="26" fill="{t["text"]}">{e(line)}</text>')
    h = 112 + (len(ABOUT) - 1) * 42 + 36
    return wrap(1200, h, "".join(b), "About: " + " ".join(ABOUT))

def toolbox(t):
    b = [heading(t, "02", "Toolbox")]
    cw, gap, top, ch = 360, 30, 84, 270
    for i, (title, items) in enumerate(TOOLBOX):
        x = 30 + i * (cw + gap)
        b.append(f'<rect x="{x}" y="{top}" width="{cw}" height="{ch}" rx="16" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="2"/>')
        b.append(f'<rect x="{x}" y="{top+22}" width="6" height="30" rx="3" fill="{t["accent"]}"/>')
        b.append(f'<text x="{x+26}" y="{top+46}" font-size="24" font-weight="700" fill="{t["accent"]}">{e(title)}</text>')
        for j, it in enumerate(items):
            b.append(f'<circle cx="{x+32}" cy="{top+98+j*40-8}" r="4" fill="{t["accent2"]}"/>')
            b.append(f'<text x="{x+50}" y="{top+98+j*40}" font-size="26" fill="{t["text"]}">{e(it)}</text>')
    y = top + ch + 24
    b.append(f'<rect x="30" y="{y}" width="1140" height="66" rx="16" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="2"/>')
    b.append(f'<text x="56" y="{y+42}" font-size="24" font-weight="700" fill="{t["accent2"]}">Learning</text>')
    b.append(f'<text x="190" y="{y+42}" font-size="25" fill="{t["text"]}">{e(LEARNING)}</text>')
    h = y + 66 + 10
    alt = "Toolbox: " + "; ".join(f"{a}: {', '.join(i)}" for a, i in TOOLBOX) + ". Learning: " + LEARNING
    return wrap(1200, h, "".join(b), alt)

def projects_heading(t):
    return wrap(1200, 70, heading(t, "03", "Projects"), "Projects")

def project_card(t, p):
    w, h = 590, 170
    b = [f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="16" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="2"/>',
         f'<rect x="2" y="30" width="7" height="48" rx="3" fill="{t["accent2"]}"/>',
         f'<text x="32" y="62" font-size="27" font-weight="700" fill="{t["text"]}">{e(p["name"])}</text>']
    lw = 40 + len(p["lang"]) * 11
    b.append(f'<rect x="32" y="82" width="{lw}" height="30" rx="15" fill="none" stroke="{t["accent"]}" stroke-width="1.5"/>')
    b.append(f'<text x="{32+lw/2}" y="103" font-size="17" text-anchor="middle" fill="{t["accent"]}">{e(p["lang"])}</text>')
    if p["desc"]:
        b.append(f'<text x="32" y="138" font-size="20" fill="{t["text"]}">{e(p["desc"])}</text>')
    b.append(f'<text x="32" y="{150 if not p["desc"] else 160}" font-size="18" fill="{t["muted"]}">github.com/{e(p["repo"])}</text>')
    return wrap(w, h, "".join(b), f'{p["name"]} ({p["lang"]})')

def background(t):
    b = [heading(t, "04", "Background")]
    for i, line in enumerate(BACKGROUND):
        y = 112 + i * 46
        b.append(f'<circle cx="38" cy="{y-9}" r="5" fill="{t["accent2"]}"/>')
        b.append(f'<text x="62" y="{y}" font-size="25" fill="{t["text"]}">{e(line)}</text>')
    h = 112 + (len(BACKGROUND) - 1) * 46 + 36
    return wrap(1200, h, "".join(b), "Background: " + "; ".join(BACKGROUND))

def contact(t):
    b = [heading(t, "05", "Contact"),
         f'<text x="30" y="110" font-size="26" fill="{t["text"]}">{e(CONTACT_LINE)}</text>']
    for i, (k, v) in enumerate(CONTACTS):
        y = 164 + i * 40
        b.append(f'<text x="30" y="{y}" font-size="22" font-weight="700" fill="{t["accent2"]}">{e(k)}</text>')
        b.append(f'<text x="170" y="{y}" font-size="23" fill="{t["accent"]}">{e(v)}</text>')
    y = 164 + len(CONTACTS) * 40 + 22
    b.append(f'<line x1="30" y1="{y-18}" x2="1170" y2="{y-18}" stroke="{t["line"]}" stroke-width="2"/>')
    b.append(f'<text x="600" y="{y+12}" font-size="20" text-anchor="middle" fill="{t["muted"]}">{"  ·  ".join(CYCLE)}  ·  repeat</text>')
    return wrap(1200, y + 36, "".join(b), "Contact: " + ", ".join(f"{k} {v}" for k, v in CONTACTS))

for name, t in THEMES.items():
    files = {"about": about(t), "toolbox": toolbox(t),
             "projects": projects_heading(t), "background": background(t), "contact": contact(t)}
    for p in PROJECTS:
        files[f"proj-{p['slug']}"] = project_card(t, p)
    for key, content in files.items():
        with open(os.path.join(OUT, f"{key}-{name}.svg"), "w", encoding="utf-8") as f:
            f.write(content)
print("done:", len(os.listdir(OUT)), "files in", OUT)

# ───────────────────── README (also generated, so it never drifts) ─────────────────────
def _pic(name, alt, extra='width="100%"'):
    return (f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">\n'
            f'  <source media="(prefers-color-scheme: light)" srcset="assets/{name}-light.svg">\n'
            f'  <img src="assets/{name}-light.svg" {extra} alt="{e(alt)}">\n</picture>')

def _card(p):
    return (f'  <a href="https://github.com/{p["repo"]}"><picture>'
            f'<source media="(prefers-color-scheme: dark)" srcset="assets/proj-{p["slug"]}-dark.svg">'
            f'<source media="(prefers-color-scheme: light)" srcset="assets/proj-{p["slug"]}-light.svg">'
            f'<img src="assets/proj-{p["slug"]}-light.svg" width="49%" alt="{e(p["name"])}"></picture></a>')

BADGES = [
    ("LinkedIn", "2A6FDB", "linkedin", "https://www.linkedin.com/in/xer0xavishek"),
    ("Portfolio", "0B8F80", "googlechrome", "https://xer0xavishek.github.io/avishek.io/"),
    ("Email", "2A6FDB", "gmail", "mailto:xeroxavishek@gmail.com"),
]
badge_html = "\n".join(
    f'  <a href="{u}"><img src="https://img.shields.io/badge/{n}-{c}?style=flat-square&logo={l}&logoColor=white" alt="{n}"></a>'
    for n, c, l, u in BADGES)
readme = "\n\n".join([
    "<!-- Generated by build_assets.py. Edit that file, not this one. -->",
    f'<h1 align="center">{e(NAME)}</h1>\n\n<p align="center">{e(TAGLINE.replace("  ", " "))}<br>{e(SUBLINE.replace("  ", " "))}</p>',
    f'<p align="center">\n{badge_html}\n</p>',
    _pic("about", "About: " + " ".join(ABOUT)),
    _pic("toolbox", "Toolbox: " + "; ".join(f"{a}: {', '.join(i)}" for a, i in TOOLBOX) + ". Learning: " + LEARNING),
    _pic("projects", "Projects"),
    '<p align="center">\n' + "\n".join(_card(p) for p in PROJECTS) + "\n</p>",
    _pic("background", "Background: " + "; ".join(BACKGROUND)),
    _pic("contact", "Contact: " + ", ".join(f"{k} {v}" for k, v in CONTACTS)),
]) + "\n"
with open(os.path.join(os.path.dirname(OUT), "README.md"), "w", encoding="utf-8") as f:
    f.write(readme)
print("README.md written")
