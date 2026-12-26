#!/usr/bin/env python3
"""Draws every picture on the profile: python3 tools/draw.py [calendar.json]

Plain Python, nothing to install. Letters are outlines (tools/glyphs.json), so
the pictures look the same everywhere and load no fonts. Movement is CSS on
transform and opacity only, and stops for people who prefer reduced motion.
"""
import json
import math
import random
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLYPHS = json.loads((ROOT / "tools/glyphs.json").read_text())
ART = ROOT / "art"

DARK = dict(
    sky=["#080C1F", "#1B1A45", "#53315F", "#C46A5B", "#F2B273"],
    sea=["#33406F", "#1E2E5C", "#142248", "#0B1533"],
    crest="#F2B273", ink="#F6F1E7", soft="#B9BCD8", gold="#F2B273", stone="#0D1230", stone_hi="#4A3557",
    sun="#FFE3B0", card="#0E1430", edge="#262E55", tile="#171F45", motif="#8FD9E3", tide=["#F2B273", "#8B6FD6", "#1B2450"],
    sail="#F6E6CC", hull="#0A0F26",
)
LIGHT = dict(
    sky=["#BFE6EE", "#D8F0F0", "#F4F1E2", "#FCE6C6", "#FBD3A6"],
    sea=["#8CCFD3", "#54B2BE", "#2F93A6", "#1F7389"],
    crest="#FFFFFF", ink="#12243F", soft="#3F5870", gold="#8A4B1D", stone="#C9A27A", stone_hi="#F1D9B7",
    sun="#FFF6DC", card="#FFFDF8", edge="#E4D9C6", tile="#E3F2F2", motif="#14697B", tide=["#1F7389", "#54B2BE", "#D5EEEE"],
    sail="#FFFFFF", hull="#6B4326",
)

STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def width(text, size, weight=400, gap=0):
    g = GLYPHS["weights"][str(weight)]
    return sum(g[c][0] * size / 1000 + gap for c in text) - gap


def text(s, x, y, size, fill, weight=400, anchor="start", gap=0, extra=""):
    """`s` as one path, its baseline at (x, y)."""
    g, k = GLYPHS["weights"][str(weight)], size / 1000
    if anchor != "start":
        x -= width(s, size, weight, gap) * (0.5 if anchor == "middle" else 1)
    d = []
    for c in s:
        adv, cmds = g[c]
        for op, *p in cmds:
            d.append(op + " ".join(n(v * k + (x if i % 2 == 0 else y)) for i, v in enumerate(p)))
        x += adv * k + gap
    return f'<path fill="{fill}" d="{"".join(d)}"{extra}/>'


def wrap(s, size, room):
    lines, line = [], ""
    for word in s.split():
        longer = f"{line} {word}".strip()
        if width(longer, size) > room and line:
            lines.append(line)
            line = word
        else:
            line = longer
    return lines + [line]


def svg(w, h, title, style, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{title}</title><style>{style}{STILL}</style>{body}</svg>\n"
    )


def swell(y, height, period, bottom, turns):
    """A sea surface that repeats every `period`, wide enough to slide one."""
    d = f"M0 {n(y)}"
    for i in range(turns):
        x = i * period
        d += (
            f"C{n(x + period * .18)} {n(y - height)} {n(x + period * .32)} {n(y - height)} {n(x + period * .5)} {n(y)}"
            f"S{n(x + period * .82)} {n(y + height)} {n(x + period)} {n(y)}"
        )
    return d + f"V{bottom}H0Z"


def boat(c, x, y, k=1.0):
    """A felucca under its one tall sail."""
    return (
        f'<g transform="translate({n(x)} {n(y)}) scale({k})">'
        f'<path fill="{c["sail"]}" d="M4 -8C2 -40 -8 -78 -30 -104C10 -92 40 -56 48 -14Q24 -18 4 -8Z"/>'
        f'<path stroke="{c["hull"]}" stroke-width="2.6" stroke-linecap="round" d="M2 0V-62M-32 -106L50 -12"/>'
        f'<path fill="{c["hull"]}" d="M-42 -6Q0 4 46 -8Q36 14 8 14H-14Q-34 12 -42 -6Z"/></g>'
    )


def pharos(c, dark):
    """The old lighthouse of Alexandria: a square, an octagon and a drum."""
    lit = "#FFD88A" if dark else "#FFFFFF"
    hi, lo = c["stone_hi"], c["stone"]
    window = "#FFCF87" if dark else "#8E6A48"
    s = f'<path fill="{lo}" d="M876 300Q930 268 1010 270H1150Q1230 272 1280 292V330H860Z"/>'
    s += f'<path fill="{hi}" d="M1036 272L1044 176H1116L1124 272Z"/><path fill="{lo}" d="M1080 176H1116L1124 272H1080Z"/>'
    s += f'<path fill="{hi}" d="M1038 168H1122V178H1038Z"/><path fill="{lo}" d="M1080 168H1122V178H1080Z"/>'
    s += f'<path fill="{hi}" d="M1054 168L1058 116H1102L1106 168Z"/><path fill="{lo}" d="M1080 116H1102L1106 168H1080Z"/>'
    s += f'<path fill="{hi}" d="M1053 110H1107V118H1053Z"/><path fill="{lo}" d="M1080 110H1107V118H1080Z"/>'
    s += f'<path fill="{hi}" d="M1066 110V84H1094V110Z"/><path fill="{lo}" d="M1080 84H1094V110H1080Z"/>'
    s += f'<path fill="{lit}" d="M1069 66H1091V84H1069Z"/><path fill="{hi}" d="M1062 66Q1066 50 1080 46Q1094 50 1098 66ZM1078.5 36H1081.5V48H1078.5Z"/><path fill="{lo}" d="M1080 46Q1094 50 1098 66H1080Z"/>'
    for x, y in ((1062, 200), (1094, 200), (1062, 232), (1094, 232), (1074, 136)):
        s += f'<path fill="{window}" opacity=".8" d="M{x} {y}v14h8v-14a4 4 0 0 0 -8 0Z"/>'
    return s


def header(c, dark):
    w, h, sky = 1280, 420, c["sky"]
    style = (
        "@keyframes a{to{transform:translateX(-320px)}}@keyframes b{to{transform:translateX(-400px)}}"
        "@keyframes sweep{0%{transform:scaleX(1);opacity:.55}25%{transform:scaleX(.02);opacity:.95}"
        "50%{transform:scaleX(-1);opacity:.55}75%{transform:scaleX(-.02);opacity:.1}100%{transform:scaleX(1);opacity:.55}}"
        "@keyframes blink{50%{opacity:.15}}@keyframes glint{50%{opacity:.25;transform:scaleX(.6)}}"
        "@keyframes sail{from{transform:translateX(-90px)}to{transform:translateX(90px)}}"
        "@keyframes bob{50%{transform:translateY(5px) rotate(1.6deg)}}"
        "@keyframes rise{from{opacity:0;transform:translateY(14px)}}@keyframes gull{50%{transform:scaleY(.35)}}"
        "@keyframes glide{to{transform:translate(120px,-26px)}}"
        ".a{animation:a 26s linear infinite}.b{animation:b 19s linear infinite}.c{animation:a 13s linear infinite}.d{animation:b 9s linear infinite}"
        ".beam{transform-origin:1080px 75px;animation:sweep 12s ease-in-out infinite}"
        ".s1{animation:blink 5s ease-in-out infinite}.s2{animation:blink 7s ease-in-out 2s infinite}"
        ".g{transform-box:fill-box;transform-origin:center;animation:glint 4s ease-in-out infinite}.g2{animation-delay:-2s}"
        ".sail{animation:sail 46s ease-in-out infinite alternate}.bob{transform-box:fill-box;transform-origin:50% 100%;animation:bob 6s ease-in-out infinite}"
        ".t1{animation:rise .9s ease-out both}.t2{animation:rise .9s .15s ease-out both}.t3{animation:rise .9s .3s ease-out both}"
        ".gull{transform-box:fill-box;transform-origin:center;animation:gull 1.6s ease-in-out infinite}.glide{animation:glide 24s ease-in-out infinite alternate}"
    )
    stops = "".join(f'<stop offset="{o}" stop-color="{s}"/>' for o, s in zip((0, 0.3, 0.55, 0.72, 0.8), sky))
    b = (
        f'<defs><clipPath id="r"><rect width="{w}" height="{h}" rx="28"/></clipPath>'
        f'<linearGradient id="k" x2="0" y2="1">{stops}</linearGradient>'
        f'<radialGradient id="u"><stop stop-color="{c["sun"]}" stop-opacity=".9"/><stop offset=".3" stop-color="{c["sun"]}" stop-opacity=".35"/><stop offset="1" stop-color="{c["sun"]}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="l"><stop stop-color="#FFE2A6" stop-opacity=".9"/><stop offset=".25" stop-color="#FFE2A6" stop-opacity=".4"/><stop offset=".6" stop-color="#FFE2A6" stop-opacity=".1"/><stop offset=".9" stop-color="#FFE2A6" stop-opacity="0"/></linearGradient></defs>'
        f'<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="url(#k)"/>'
    )
    if dark:
        rnd = random.Random(32)
        for cls in ("s1", "s2", ""):
            dots = "".join(
                f"M{n(rnd.uniform(20, 1260))} {n(rnd.uniform(14, 190))}h0" for _ in range(26)
            )
            b += f'<path class="{cls}" stroke="#FFF6E0" stroke-width="{rnd.choice((1.8, 2.2, 2.6))}" stroke-linecap="round" opacity=".8" d="{dots}"/>'
    b += f'<circle cx="800" cy="296" r="190" fill="url(#u)"/><circle cx="800" cy="296" r="34" fill="{c["sun"]}"/>'
    if dark:
        b += '<g class="beam"><path fill="url(#l)" d="M1080 70L1840 8V142L1080 80Z"/></g>'
    else:
        gull = "M-16 0Q-8 -10 0 0Q8 -10 16 0"
        b += '<g class="glide">' + "".join(
            f'<g transform="translate({x} {y}) scale({k})"><path class="gull" style="animation-delay:-{t}s" fill="none" stroke="{c["ink"]}" stroke-width="2.6" stroke-linecap="round" d="{gull}"/></g>'
            for x, y, k, t in ((860, 120, 1, 0), (905, 96, 0.75, 0.6), (828, 88, 0.6, 1.1))
        ) + "</g>"
    b += pharos(c, dark)
    sea = c["sea"]
    b += f'<path class="a" fill="{sea[0]}" d="{swell(300, 5, 160, h, 11)}"/>'
    for i, (gw, gy) in enumerate(((92, 312), (60, 322), (116, 334), (74, 347))):
        b += f'<path class="g{" g2" if i % 2 else ""}" stroke="{c["sun"]}" stroke-width="3" stroke-linecap="round" opacity=".7" d="M{800 - gw / 2} {gy}h{gw}"/>'
    b += f'<path class="b" fill="{sea[1]}" d="{swell(330, 8, 200, h, 9)}"/>'
    b += f'<g class="sail"><g class="bob">{boat(c, 620, 344, .72)}</g></g>'
    b += f'<path class="c" fill="{sea[2]}" d="{swell(356, 10, 320, h, 6)}"/><path class="d" fill="{sea[3]}" d="{swell(386, 11, 400, h, 5)}"/>'
    ar_w, ar = GLYPHS["name_ar"]
    b += f'<g class="t1" fill="{c["gold"]}"><path transform="translate(70 84) scale(.36)" d="{ar}"/></g>'
    b += f'<g class="t2">{text("Ahmad Hamdi", 64, 166, 78, c["ink"], 600, gap=-1.2)}</g>'
    b += f'<g class="t3">{text("Fast, native tools, made in Alexandria, Egypt", 70, 214, 25, c["ink"], 400)}</g></g>'
    return svg(w, h, "Ahmad Hamdi. Fast, native tools, made in Alexandria, Egypt.", style, b)


# The little moving picture of each project, in a 120 by 120 tile.
def motif(kind, c):
    m, g = c["motif"], c["gold"]
    line = f'fill="none" stroke="{m}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "retry":
        return (
            f'<g class="spin"><path {line} d="M91.5 54.4A32 32 0 1 1 80.6 35.5"/><path {line} d="M78.2 21.7L80.6 35.5H66.6"/></g>'
            f'<path fill="none" stroke="{g}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" d="M49 61L57 69L72 52"/>'
        )
    if kind == "disc":
        return (
            f'<circle cx="60" cy="60" r="36" {line}/><g class="spin"><path {line} opacity=".55" d="M60 38A22 22 0 0 1 82 60"/>'
            f'<path {line} opacity=".55" d="M60 82A22 22 0 0 1 38 60"/></g><circle cx="60" cy="60" r="7" fill="{g}"/>'
        )
    if kind == "code":
        return (
            f'<path {line} d="M42 34Q32 34 32 44V52Q32 60 24 60Q32 60 32 68V76Q32 86 42 86M78 34Q88 34 88 44V52Q88 60 96 60Q88 60 88 68V76Q88 86 78 86"/>'
            f'<path class="blink" stroke="{g}" stroke-width="6" stroke-linecap="round" d="M60 48V72"/>'
        )
    if kind == "chess":
        sq = "".join(
            f'<rect x="{24 + 18 * x}" y="{24 + 18 * y}" width="18" height="18" fill="{m}" opacity=".28"/>'
            for x in range(4) for y in range(4) if (x + y) % 2
        )
        return (
            f'<rect x="24" y="24" width="72" height="72" rx="4" fill="none" stroke="{m}" stroke-width="3" opacity=".6"/>{sq}'
            f'<g class="hop"><circle cx="51" cy="71" r="5.5" fill="{g}"/><path fill="{g}" d="M46 82Q50 78 49 74H53Q52 78 56 82Q58 84 57 86H45Q44 84 46 82Z"/></g>'
        )
    if kind == "seal":
        return (
            f'<path {line} d="M60 24L90 34V58Q90 82 60 96Q30 82 30 58V34Z"/>'
            f'<path class="draw" pathLength="100" fill="none" stroke="{g}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" d="M47 60L57 70L75 49"/>'
        )
    return (  # frames
        f'<rect x="38" y="28" width="58" height="44" rx="7" {line} opacity=".45"/><g class="swap"><rect x="24" y="44" width="62" height="48" rx="7" fill="{c["tile"]}" stroke="{m}" stroke-width="5"/>'
        f'<path fill="{m}" d="M31 85L46 66L56 77L64 69L79 85Z"/><circle cx="69" cy="58" r="5" fill="{g}"/></g>'
    )


CARD_STYLE = (
    "@keyframes spin{to{transform:rotate(360deg)}}@keyframes blink{0%,45%{opacity:1}50%,95%{opacity:.1}}"
    "@keyframes hop{0%,20%{transform:none}30%,60%{transform:translateY(-36px)}70%,to{transform:none}}"
    "@keyframes draw{0%{stroke-dashoffset:100}25%,85%{stroke-dashoffset:0}to{stroke-dashoffset:-100}}"
    "@keyframes swap{50%{transform:translate(8px,-8px)}}"
    ".spin{transform-origin:60px 60px;animation:spin 9s linear infinite}.blink{animation:blink 1.4s linear infinite}"
    ".hop{animation:hop 5s ease-in-out infinite}.draw{stroke-dasharray:100;animation:draw 6s ease-in-out infinite}"
    ".swap{animation:swap 5s ease-in-out infinite}"
)

LANG = {"Rust": "#DEA584", "Go": "#00ADD8", "Zig": "#EC915C", "Image": "#8B6FD6"}

PROJECTS = [
    ("it", "Go", "retry", "Error handling, retries, timing and other everyday helpers for Go."),
    ("mandara-os", "Image", "disc", "Fedora as a bootable desktop image with Mandara inside, rebuilt with every release."),
    ("super-lang", "Rust", "code", "A compiled, statically typed language with no garbage collector and nothing to free."),
    ("mujrim", "Rust", "chess", "A chess engine with a desktop app, a study workspace and tournaments."),
    ("aman", "Rust", "seal", "Signs release files, can ask several people to agree, and checks them when they run."),
    ("wallfetch", "Zig", "frames", "Downloads wallpapers, skips the ones you have and changes them on a timer."),
]


def card(c, name, lang, kind, words):
    w, h = 640, 208
    b = (
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="22" fill="{c["card"]}" stroke="{c["edge"]}" stroke-width="2"/>'
        f'<rect x="28" y="28" width="152" height="152" rx="18" fill="{c["tile"]}"/><g transform="translate(28 28) scale(1.267)">{motif(kind, c)}</g>'
        + text(name, 208, 62, 31, c["ink"], 600)
    )
    for i, line in enumerate(wrap(words, 20.5, 400)):
        b += text(line, 208, 95 + 27 * i, 20.5, c["soft"], 400)
    label = "Bootable image" if lang == "Image" else lang
    b += f'<circle cx="{w - 38 - width(label, 17)}" cy="50" r="6.5" fill="{LANG[lang]}"/>' + text(label, w - 28, 56, 17, c["soft"], 400, "end")
    return svg(w, h, f"{name}: {words}", CARD_STYLE, b)


def tide(c, cal, dark):
    """The last year of contributions as a sea: one swell a week."""
    w, h, floor, top, left, right, quay = 1280, 300, 246, 92, 40, 1176, 1240
    weeks = [(date.fromisoformat(k["contributionDays"][0]["date"]), sum(d["contributionCount"] for d in k["contributionDays"])) for k in cal["weeks"]]
    most = max(v for _, v in weeks) or 1
    # This curve keeps quiet weeks visible beside the busiest ones.
    ys = [floor - 8 - (floor - 8 - top) * (v / most) ** 0.4 for _, v in weeks]
    xs = [left + (right - left) * i / (len(ys) - 1) for i in range(len(ys))]

    def line(k, dy):
        p = [(x, floor - (floor - y) * k + dy) for x, y in zip(xs, ys)]
        d = f"M{n(p[0][0])} {n(p[0][1])}"
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            m = (x0 + x1) / 2
            d += f"C{n(m)} {n(y0)} {n(m)} {n(y1)} {n(x1)} {n(y1)}"
        return d + f"H{quay}"

    t = c["tide"]
    style = (
        "@keyframes rise{from{transform:scaleY(0)}}@keyframes ebb{50%{transform:scaleY(.94)}}@keyframes bob{50%{transform:translateY(5px) rotate(2deg)}}"
        "@keyframes run{to{stroke-dashoffset:-1000}}"
        f".r{{transform-origin:0 {floor}px;animation:rise 1.4s cubic-bezier(.2,.8,.2,1) both}}.e{{transform-origin:0 {floor}px;animation:ebb 7s ease-in-out infinite}}.f{{animation-delay:-3s}}"
        ".bob{transform-box:fill-box;transform-origin:50% 100%;animation:bob 5s ease-in-out infinite}"
        ".run{stroke-dasharray:60 940;animation:run 14s linear infinite}"
    )
    b = (
        f'<defs><linearGradient id="t" x2="0" y2="1"><stop stop-color="{t[0]}"/><stop offset=".55" stop-color="{t[1]}"/><stop offset="1" stop-color="{t[2]}"/></linearGradient></defs>'
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="26" fill="{c["card"]}" stroke="{c["edge"]}" stroke-width="2"/>'
    )
    total = f'{cal["totalContributions"]:,}'
    b += text(total, left, 62, 36, c["ink"], 600) + text("contributions in the last year", left + width(total, 36, 600) + 14, 62, 20, c["soft"])
    end = f"V{floor}H{left}Z"
    b += '<g class="r">'
    b += f'<path class="e f" fill="{t[1]}" opacity=".22" d="{line(1.12, 0)}{end}"/><path class="e" fill="url(#t)" opacity=".9" d="{line(1, 0)}{end}"/>'
    b += f'<path class="e run" pathLength="1000" fill="none" stroke="{c["crest"] if dark else "#FFFFFF"}" stroke-width="4" stroke-linecap="round" d="{line(1, 0)}"/></g>'
    b += f'<path stroke="{c["edge"]}" stroke-width="2" d="M{left} {floor}H{quay}"/>'
    seen = None
    for x, (day, _) in zip(xs, weeks):
        if day.month != seen and seen is not None:
            b += text(day.strftime("%b"), x, 274, 16, c["soft"])
        seen = day.month
    # The boat rides this week's water.
    b += f'<g class="bob">{boat(c, 1210, ys[-1] + 3, .5)}</g>'
    return svg(w, h, f"{total} contributions in the last year, one swell a week", style, b)


def main():
    ART.mkdir(exist_ok=True)
    cal = None
    if len(sys.argv) > 1:
        cal = json.loads(Path(sys.argv[1]).read_text())["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    for mode, c in (("dark", DARK), ("light", LIGHT)):
        pictures = {"header": header(c, mode == "dark")}
        pictures.update({f"project-{p[0]}": card(c, *p) for p in PROJECTS})
        if cal:
            pictures["tide"] = tide(c, cal, mode == "dark")
        for name, picture in pictures.items():
            (ART / f"{name}-{mode}.svg").write_text(picture)


if __name__ == "__main__":
    main()
