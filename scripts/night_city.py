"""Draws the night-city SVGs. With GITHUB_TOKEN set it uses live data, else the snapshot below."""
import base64, json, os, random, textwrap, urllib.request
from html import escape
from pathlib import Path

USER = "Vinzz006"
OUT = Path(__file__).resolve().parent.parent / "night"
ROOFS = ["#a855f7", "#22d3ee", "#40d9c4", "#6d28d9"]
FONT = "'Segoe UI',Ubuntu,Helvetica,Arial,sans-serif"

DATA = {"contrib": 464, "nights": 65, "stars": 98, "followers": 9, "repos": 45, "streak": 10,
        "langs": [("TypeScript", 56), ("Python", 26), ("JavaScript", 8), ("Dart", 5), ("HTML", 2)],
        "days": None, "repo_stars": {}}

def fetch():
    q = """query($u:String!){user(login:$u){avatarUrl(size:232) followers{totalCount}
    contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}
    repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC){totalCount nodes{name isFork stargazerCount
    languages(first:10){edges{size node{name}}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": USER}}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    u = json.load(urllib.request.urlopen(req))["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    streak, i = 0, len(days) - 1
    if days[i] == 0: i -= 1          # today isn't over yet
    while i >= 0 and days[i]: streak, i = streak + 1, i - 1
    repos = u["repositories"]["nodes"]
    size = {}
    for r in repos:
        if not r["isFork"]:
            for e in r["languages"]["edges"]:
                size[e["node"]["name"]] = size.get(e["node"]["name"], 0) + e["size"]
    total = sum(size.values()) or 1
    DATA.update(contrib=cal["totalContributions"], nights=sum(d > 0 for d in days), streak=streak,
        followers=u["followers"]["totalCount"], repos=u["repositories"]["totalCount"],
        stars=sum(r["stargazerCount"] for r in repos), days=days,
        repo_stars={r["name"]: r["stargazerCount"] for r in repos},
        langs=[(n, round(s * 100 / total)) for n, s in sorted(size.items(), key=lambda x: -x[1])[:5]])
    (OUT / "avatar.jpg").write_bytes(urllib.request.urlopen(u["avatarUrl"]).read())

def text(x, y, s, size=16, fill="#a5b4fc", weight=600, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" {extra}>{escape(str(s))}</text>'

def label(x, y, s):
    return text(x, y, s.upper(), 13, "#c4b5fd", 800, 'letter-spacing="3"')

def building(x, y, w, h, roof, rng):
    """Isometric tower; (x, y) is the bottom front corner."""
    a, b = w / 2, w / 4
    s = f'<path d="M{x} {y}l{-a} {-b}v{-h}l{a} {b}z" fill="#0c0a26"/><path d="M{x} {y}l{a} {-b}v{-h}l{-a} {b}z" fill="#19143f"/>'
    s += f'<path d="M{x} {y-h}l{-a} {-b}l{a} {-b}l{a} {b}z" fill="{roof}"/>'
    k = max(2, w / 11)
    for side in (-1, 1):
        for row in range(int((h - 6) // (k * 2.6))):
            if rng.random() < .45:
                wx = x + side * a * rng.choice((.3, .65)) - k / 2
                wy = y - abs(wx - x) / 2 - 8 - row * k * 2.6 - k
                s += f'<rect x="{wx:.1f}" y="{wy:.1f}" width="{k:.1f}" height="{k*1.5:.1f}" class="w{int(wx*7 + wy*3) % 6}" fill="{rng.choice(["#fde68a","#fde68a","#67e8f9","#f0abfc"])}"/>'
    return s

def strip(x0, x1, base, rng, tall=30):
    s = ""
    for row in (0, 1):
        x = x0 + row * 10
        while x < x1:
            s += building(x, base - 14 + row * 10, 20, rng.randint(6, tall), rng.choice(ROOFS), rng)
            x += 22
    return s

def svg(name, w, h, body, moon=None, seed=1):
    rng = random.Random(seed)
    stars = "".join(f'<circle cx="{rng.randint(4,w-4)}" cy="{rng.randint(4,int(h*.7))}" r="{rng.choice((.7,1,1.4))}" fill="#fff" opacity="{rng.uniform(.3,.9):.2f}"/>' for _ in range(w * h // 6000))
    m = ""
    if moon:
        mx, my, r = moon
        m = f'<circle cx="{mx}" cy="{my}" r="{r*2}" fill="url(#glow)"/><circle cx="{mx}" cy="{my}" r="{r}" fill="#fef9c3"/>'
    (OUT / f"{name}.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}">
<style>@keyframes tw{{0%,55%,100%{{opacity:1}}70%,85%{{opacity:.15}}}}.w1{{animation:tw 3.2s infinite}}.w2{{animation:tw 4.5s 1.1s infinite}}.w3{{animation:tw 5.7s 2.3s infinite}}.w4{{animation:tw 6.8s .6s infinite}}@media (prefers-reduced-motion:reduce){{rect{{animation:none!important}}}}</style>
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05010f"/><stop offset="1" stop-color="#3b0f5c"/></linearGradient>
<radialGradient id="glow"><stop offset=".35" stop-color="#fef9c3" stop-opacity=".45"/><stop offset="1" stop-color="#fef9c3" stop-opacity="0"/></radialGradient>
<clipPath id="card"><rect width="{w}" height="{h}" rx="18"/></clipPath></defs>
<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="url(#sky)"/>{stars}{m}{body}</g></svg>''', encoding="utf-8")

def header():
    img = base64.b64encode((OUT / "avatar.jpg").read_bytes()).decode()
    rng = random.Random(2)
    b = text(36, 52, "@" + USER.lower(), 13, "#c4b5fd", 800, 'letter-spacing="1"')
    b += text(34, 107, "Vinesh Shanmugam", 50, "#fff", 900)
    b += text(36, 141, "AI/ML Developer | Full-Stack Developer | IoT & Embedded Systems", 17)
    b += text(36, 166, "Building AI that talks to real hardware", 17)
    b += text(36, 193, "Chennai", 13, "#c4b5fd", 800)
    b += strip(0, 890, 307, rng, 55)
    b += f'<defs><clipPath id="face"><circle cx="734" cy="115" r="58"/></clipPath></defs>'
    b += f'<image href="data:image/jpeg;base64,{img}" x="676" y="57" width="116" height="116" clip-path="url(#face)"/>'
    b += '<circle cx="734" cy="115" r="61" fill="none" stroke="#fef9c3" stroke-width="6"/>'
    svg("header", 880, 307, b, (734, 115, 66), 2)

def city():
    rng = random.Random(3)
    days = DATA["days"]
    if not days:   # placeholder skyline until the first live run
        days = [rng.randint(1, 14) if rng.random() < (.55 if i > 220 else .03) else 0 for i in range(364)]
    b = ""
    for i, c in enumerate(days):           # back to front: week by week
        wk, d = divmod(i, 7)
        x, y = 80 + wk * 13.2 - d * 7, 165 + wk * 4.1 + d * 4.6
        b += f'<path d="M{x} {y}l-6 -3l6 -3l6 3z" fill="#2e1065"/>'
        if c:
            h = 18 + min(c, 14) * 6
            b += building(x, y, 13, h, ROOFS[2 if c > 11 else 1 if c > 8 else 0], rng)
    b += label(36, 370, "Night city") + text(34, 410, DATA["contrib"], 40, "#fff", 900)
    b += text(36, 434, f'contributions · {DATA["nights"]} nights lit', 14)
    svg("city", 880, 460, b, (778, 80, 40), 3)

def stats():
    b = label(36, 42, "After hours")
    for i, (k, t) in enumerate([("stars", "stars"), ("followers", "followers"), ("repos", "repositories"), ("streak", "nights in a row")]):
        x = 36 + i * 209
        b += f'<rect x="{x}" y="62" width="27" height="4" rx="2" fill="{["#40d9c4","#22d3ee","#a855f7","#fde68a"][i]}"/>'
        b += text(x, 107, DATA[k], 36, "#fff", 900) + text(x, 132, t, 13)
    svg("stats", 880, 215, b + strip(0, 890, 214, random.Random(4)), seed=4)

def langs():
    rng = random.Random(5)
    b = label(36, 42, "Built with")
    top = max(p for _, p in DATA["langs"]) or 1
    for i, (n, p) in enumerate(DATA["langs"]):
        x = 68 + i * 163
        b += building(x, 242, 62, 35 + 105 * p / top, ROOFS[[2, 1, 0, 3, 2][i]], rng)
        b += text(x + 40, 238, f"{p}%", 20, "#fff", 900) + text(x - 32, 280, n, 14)
    svg("langs", 880, 305, b, seed=5)

def section(name, title):
    b = label(36, 48, title) + strip(580, 880, 84, random.Random(title))
    svg(name, 880, 84, b, seed=title)

def card(i, slug, repo, title, desc, tech):
    rng = random.Random(repo)
    b = text(24, 48, title, 23, "#fff", 900)
    for j, line in enumerate(textwrap.wrap(desc, 46)[:3]):
        b += text(24, 80 + j * 21, line, 14)
    if repo in DATA["repo_stars"]:
        b += text(24, 178, f'★ {DATA["repo_stars"][repo]}', 15, "#fff", 800)
    b += text(24, 200, tech, 12, "#c4b5fd", 700)
    for k in range(5):
        b += building(300 + k * 27, 212, 22, rng.randint(6, 22), rng.choice(ROOFS), rng)
    b += building(370, 216, 52, rng.randint(52, 68), ROOFS[[0, 3][i % 2]], rng)
    svg("card-" + slug, 430, 224, b, seed=repo)

def button(slug, title, colour):
    b = f'<rect x="10" y="9" width="180" height="50" rx="11" fill="#0b0620" stroke="{colour}" stroke-width="2"/>'
    b += text(100, 42, title, 22, colour, 900, 'text-anchor="middle"')
    svg("btn-" + slug, 200, 68, b)

CARDS = [
    ("ibvap", "IBVAP", "IBVAP", "Intelligent Border Video Analytics Platform for MHA and SSB, problem statement 26187", "Computer Vision"),
    ("mahasetu", "MAHASETU-Web", "MahaSetu Web", "Verifiable digital service passport platform, SIH 2026, Maharashtra problem statement 26129", "Web platform"),
    ("mobile", "Mahasetu-Mobile", "MahaSetu Mobile", "Citizen app for the MahaSetu platform", "Expo · React Native"),
    ("factorylens", "FactoryLens", "FactoryLens", "Machine health and predictive maintenance for DC motors", "Predictive maintenance"),
    ("croptwin", "CropTwin", "CropTwin", "Self-evolving AI digital twin for crop health", "AI · Agriculture"),
    ("tinyml", "TinyML-Human-Activity-Fall-Detection", "TinyML Fall Detection", "Real-time activity and fall detection on an ESP32 wearable", "TinyML · ESP32"),
    ("railsafe", "RailSafe-AI", "RailSafe AI", "Handheld screening assistant and luggage surveillance for Indian Railways", "AI · Public safety"),
    ("transit", "Transit-Assist", "Transit Assist India", "Low-data bilingual PWA for Chennai MTC buses and CMRL Metro, built on free and open-source tools", "PWA"),
]

if __name__ == "__main__":
    if os.environ.get("GITHUB_TOKEN"): fetch()
    header(); city(); stats(); langs()
    for n, t in [("sec-projects", "Skyline landmarks"), ("sec-more", "More builds"), ("sec-toolkit", "Toolkit"), ("sec-connect", "Find me downtown")]:
        section(n, t)
    for i, c in enumerate(CARDS): card(i, *c)
    for s, t, c in [("github", "GitHub", "#40d9c4"), ("web", "Website", "#22d3ee"), ("linkedin", "LinkedIn", "#a855f7"), ("email", "Email", "#fde68a")]:
        button(s, t, c)
