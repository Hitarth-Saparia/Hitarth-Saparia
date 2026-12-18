#!/usr/bin/env python3
"""Builds profile.svg. Pulls live GitHub stats when GITHUB_TOKEN is set,
otherwise falls back to the defaults below."""
import json, math, os, urllib.request

USER = "Hitarth-Saparia"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "profile.svg")

DEFAULTS = {
    "contributions": 259, "repos": 11, "starred": 9, "followers": 4,
    "langs": [("HTML", 59), ("PYTHON", 13), ("JAVASCRIPT", 10), ("TYPESCRIPT", 8), ("OTHER", 10)],
}

# ------------------------------------------------------------------ live data
def fetch_stats():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return DEFAULTS
    q = """query($u:String!){user(login:$u){
      followers{totalCount}
      starredRepositories{totalCount}
      repositories(ownerAffiliations:OWNER, privacy:PUBLIC){totalCount}
      contributionsCollection{contributionCalendar{totalContributions}}
      langRepos:repositories(first:100, ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false){nodes{
        languages(first:10, orderBy:{field:SIZE, direction:DESC}){edges{size node{name}}}}}}}"""
    try:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": q, "variables": {"u": USER}}).encode(),
            headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
        u = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]
        sizes = {}
        for repo in u["langRepos"]["nodes"]:
            for e in repo["languages"]["edges"]:
                sizes[e["node"]["name"].upper()] = sizes.get(e["node"]["name"].upper(), 0) + e["size"]
        total = sum(sizes.values()) or 1
        top = sorted(sizes.items(), key=lambda kv: -kv[1])[:4]
        langs = [(n, round(100 * s / total)) for n, s in top]
        langs.append(("OTHER", max(0, 100 - sum(p for _, p in langs))))
        return {
            "contributions": u["contributionsCollection"]["contributionCalendar"]["totalContributions"],
            "repos": u["repositories"]["totalCount"],
            "starred": u["starredRepositories"]["totalCount"],
            "followers": u["followers"]["totalCount"],
            "langs": langs,
        }
    except Exception as ex:  # keep last known good values
        print("stats fetch failed, using defaults:", ex)
        return DEFAULTS

# ------------------------------------------------------------------ helpers
W = 800
INK, MUTE, LIME = "#f7f7fb", "#a5a5b3", "#a5dd2c"
SANS = "font-family='\"Inter\", system-ui, -apple-system, \"Segoe UI\", sans-serif'"
MONO = 'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"'
starts = set()

def A(s, content, kind="fade"):
    starts.add((s, kind))
    return f'<g class="a {kind}" style="animation-name:{kind}{str(s).replace(".", "_")}">{content}</g>'

def kf(s, kind):
    n, e = f'{kind}{str(s).replace(".", "_")}', s + 4
    if kind == "fade":
        return f"@keyframes {n}{{0%,{s}%{{opacity:0;transform:translateY(8px)}}{e}%,94%{{opacity:1;transform:none}}100%{{opacity:0;transform:none}}}}"
    t = "scaleX" if kind == "x" else "scaleY"
    return f"@keyframes {n}{{0%,{s}%{{opacity:1;transform:{t}(0)}}{e+2}%,94%{{opacity:1;transform:{t}(1)}}100%{{opacity:0;transform:{t}(1)}}}}"

def wave(amp, period, phase_sign, fn):
    pts = []
    x = -320
    step = 8 if fn == "cos" else 6
    while x <= 1120:
        k = 2 * math.pi * (x + 320) / period
        y = 80 - amp * math.cos(k) if fn == "cos" else 80 + amp * math.sin(k)
        pts.append(f"{'M' if x == -320 else 'L'} {x} {y:.2f}")
        x += step
    return " ".join(pts)

def esc(t):
    return t.replace("&", "&amp;")

# ------------------------------------------------------------------ build
def build(d):
    starts.clear()
    H = {"header": 240, "about": 320, "skills": 238, "projects": 270, "stats": 260, "footer": 160}
    OFF, y = {}, 0
    for k, h in H.items():
        OFF[k] = y
        y += h
    total_h = y
    body = []

    # header
    corner = f'<rect x="40" y="42" width="22" height="2" fill="{LIME}"/><rect x="40" y="42" width="2" height="22" fill="{LIME}"/>'
    s = f'<g transform="translate(0 {OFF["header"]})">'
    s += A(0.5, f'<g opacity="0.6">{corner}</g><g transform="translate(800 0) scale(-1 1)"><g opacity="0.6">{corner}</g></g>')
    s += A(1, f'<text x="400" y="128" text-anchor="middle" fill="{INK}" {SANS} font-size="56" font-weight="700" letter-spacing="-1.5">Hitarth Saparia</text>')
    s += A(3, f'<rect x="190" y="154" width="420" height="2" rx="1" fill="{LIME}"/>', "x")
    s += A(4, f'<text x="400" y="190" text-anchor="middle" fill="{MUTE}" {MONO} font-size="13" letter-spacing="2">FULL STACK  ·  AI &amp; DATA SCIENCE ENGINEER  ·  PUNE</text>')
    body.append(s + "</g>")

    # about
    s = f'<g transform="translate(0 {OFF["about"]})">'
    s += A(6, f'<rect x="32" y="32" width="3" height="256" rx="1.5" fill="{LIME}"/>', "y")
    s += A(7, f'<text x="56" y="86" fill="{INK}" {SANS} font-size="32" font-weight="700">Hi, I&apos;m Hitarth Saparia.</text>')
    bio = ["I&apos;m a B.Tech student in AI &amp; Data Science who turns data into models and",
           "models into useful products. I&apos;m interested in machine learning, deep",
           "learning, LLMs, and agentic AI. Currently sharpening my skills in Python, data",
           "analysis, and applied ML."]
    tsp = "".join(f'<tspan x="56" dy="{0 if i == 0 else 22}">{l}</tspan>' for i, l in enumerate(bio))
    s += A(9, f'<text x="56" y="136" fill="{MUTE}" {SANS} font-size="15">{tsp}</text>')
    def pill(x, w, t):
        return (f'<g transform="translate({x} 240.9)"><rect width="{w}" height="20.13" rx="10.06" fill="{LIME}" fill-opacity="0.12" stroke="{LIME}" stroke-opacity="0.4"/>'
                f'<text x="{w/2}" y="10.06" fill="{INK}" font-size="11" {MONO} text-anchor="middle" dominant-baseline="middle">{t}</text></g>')
    s += A(11, pill(56, 134, "Open to full-time"))
    s += A(12, pill(198, 81, "Freelance"))
    s += A(13, pill(287, 88, "Agentic AI"))
    body.append(s + "</g>")

    # skills
    s = f'<g transform="translate(0 {OFF["skills"]})">'
    s += A(14, f'<text x="56" y="56" fill="{INK}" {SANS} font-size="30" font-weight="700" letter-spacing="-0.6">Stack.</text>')
    s += A(14.5, f'<rect x="56" y="74" width="56" height="3" rx="1.5" fill="{LIME}"/>', "x")
    s += A(15, f'<text x="56" y="104" fill="{MUTE}" {SANS} font-size="13" font-weight="500" letter-spacing="0.3">8 tools I reach for daily.</text>')
    chips = [("PYTHON",64,134,79),("SQL",153,134,52.6),("PANDAS",215.6,134,79),("NUMPY",304.6,134,70.2),
             ("SCIKIT-LEARN",384.8,134,130.8),("PYTORCH",525.6,134,87.8),("TENSORFLOW",623.4,134,113.2),("JUPYTER",356,172,87.8)]
    for i, (t, x, yy, w) in enumerate(chips):
        s += A(16 + i * 0.8, f'<rect x="{x}" y="{yy}" width="{w}" height="28" rx="14" fill="#000" stroke="{MUTE}" stroke-opacity="0.55"/>'
               f'<text x="{x+w/2}" y="{yy+14}" fill="{INK}" {MONO} font-size="13" letter-spacing="0.8" text-anchor="middle" dominant-baseline="middle">{t}</text>')
    body.append(s + "</g>")

    # projects
    s = f'<g transform="translate(0 {OFF["projects"]})">'
    s += A(23, f'<text x="56" y="56" fill="{INK}" {SANS} font-size="30" font-weight="700" letter-spacing="-0.6">Projects.</text>')
    s += A(23.5, f'<rect x="56" y="74" width="56" height="3" rx="1.5" fill="{LIME}"/>', "x")
    s += A(24, f'<text x="56" y="104" fill="{MUTE}" {SANS} font-size="13" font-weight="500" letter-spacing="0.3">A few things I&apos;ve built.</text>')
    cards = [
        ("music_fetcher", "AUDIO TOOL", ["Audio downloader for YouTube", "and Spotify. Saves tagged MP3s", "with cover art."]),
        ("mediguard", "HEALTHCARE", ["Healthcare safety project.", "", ""]),
        ("llm-judge-eval", "LLM · EVALUATION", ["LLM-as-judge evaluation system", "for scoring model outputs.", ""]),
    ]
    cw, gap = 218.67, 16
    for i, (name, tag, lines) in enumerate(cards):
        x = 56 + i * (cw + gap)
        txt = "".join(f'<tspan x="{x+18:.1f}" dy="{0 if j == 0 else 19}">{l}</tspan>' for j, l in enumerate(lines))
        s += A(25.5 + i * 1.3,
               f'<rect x="{x:.1f}" y="128" width="{cw}" height="132" rx="10" fill="{LIME}" fill-opacity="0.04" stroke="{MUTE}" stroke-opacity="0.3"/>'
               f'<rect x="{x:.1f}" y="128" width="3" height="132" rx="1.5" fill="{LIME}"/>'
               f'<text x="{x+18:.1f}" y="154" fill="{INK}" {MONO} font-size="13" font-weight="700">{name}</text>'
               f'<text x="{x+18:.1f}" y="184" fill="{MUTE}" {SANS} font-size="12">{txt}</text>'
               f'<text x="{x+18:.1f}" y="248" fill="{LIME}" {MONO} font-size="10" letter-spacing="1.6">{tag}</text>')
    body.append(s + "</g>")

    # activity
    s = f'<g transform="translate(0 {OFF["stats"]})">'
    s += A(29, f'<text x="56" y="56" fill="{INK}" {SANS} font-size="30" font-weight="700" letter-spacing="-0.6">Activity.</text>')
    s += A(29.5, f'<rect x="56" y="74" width="56" height="3" rx="1.5" fill="{LIME}"/>', "x")
    s += A(30, f'<text x="56" y="104" fill="{MUTE}" {SANS} font-size="13" font-weight="500" letter-spacing="0.3">Building in public, one repo at a time.</text>')
    stats = [(d["contributions"], "CONTRIBUTIONS · 1Y"), (d["repos"], "REPOSITORIES"), (d["starred"], "STARRED REPOS"), (d["followers"], "FOLLOWERS")]
    for i, (n, l) in enumerate(stats):
        x = 56 + i * 176
        s += A(31 + i * 1.2, f'<text x="{x}" y="156" fill="{INK}" {SANS} font-size="38" font-weight="700" letter-spacing="-1">{n}</text>'
               f'<text x="{x}" y="178" fill="{MUTE}" {MONO} font-size="10.5" letter-spacing="1.6">{l}</text>')
    colors = ["#a5dd2c", "#7fae22", "#5b7f19", "#3d5612", "#26262c"]
    seg, leg, x, lx = "", "", 56.0, 56
    for (n, p), c in zip(d["langs"], colors):
        w = 688 * p / 100
        if w > 2:
            seg += f'<rect x="{x:.1f}" y="206" width="{w-2:.1f}" height="6" rx="3" fill="{c}"/>'
        x += w
    for (n, p), c in list(zip(d["langs"], colors))[:4]:
        leg += (f'<circle cx="{lx+4}" cy="236" r="3.5" fill="{c}"/>'
                f'<text x="{lx+14}" y="236" fill="{MUTE}" {MONO} font-size="10.5" letter-spacing="1" dominant-baseline="middle">{esc(n)} {p}%</text>')
        lx += 170
    s += A(36, seg, "x")
    s += A(38, leg)
    body.append(s + "</g>")

    # footer
    gh = ('<path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"/><path d="M9 18c-4.51 2-5-2-7-2"/>')
    li = ('<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect width="4" height="12" x="2" y="9"/><circle cx="4" cy="4" r="2"/>')
    icon = lambda p: f'<g transform="translate(0 -7)"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="{MUTE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg></g>'
    soc = (f'<g transform="translate(210.5 94)">{icon(gh)}<text x="20" y="0" fill="{MUTE}" {MONO} font-size="12" dominant-baseline="middle">github.com/{USER}</text></g>'
           f'<g transform="translate(439.5 94)">{icon(li)}<text x="20" y="0" fill="{MUTE}" {MONO} font-size="12" dominant-baseline="middle">in/hitarth-saparia</text></g>')
    s = f'<g transform="translate(0 {OFF["footer"]})">'
    s += (f'<g mask="url(#edge-fade)"><g class="wave-back"><path d="{wave(14, 256, 1, "cos")}" stroke="url(#wave-fade-back)" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>'
          f'<g class="wave-front"><path d="{wave(9, 160, 1, "sin")}" stroke="url(#wave-fade)" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g></g>')
    s += A(41, f'<text x="400" y="70" text-anchor="middle" fill="{INK}" {SANS} font-size="14" font-weight="500">made with <tspan class="heart" fill="{LIME}">♥</tspan> by Hitarth Saparia - Machine learning, data, and LLMs. Learning by building.</text>')
    s += A(43, soc)
    body.append(s + "</g>")

    div = "".join(f'<rect x="56" y="{OFF[k]}" width="688" height="1" fill="{MUTE}" opacity="0.14"/>' for k in ("about", "skills", "projects", "stats", "footer"))
    css = """.a{animation-duration:20s;animation-timing-function:ease-out;animation-iteration-count:infinite;opacity:0}
.fade{transform-box:fill-box}.x{transform-box:fill-box;transform-origin:left center}.y{transform-box:fill-box;transform-origin:top left}
.heart{animation:beat 4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
.wave-front{animation:drift-front 12s linear infinite}.wave-back{animation:drift-back 12s linear infinite}
@keyframes beat{0%,40%{transform:scale(1)}45%{transform:scale(1.18)}50%{transform:scale(1)}55%{transform:scale(1.12)}60%,100%{transform:scale(1)}}
@keyframes drift-front{from{transform:translateX(0)}to{transform:translateX(-160px)}}
@keyframes drift-back{from{transform:translateX(0)}to{transform:translateX(256px)}}
@media (prefers-reduced-motion:reduce){.a{animation:none;opacity:1}.heart,.wave-front,.wave-back{animation:none}}
""" + "\n".join(kf(a, k) for a, k in sorted(starts))
    defs = f"""<defs>
<linearGradient id="wave-fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{LIME}" stop-opacity="0"/><stop offset="15%" stop-color="{LIME}" stop-opacity="0.45"/><stop offset="85%" stop-color="{LIME}" stop-opacity="0.45"/><stop offset="100%" stop-color="{LIME}" stop-opacity="0"/></linearGradient>
<linearGradient id="wave-fade-back" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{LIME}" stop-opacity="0"/><stop offset="15%" stop-color="{LIME}" stop-opacity="0.16"/><stop offset="85%" stop-color="{LIME}" stop-opacity="0.16"/><stop offset="100%" stop-color="{LIME}" stop-opacity="0"/></linearGradient>
<linearGradient id="edge-mask" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="white" stop-opacity="0"/><stop offset="10%" stop-color="white"/><stop offset="90%" stop-color="white"/><stop offset="100%" stop-color="white" stop-opacity="0"/></linearGradient>
<mask id="edge-fade" maskUnits="userSpaceOnUse" x="0" y="0" width="800" height="160"><rect width="800" height="160" fill="url(#edge-mask)"/></mask>
</defs>"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{total_h}" viewBox="0 0 {W} {total_h}">\n'
            f'<title>Hitarth Saparia — Full Stack &amp; AI/DS Engineer</title>\n<style>{css}</style>\n{defs}\n'
            f'<rect width="{W}" height="{total_h}" rx="14" fill="#000"/>\n{div}\n' + "\n".join(body) + "\n</svg>\n")

if __name__ == "__main__":
    svg = build(fetch_stats())
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", os.path.abspath(OUT), len(svg), "bytes")
