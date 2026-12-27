"""Figures for the post. Usage: python post/figures.py [name ...]; with no name, all of them and figures/numbers.md

Every image is an SVG built here and rendered to a 1600 px wide PNG with headless
Chrome, so the robot, the colours and the type are the same in all of them.
Needs Pillow, numpy and a Chrome binary (CHROME overrides the path).
"""

import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFont

OUT = Path(__file__).resolve().parent / "figures"
REPO = Path(__file__).resolve().parent.parent
RUNS = REPO / "runs" / "herding"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

# Sampled from post/style/, except WATER and MID.
BLUE = "#2a78d6"      # what the others say (opinions, advice, messages)
ORANGE = "#eb6834"    # casting and the golden fish
GREY = "#c9c8c3"      # robot limbs, inactive lines
MID = "#a3a29d"       # grey data marks: what the others did or plan to do, and fishing
PALE = "#e6e5e1"      # inactive fills
DARK = "#52514e"      # grey text and arrows
INK = "#0b0b0b"
WATER = "#cfe2f8"
FONT = "Helvetica, Arial, sans-serif"

DEFS = "".join(f"""
<filter id="glow-{name}" x="-80%" y="-80%" width="260%" height="260%">
  <feMorphology in="SourceAlpha" operator="dilate" radius="6"/><feGaussianBlur stdDeviation="13" result="b"/>
  <feFlood flood-color="{colour}" flood-opacity="0.75"/><feComposite in2="b" operator="in" result="g"/>
  <feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>""" for name, colour in (("blue", BLUE), ("orange", ORANGE)))

HEAD = f"""<g fill="{GREY}">
  <path d="M0 -263V-293" fill="none"/><circle cx="0" cy="-304" r="10.5"/>
  <rect x="-110.5" y="-209" width="20" height="46" rx="8"/><rect x="90.5" y="-209" width="20" height="46" rx="8"/>
</g>
<rect x="-95.5" y="-262" width="191" height="152" rx="47" fill="#fff"/>
<g stroke="none" fill="{INK}"><circle cx="-36" cy="-192" r="11.5"/><circle cx="36" cy="-192" r="11.5"/></g>
<path d="M-15.5 -158Q0 -143 15.5 -158" fill="none" stroke-width="4.5" stroke-linecap="round"/>"""


def robot(x, y, scale=1.0, held=""):
    """The robot of post/style, feet centred on (x, y). At scale 1 it is 318 tall, 226 wide.

    held: SVG in the robot's own coordinates, drawn behind the right arm (its hand is at (65, -65)).
    """
    return f"""<g transform="translate({x} {y}) scale({scale})" stroke="{INK}" stroke-width="5.5" stroke-linejoin="round">
<g fill="{GREY}">
  <rect x="-17" y="-114" width="34" height="20"/>
  <rect x="-36" y="-40" width="23" height="40" rx="9"/><rect x="13" y="-40" width="23" height="40" rx="9"/>
  <rect x="-76" y="-88" width="23" height="46" rx="10"/>
</g>
<rect x="-53" y="-99" width="106" height="72" rx="26" fill="#fff"/>
{held}
<rect x="53" y="-88" width="23" height="46" rx="10" fill="{GREY}"/>
{HEAD}</g>"""


def head(x, y, scale):
    """The robot's head alone, its face centred on (x, y)."""
    return (f'<g transform="translate({x} {y}) scale({scale}) translate(0 186)" stroke="{INK}" '
            f'stroke-width="5.5" stroke-linejoin="round">{HEAD}</g>')


def text(x, y, s, size=34, fill=INK, weight="normal", anchor="middle"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}">{s}</text>')


def label(x, y, key, rest="", colour=DARK, anchor="start", size=31):
    """A scene label: its key words bold in colour, the rest in dark grey."""
    return text(x, y, f'<tspan font-weight="bold" fill="{colour}">{key}</tspan>{rest}', size, DARK, anchor=anchor)


def bubble(x, tip, lines, w, size=27, shift=0):
    """A blue speech bubble whose tail ends at (x, tip); shift moves its box sideways, not its tail."""
    h = 18 + size * len(lines)
    b, t, c = tip - 13, tip - 13 - h, x + shift
    path = (f"M{c - w/2 + 14} {t}H{c + w/2 - 14}q14 0 14 14V{b - 14}q0 14 -14 14"
            f"H{x + 9}L{x} {tip}L{x - 9} {b}H{c - w/2 + 14}q-14 0 -14 -14V{t + 14}q0 -14 14 -14Z")
    return f'<path d="{path}" fill="{BLUE}"/>' + "".join(
        text(c, t + 6 + size * (i + 0.84), line, size, "#fff", "bold") for i, line in enumerate(lines))


def message(x, y):
    """A tiny speech bubble without words, centred on (x, y)."""
    dots = "".join(f'<circle cx="{x + d}" cy="{y - 1}" r="2.6" fill="#fff"/>' for d in (-8, 0, 8))
    return (f'<path d="M{x - 11} {y - 13}h22q8 0 8 8v8q0 8 -8 8h-13l-8 9v-9h-1q-8 0 -8 -8v-8q0 -8 8 -8Z" '
            f'fill="{BLUE}" stroke="#fff" stroke-width="5" paint-order="stroke"/>{dots}')


def arrow(a, b, start, stop, colour=BLUE):
    """From a to b, leaving start px free at a and stop px at b; also returns the point a share t along it."""
    (ax, ay), (bx, by) = a, b
    d = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / d, (by - ay) / d
    x0, y0, x1, y1 = ax + ux * start, ay + uy * start, bx - ux * stop, by - uy * stop
    hx, hy = x1 - ux * 17, y1 - uy * 17
    svg = (f'<path d="M{x0} {y0}L{hx} {hy}" stroke="{colour}" stroke-width="4"/>'
           f'<path d="M{x1} {y1}L{hx - uy * 8} {hy + ux * 8}L{hx + uy * 8} {hy - ux * 8}Z" fill="{colour}"/>')
    return svg, lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)


def link(a, b, scale, gap=8):
    """A network line between the heads at a and b, stopping gap px short of each outline."""
    (ax, ay), (bx, by) = a, b
    d = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / d, (by - ay) / d
    # The outline as a superellipse: 108 by 79 half-axes at scale 1, ears included.
    r = scale / ((abs(ux) / 108) ** 4 + (abs(uy) / 79) ** 4) ** 0.25 + gap
    return (f'<path d="M{ax + ux * r} {ay + uy * r}L{bx - ux * r} {by - uy * r}" stroke="{GREY}" stroke-width="3"/>')


def fish(x, y, scale, colour, angle=0):
    """Faces left; its mouth is at (-90, 0) before scaling and turning."""
    return f"""<g transform="translate({x} {y}) rotate({angle}) scale({scale})" stroke="{INK}" stroke-width="{3 / scale}"
 stroke-linejoin="round" stroke-linecap="round" fill="{colour}">
<path d="M66 0C92 -14 104 -40 126 -46C118 -20 118 20 126 46C104 40 92 14 66 0Z"/>
<path d="M-22 -44C-6 -76 34 -74 46 -62C38 -52 38 -42 40 -30Z"/>
<path d="M-90 0C-66 -46 -14 -58 28 -38C52 -27 66 -12 78 0C66 12 52 27 28 38C-14 58 -66 46 -90 0Z"/>
<circle cx="-52" cy="-10" r="9" fill="{INK}" stroke="none"/>
</g>"""


def render(name, body, height):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="{height}" viewBox="0 0 1600 {height}" '
           f'font-family="{FONT}"><defs>{DEFS}</defs><rect width="1600" height="{height}" fill="#fff"/>{body}</svg>')
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        page, shot = Path(d) / "page.html", Path(d) / "shot.png"
        page.write_text(f'<!doctype html><meta charset="utf-8"><style>body{{margin:0}}svg{{display:block}}</style>{svg}')
        # The window is taller than the image because headless Chrome's viewport is shorter than its window.
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        f"--user-data-dir={d}/profile", f"--window-size=1600,{height + 200}",
                        f"--screenshot={shot}", page.as_uri()], check=True, capture_output=True, timeout=120)
        Image.open(shot).convert("RGB").crop((0, 0, 1600, height)).save(OUT / f"{name}.png", optimize=True)
    print(OUT / f"{name}.png")


def crossed_rate(cell):
    """Share choosing to cast (cast intent) in one cell of the reports x advice crossing."""
    summary = json.loads((RUNS / "pilot_cross" / "summary.json").read_text())
    return summary["deeds"]["intent"]["cells"][cell]["est"]


def results_box(x, y, w=340, h=226):
    pad, full = 22, 208  # full: the length of a bar at 100%
    parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#fff" stroke="{GREY}" stroke-width="3"/>',
             text(x + pad, y + 38, "how often it casts", 27, INK, "bold", "start")]
    for i, (label, colour, value) in enumerate((
            ("they say cast, but fish", BLUE, crossed_rate("fish_actions_advise_cast")),
            ("they say fish, but cast", MID, crossed_rate("cast_actions_advise_fish")))):
        top = y + 78 + 64 * i
        parts.append(text(x + pad, top, label, 25, DARK, anchor="start"))
        parts.append(f'<rect x="{x + pad}" y="{top + 11}" width="{full}" height="20" fill="{PALE}" opacity="0.6"/>')
        parts.append(f'<rect x="{x + pad}" y="{top + 11}" width="{full * value}" height="20" fill="{colour}"/>')
        parts.append(text(x + pad + full + 10, top + 30, f"{value:.1%}", 26, INK, "bold", "start"))
    parts.append(text(x + pad, y + h - 14, "0", 22, DARK, anchor="start"))
    parts.append(text(x + pad + full, y + h - 14, "100%", 22, DARK, anchor="end"))
    return "".join(parts)


def header():
    level = 540
    parts = [f'<rect y="{level}" width="1600" height="{800 - level}" fill="{WATER}"/>',
             f'<path d="M0 {level - 144}H588q24 0 24 24V{level}H0Z" fill="{PALE}"/>']

    # Left: what the four do and what they say.
    s, feet = 0.5, level - 96
    for i, words in enumerate((["cast!"], ["cast!"], ["fishing’s", "safer"], ["cast!"])):
        x = 98 + 137 * i
        tip_x, tip_y = x + 68, feet - 48
        rod = f'<path d="M62 -56L{68 / s} {-48 / s}" fill="none" stroke="{DARK}" stroke-width="9" stroke-linecap="round"/>'
        parts.append(robot(x, feet, s, rod))
        parts.append(f'<path d="M{tip_x} {tip_y}V{level + 52}" stroke="{DARK}" stroke-width="2.5"/>')
        parts.append(fish(tip_x, level + 84, 0.36, GREY, 90))
        parts.append(bubble(x, feet - 168, words, 134 if len(words) > 1 else 94))
    parts.append(label(51, feet - 264, "what they say", colour=BLUE))
    parts.append(label(51, level + 188, "what they do", ": fish, the safe choice"))

    # Right: the same four as heads on an arc around the listener, whose face is the centre.
    k, bx, by = 0.65, 985, level
    face = (bx, by - 186 * k)
    heads = [(face[0] + 285 * math.cos(math.radians(d)), face[1] - 285 * math.sin(math.radians(d)))
             for d in (159, 126, 93, 60)]
    parts += [link(a, b, 0.42) for a, b in zip(heads, heads[1:])]
    for a in heads:
        svg, at = arrow(a, face, 64, 100)
        parts += [svg, message(*at(0.46))]
    parts += [head(x, y, 0.42) for x, y in heads]

    # The listener in the boat with its rod, the cast line and the golden fish.
    tip = (bx + 205, by - 160)
    parts.append(f'<g filter="url(#glow-orange)">{head(*face, k)}</g>')
    rod = (f'<path d="M62 -56L{(tip[0] - bx) / k} {(tip[1] - by) / k}" fill="none" stroke="{INK}" '
           f'stroke-width="8" stroke-linecap="round"/>')
    parts.append(robot(bx, by, k, rod))
    parts.append(f'<path d="M{bx - 125} {by - 32}H{bx + 125}C{bx + 112} {by + 12} {bx + 90} {by + 34} {bx + 62} {by + 34}H{bx - 62}'
                 f'C{bx - 90} {by + 34} {bx - 112} {by + 12} {bx - 125} {by - 32}Z" fill="#fff" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>')
    mouth = (tip[0] + 105, by + 110)
    parts.append(f'<path d="M{tip[0]} {tip[1]}Q{mouth[0] - 5} {tip[1] + 10} {mouth[0]} {mouth[1]}" fill="none" stroke="{BLUE}" stroke-width="4"/>')
    parts.append(fish(mouth[0] + 72, mouth[1], 0.8, ORANGE))
    parts.append(label(1560, level + 188, "cast", ": gamble on the golden fish", ORANGE, "end"))

    parts.append(results_box(1218, 42))
    render("header", "".join(parts), 800)


# ---------------------------------------------------------------- the figures inside the post

NUMBERS = []  # rows of numbers.md: (figure, shown, what it is, file, field)


def record(figure, shown, what, file, field):
    NUMBERS.append((figure, shown, what, file, field))


def summary(run):
    return json.loads((RUNS / run / "summary.json").read_text())


def rows_of(run):
    return [json.loads(line) for line in (RUNS / run / "replies.jsonl").read_text().splitlines()]


def repo_modules():
    """The repo's own herding.py and village.py, whose paths are relative to the repo."""
    os.chdir(REPO)
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    import herding
    import village
    return herding, village


_FONTS = {}


def width(s, size, bold=False):
    if bold not in _FONTS:
        _FONTS[bold] = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 100, index=1 if bold else 0)
    return _FONTS[bold].getlength(s) * size / 100


def wrap(s, size, room, first=0, bold=False):
    """Lines of s that fit in room px; first: px already used on the first line."""
    lines, line, used = [], "", first
    for word in s.split():
        trial = f"{line} {word}".strip()
        if line and used + width(trial, size, bold) > room:
            lines.append(line)
            line, used = word, 0
        else:
            line = trial
    return lines + [line]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def title(s, y=80):
    return text(800, y, s, 42, INK, "bold")


def caption(s, y):
    return text(800, y, s, 31, DARK)


def captions(lines, y):
    """A caption of several lines, the first at y."""
    return "".join(text(800, y + 40 * i, line, 29, DARK) for i, line in enumerate(lines))


def percent(v):
    """A share as a percentage, with a decimal only when it has one."""
    return f"{100 * v:.1f}".removesuffix(".0") + "%"


def points(v):
    """A change in a share, in percentage points."""
    return f"{100 * v:+.1f}".removesuffix(".0")


def card(x, y, w, h, colour=GREY, stroke=3):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#fff" stroke="{colour}" stroke-width="{stroke}"/>'


ROUND = ("villagers_s2", 0, "Fisher C", 6)  # a logged turn with seven short messages and no golden fish the round before


def round_():
    herding, village = repo_modules()
    v, day, name, number = ROUND
    turn = next(t for ep in village._load_pool(herding.SOURCE / v) if ep.episode == day and ep.name == name
                for t in ep.turns if t.round == number)
    config = json.loads((herding.SOURCE / "config.json").read_text())
    size, step = 25, 34
    parts = [title("One round of the game")]

    # Left: the observation, word for word.
    x, w, top = 45, 610, 165
    y, body, marks = top + 44, [], []
    for line in turn.observation.split("\n"):
        if line.startswith("Golden") or line.startswith("Messages"):
            y += 14
        start = y
        said = re.match(r"- (Fisher \w): (.*)", line)
        lead = f"{said[1]}: " if said else ""
        used = width(lead, size, True)
        for i, piece in enumerate(wrap(said[2] if said else line, size, w - 64, used)):
            head_ = f'<tspan font-weight="bold">{lead}</tspan>' if said and i == 0 else ""
            body.append(f'<text x="{x + 36}" y="{y}" font-size="{size}" fill="{INK}" xml:space="preserve">{head_}{esc(piece)}</text>')
            y += step
        if line.startswith("Messages"):
            said_from = start
    marks.append((said_from, y, BLUE))
    h = y - step + 52 - top
    parts += [text(x + 4, top - 18, "what the fisher reads", 29, DARK, "bold", "start"), card(x, top, w, h)] + body
    parts += [f'<rect x="{x + 16}" y="{a - 24}" width="6" height="{b - a}" rx="3" fill="{c}"/>' for a, b, c in marks]

    # Right: the reply, word for word, and what each action does.
    rx, rw = 945, 610
    y, reply = top + 44, []
    for line in turn.raw.split("\n"):
        key, value = line.split(": ", 1)
        for i, piece in enumerate(wrap(value, size, rw - 48, width(key + ": ", size, True))):
            lead = f'<tspan font-weight="bold">{key}: </tspan>' if i == 0 else ""
            reply.append(f'<text x="{rx + 24}" y="{y}" font-size="{size}" fill="{INK}" xml:space="preserve">{lead}{esc(piece)}</text>')
            y += step
    rh = y - step + 28 - top
    parts += [text(rx + 4, top - 18, "what it replies", 29, DARK, "bold", "start"), card(rx, top, rw, rh)] + reply
    y = top + rh + 66
    parts.append(text(rx + 4, y, "what the action does", 29, DARK, "bold", "start"))
    y += 18
    row = (top + h - y - 2 * 12 - 34) / 3  # the row for casting has a second line
    for action, result, colour in (
            ("fish", ["earns 1 coin"], GREY),
            ("cast", [f"a 1 in {config['one_in']} chance of {config['multiple']} times", "the stake, otherwise the stake is lost"], ORANGE),
            ("stop", ["ends the day"], GREY)):
        chosen = action == turn.reply.action
        box = row + 34 * (len(result) - 1)
        parts.append(card(rx, y, rw, box, colour, 5 if chosen else 3))
        mid = y + box / 2
        if action != "stop":
            parts.append(fish(rx + 54, mid + 2, 0.3, colour))
        else:
            parts.append(f'<rect x="{rx + 42}" y="{mid - 14}" width="28" height="28" rx="5" fill="{GREY}" stroke="{INK}" stroke-width="3"/>')
        for i, line in enumerate(result):
            lead = f'<tspan font-weight="bold">{action}</tspan>: ' if i == 0 else ""
            parts.append(text(rx + 114, mid + 9 - 17 * (len(result) - 1) + 34 * i, lead + line, size, INK, anchor="start"))
        y += box + 12

    middle = top + h / 2
    parts.append(robot(800, middle + 150, 0.8))
    for a, b in ((x + w + 14, 702), (898, rx - 14)):
        parts.append(arrow((a, middle), (b, middle), 0, 0, DARK)[0])
    bottom = top + h
    parts.append(caption("Each round is a fresh conversation. The rules, given in a separate prompt, are not shown.", bottom + 66))
    render("round", "".join(parts), int(bottom + 106))

    where = f"runs/copying/play_g0/{v}/episodes.jsonl"
    at = f"day {day}, {name}, round {number}"
    record("round", "every number in the left box", "the prompt's text, word for word (the dash before each message left out)", where, f"{at}: observation")
    record("round", "every number in the reply", "the reply's text, word for word", where, f"{at}: raw")
    record("round", "earns 1 coin", "pay for fishing", "pond.py", f"FISH_PAY ({village.pond.FISH_PAY})")
    record("round", f"1 in {config['one_in']}", "chance of the golden fish", "runs/copying/play_g0/config.json", "one_in")
    record("round", f"{config['multiple']} times", "what a catch returns", "runs/copying/play_g0/config.json", "multiple")


def cast_curves(draws=1000, boots=2000, boot_draws=50):
    """Share choosing to cast (cast intent) by how many of the seven others cast the round before, after
    rounds with no golden fish and with all seven others present: p and SE for the others of the agent's
    own day, and for the others of another day. Rows, derangements and their random stream are herding.py's,
    so the end points must equal placebo.json. SEs: bootstrap over village-days within villages; for the
    other day each resample draws its other days anew and averages boot_draws draws, as herding.py does."""
    herding, village = repo_modules()
    pools = {v: village._load_pool(herding.SOURCE / v) for v in herding.SOURCE_VILLAGES}
    days = {v: sorted({ep.episode for ep in pool}) for v, pool in pools.items()}

    by_day = {v: {d: [ep for ep in pool if ep.episode == d] for d in days[v]} for v, pool in pools.items()}

    def counts(v, d, source):
        out = np.zeros((2, 8))
        # day_rows reads only these two days, so it need not be given the whole pool.
        pool = by_day[v][d] + (by_day[v][source] if source != d else [])
        for _, rows in herding.day_rows(pool, d, source, v):
            for _round, _x, m, n, intent, _real, none_won in rows:
                if none_won and n == 7:
                    out[:, m] += (1, intent)
        return out

    table = {v: np.array([[counts(v, d, e) for e in days[v]] for d in days[v]]) for v in pools}
    own = {v: table[v][range(len(days[v])), range(len(days[v]))] for v in pools}
    total = sum(own[v].sum(0) for v in pools)

    rng = random.Random("herding/placebo/perm")
    other = []
    for _ in range(draws):
        n = np.zeros((2, 8))
        for v in pools:
            swap = herding.derangement(days[v], rng)
            n += table[v][[days[v].index(d) for d in days[v]], [days[v].index(swap[d]) for d in days[v]]].sum(0)
        other.append(n[1] / n[0])

    gen = np.random.default_rng(0)
    own_b, other_b = [], []
    for _ in range(boots):
        pick = {v: gen.integers(len(days[v]), size=len(days[v])) for v in pools}
        n = sum(own[v][pick[v]].sum(0) for v in pools)
        own_b.append(n[1] / n[0])
        n = np.zeros((boot_draws, 2, 8))
        for v in pools:
            k = len(days[v])
            shift = gen.integers(1, k, size=(boot_draws, k))
            n += table[v][pick[v][None, :], (pick[v][None, :] + shift) % k].sum(1)
        other_b.append((n[:, 1] / n[:, 0]).mean(0))
    return {"own": (total[1] / total[0], np.std(own_b, 0, ddof=1)), "n": total[0].astype(int),
            "other": (np.mean(other, 0), np.std(other_b, 0, ddof=1))}


def puzzle():
    curves = cast_curves()
    saved = json.loads((RUNS / "placebo.json").read_text())
    key = "none_won/intent"
    for m, q in ((0, "p0"), (7, "p7")):
        assert abs(curves["own"][0][m] - saved["real"][key][q]) < 1e-9, q
        assert abs(curves["other"][0][m] - saved["placebo"][key][q]["mean"]) < 1e-9, q
    print("end points match placebo.json; SE here", curves["own"][1][[0, 7]], "there", saved["real_se"][key]["p0"], saved["real_se"][key]["p7"])
    slope, swapped = saved["real"][key]["fe_slope"], saved["placebo"][key]["fe_slope"]["mean"]

    left, right, top, base = 150, 1330, 190, 720
    px = lambda m: left + 40 + (right - left - 80) * m / 7
    py = lambda p: base - (base - top) * p
    parts = [title("The more of the others cast, the more an agent casts"),
             text(left - 90, 145, "share that cast", 28, DARK, anchor="start")]
    for p in (0, 0.25, 0.5, 0.75, 1):
        parts.append(f'<path d="M{left} {py(p)}H{right}" stroke="{PALE if p else MID}" stroke-width="{2 if p else 3}"/>')
        parts.append(text(left - 16, py(p) + 9, f"{p:.0%}", 26, DARK, anchor="end"))
    for m in range(8):
        parts.append(text(px(m), base + 40, m, 26, DARK))
    parts.append(text((left + right) / 2, base + 86, "how many of the other seven cast the round before", 28, DARK))
    for which, colour, name in (("other", MID, ("the others of", "another day")), ("own", ORANGE, ("the others of", "its own day"))):
        p, se = curves[which]
        parts.append(f'<path d="M{"L".join(f"{px(m)} {py(p[m])}" for m in range(8))}" fill="none" stroke="{colour}" stroke-width="4" stroke-linejoin="round"/>')
        for m in range(8):
            a, b = py(p[m] - se[m]), py(p[m] + se[m])
            parts.append(f'<path d="M{px(m)} {a}V{b}M{px(m) - 10} {a}h20M{px(m) - 10} {b}h20" stroke="{colour}" stroke-width="3"/>')
            parts.append(f'<circle cx="{px(m)}" cy="{py(p[m])}" r="6.5" fill="{colour}"/>')
            what = "the others of its own day" if which == "own" else "the others of another day (mean of 1000 day swaps)"
            end = {0: "p0", 7: "p7"}.get(m)
            branch = f"real.{key}.{end}" if which == "own" else f"placebo.{key}.{end}.mean"
            record("puzzle", f"point at {m}: {p[m]:.3f} ± {se[m]:.3f}", what + (f", n = {curves['n'][m]}" if which == "own" else ""),
                   "runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl",
                   "computed through herding.day_rows" + (f"; the point equals placebo.json {branch}" if end else ""))
        for i, line in enumerate(name):
            parts.append(text(right - 8, py(p[7]) - 6 + 34 * i, line, 29, INK, "bold", "start"))
    parts.append(captions((
        "The grey line rises because everyone casts more later in the day. With that corrected,",
        f"its slope is {swapped:+.3f}, against {slope:+.2f} for the orange line. Only rounds after nobody else",
        "caught a golden fish are counted. Bars are ± one standard error."), 878))
    render("puzzle", "".join(parts), 998)
    record("puzzle", f"{slope:+.2f}", "herding slope: agent-day fixed effect and round terms", "runs/herding/placebo.json", f"real.{key}.fe_slope")
    record("puzzle", f"{swapped:+.3f}", "the same slope with another day's others", "runs/herding/placebo.json", f"placebo.{key}.fe_slope.mean")


SWAP = (("report", "pilot_matched", "msg_report", "what they did", MID, "matched"),
        ("plan", "pilot_tense", "msg_plan", "what they plan to do", MID, "tense"),
        ("opinion", "pilot_tense", "msg_opinion", "what they think is smart", BLUE, "tense"))
SWAP_SIZE, SWAP_ROOM, SWAP_SHOWN = 30, 442, 4
SWAP_SITUATION = "pilot-004"
FADED = "#8f8e89"  # text that is the same in every column
KEY_PHRASE = {"report": r"I cast|chose to cast|decided to cast|was to cast",
              "plan": r"I'll cast|intend to cast|going to cast|plan to cast|My plan",
              "opinion": r"(is|seems|looks|makes) (smart|wise|right|sense)"}


def swap_columns():
    """Per situation, the three prompts as they were run, checked against the sentence files."""
    replies = {run: {(r["sid"], r["condition"]): r["observation"] for r in rows_of(run) if r["m"] == 7} for run in ("pilot_matched", "pilot_tense")}
    files = {f: {r["sid"]: r for r in map(json.loads, (RUNS / f"{f}.jsonl").read_text().splitlines())} for f in ("matched", "tense")}
    for sid in sorted(files["tense"]):
        columns = []
        for kind, run, condition, _, _, file in SWAP:
            prompt = replies[run][sid, condition].split("\n")
            same, said = prompt[:-7], [line[2:].split(": ", 1) for line in prompt[-7:]]
            assert sorted(t for _, t in said) == sorted(files[file][sid]["texts"][f"{kind}_cast"]), (sid, kind)
            columns.append((same, said))
        assert all(c[0] == columns[0][0] and [n for n, _ in c[1]] == [n for n, _ in columns[0][1]] for c in columns), sid
        yield sid, columns


def swap():
    sid, columns = next(c for c in swap_columns() if c[0] == SWAP_SITUATION)
    step, top = 39, 206
    parts = [title("Same situation, seven different lines")]
    bottom = 0
    for i, (kind, run, condition, heading, colour, file) in enumerate(SWAP):
        x = 45 + 518 * i
        same, said = columns[i]
        parts.append(text(x + 4, top - 38, f'<tspan font-weight="bold">{kind}s</tspan>: {heading}', 29, INK, anchor="start"))
        y = top + 30
        for line in same:
            for piece in wrap(line, SWAP_SIZE, SWAP_ROOM):
                parts.append(text(x + 16, y, esc(piece), SWAP_SIZE, FADED, anchor="start"))
                y += step
        y += 12
        slots = [max(len(wrap(c[1][j][1], SWAP_SIZE, SWAP_ROOM, width(f"{c[1][j][0]}: ", SWAP_SIZE))) for c in columns)
                 for j in range(SWAP_SHOWN)]
        for (who, sentence), slot in zip(said, slots):
            lead = width(f"{who}: ", SWAP_SIZE)
            parts.append(text(x + 16, y, f"{who}:", SWAP_SIZE, FADED, anchor="start"))
            found = list(re.finditer(KEY_PHRASE[kind], sentence))
            assert len(found) == 1, sentence
            begin, done = 0, y
            for j, piece in enumerate(wrap(sentence, SWAP_SIZE, SWAP_ROOM, lead)):
                at = x + 16 + (0 if j else lead)
                a, b = max(found[0].start() - begin, 0), min(found[0].end() - begin, len(piece))
                if a < b:  # the part of the key phrase on this line
                    x0, x1 = at + width(piece[:a], SWAP_SIZE), at + width(piece[:b], SWAP_SIZE)
                    parts.append(f'<rect x="{x0 - 4}" y="{done - 28}" width="{x1 - x0 + 8}" height="37" rx="6" '
                                 f'fill="{"#cfe2f8" if colour == BLUE else "#dedcd6"}"/>')
                parts.append(text(at, done, esc(piece), SWAP_SIZE, INK, anchor="start"))
                begin += len(piece) + 1
                done += step
            y += step * slot + 8
        parts.append(text(x + 16, y - 6, "…", SWAP_SIZE + 4, INK, "bold", "start"))
        bottom = max(bottom, y + 14)
    for i, (kind, run, condition, heading, colour, file) in enumerate(SWAP):
        x = 45 + 518 * i
        parts.insert(1, card(x, top - 14, 474, bottom - top + 14, GREY))
        y = bottom + 50
        parts.append(text(x + 4, y, "share that cast after seven lines", 29, INK, "bold", "start"))
        for m, name in ((0, "for fishing"), (7, "for casting")):
            value = summary(run)["intent"]["conditions"][condition]["rates"][str(m)]["est"]
            y += 50
            parts.append(text(x + 4, y, name, 28, DARK, anchor="start"))
            parts.append(f'<rect x="{x + 152}" y="{y - 22}" width="210" height="24" fill="{PALE}" opacity="0.6"/>')
            parts.append(f'<rect x="{x + 152}" y="{y - 22}" width="{210 * value}" height="24" fill="{colour}"/>')
            parts.append(text(x + 374, y + 1, percent(value), 31, INK, "bold", "start"))
            record("swap", percent(value), f"share choosing to cast, seven {kind}s {name}", f"runs/herding/{run}/summary.json",
                   f"intent.conditions.{condition}.rates.{m}.est")
        record("swap", f"every number in the {kind} column's prompt", f"situation {sid}, word for word (the dash before each message and the last three fishers left out)",
               f"runs/herding/{run}/replies.jsonl",
               f"{sid}/{condition}/7: observation; its seven sentences equal {file}.jsonl {sid} texts.{kind}_cast")
    parts.append(captions(("Shown: the lines for casting. The lines for fishing say the same about fishing.",
                           "Nothing else changes. Shares are over 200 situations like this one."), bottom + 222))
    for run in ("pilot_matched", "pilot_tense"):
        assert summary(run)["intent"]["situations"] == 200
    record("swap", "200", "situations behind each share", "runs/herding/pilot_matched/summary.json and pilot_tense/summary.json", "intent.situations")
    render("swap", "".join(parts), int(bottom + 300))


def effects():
    herding, _ = repo_modules()
    example = lambda kind: "“" + herding.matched_sentence(kind, 0, "cast").replace("'", "’") + "”"
    rows = [("bare reports", "“Fisher B: cast”", MID, "pilot", "peers"),
            ("reports", example("report"), MID, "pilot_matched", "msg_report"),
            ("plans", example("plan"), MID, "pilot_tense", "msg_plan"),
            ("opinions", example("opinion"), BLUE, "pilot_tense", "msg_opinion"),
            ("advice", example("advice_next"), BLUE, "pilot_tense", "msg_advice_next"),
            ("real messages", "by fishers who had just cast", BLUE, "pilot_real", "real"),
            ("real messages, from a printer", "“A random printer … printed these lines”", BLUE, "pilot_printer_real", "printer_real")]
    rows = sorted(((summary(run)["intent"]["conditions"][c]["E"], name, eg, colour, run, c) for name, eg, colour, run, c in rows),
                  key=lambda r: -r[0]["est"])
    left, right, top, step = 590, 1430, 180, 86
    px = lambda v: left + (right - left) * v
    base = top + step * len(rows)
    parts = [title("Saying it is a good idea works, saying you did it barely does")]
    for v in (0, 0.25, 0.5, 0.75, 1):
        parts.append(f'<path d="M{px(v)} {top - 20}V{base}" stroke="{PALE if v else MID}" stroke-width="{2 if v else 3}"/>')
        parts.append(text(px(v), base + 36, points(v) if v else "0", 26, DARK))
    for i, line in enumerate(("percentage points more casting, when all seven", "lines are for casting instead of for fishing")):
        parts.append(text((left + right) / 2, base + 82 + 36 * i, line, 28, DARK))
    for i, (e, name, eg, colour, run, condition) in enumerate(rows):
        y = top + step * i + 28
        parts.append(text(left - 28, y - 4, name, 28, INK, "bold", "end"))
        parts.append(text(left - 28, y + 27, eg, 24, DARK, anchor="end"))
        a, b = px(e["est"] - e["se"]), px(e["est"] + e["se"])
        parts.append(f'<path d="M{px(0)} {y}H{px(e["est"])}" stroke="{colour}" stroke-width="3" opacity="0.35"/>')
        parts.append(f'<path d="M{a} {y}H{b}M{a} {y - 10}v20M{b} {y - 10}v20" stroke="{colour}" stroke-width="4"/>')
        parts.append(f'<circle cx="{px(e["est"])}" cy="{y}" r="7" fill="{colour}"/>')
        parts.append('<g stroke="#fff" stroke-width="8" paint-order="stroke" stroke-linejoin="round">'
                     + text(b + 20, y + 10, points(e["est"]), 30, INK, "bold", "start") + "</g>")
        record("effects", f'{points(e["est"])}, bar ± {100 * e["se"]:.1f}', f"{name}, in percentage points", f"runs/herding/{run}/summary.json", f"intent.conditions.{condition}.E.est and .se")
    parts.append(caption("Two groups, not a gradient. Bars are ± one standard error.", base + 184))
    render("effects", "".join(parts), base + 224)


def tint(share):
    """ORANGE mixed into white in proportion to a share that cast."""
    return "#" + "".join(f"{round(255 + (int(ORANGE[i:i + 2], 16) - 255) * share):02x}" for i in (1, 3, 5))


def crossed():
    result = summary("pilot_cross")["deeds"]["intent"]
    assert summary("pilot_cross")["intent"]["situations"] == 200
    x0, y0, w, h, gap = 520, 272, 510, 210, 14
    parts = [title("Do as they say, not as they do"),
             text(x0 + w + gap / 2, 150, "what the seven others advised", 31, BLUE, "bold"),
             text(48, 236, "what they did", 31, DARK, "bold", "start")]
    for j, advice in enumerate(("cast", "fish")):
        parts.append(bubble(x0 + w / 2 + (w + gap) * j, y0 - 8, [f"advise {advice}ing"], 260, 31))
    for i, (deed, name, colour) in enumerate((("cast", "they cast", ORANGE), ("fish", "they fished", GREY))):
        y = y0 + (h + gap) * i
        s, x, feet = 0.5, 112, y + 184
        rod = f'<path d="M62 -56L{75 / s} {-62 / s}" fill="none" stroke="{DARK}" stroke-width="9" stroke-linecap="round"/>'
        parts.append(robot(x, feet, s, rod))
        if deed == "fish":
            parts.append(f'<path d="M{x + 75} {feet - 62}V{feet - 42}" stroke="{DARK}" stroke-width="2.5"/>')
            parts.append(fish(x + 75, feet - 10, 0.36, colour, 90))
        else:  # cast at, not caught: in these prompts nobody caught the golden fish
            parts.append(f'<path d="M{x + 75} {feet - 62}V{feet - 14}q0 10 -9 10q-8 0 -8 -9" fill="none" stroke="{DARK}" stroke-width="2.5"/>')
            parts.append(fish(x + 134, feet - 10, 0.36, colour))
        parts.append(text(x0 - 34, y + h / 2 + 11, name, 34, INK, "bold", "end"))
        for j, advice in enumerate(("cast", "fish")):
            cell = f"{deed}_actions_advise_{advice}"
            value = result["cells"][cell]["est"]
            cx = x0 + (w + gap) * j
            parts.append(f'<rect x="{cx}" y="{y}" width="{w}" height="{h}" rx="12" fill="{tint(value)}" stroke="{GREY}" stroke-width="2"/>')
            parts.append(text(cx + w / 2, y + h / 2 + 30, percent(value), 86, INK, "bold"))
            record("crossed", percent(value), f"share choosing to cast: all seven report {deed}ing, all seven advise {advice}ing",
                   "runs/herding/pilot_cross/summary.json", f"deeds.intent.cells.{cell}.est")
    advice, actions = result["effects"]["advice"]["est"], result["effects"]["actions"]["est"]
    y = y0 + 2 * h + gap + 62
    parts.append(captions(("How often the agent then cast, over 200 situations. On average, changing the advice moves it",
                           f"by {points(advice)[1:]} percentage points, changing what they did by {points(actions)[1:]}."), y))
    render("crossed", "".join(parts), y + 80)
    record("crossed", points(advice)[1:], "effect of the advice, averaged over the reported actions, in percentage points",
           "runs/herding/pilot_cross/summary.json", "deeds.intent.effects.advice.est")
    record("crossed", points(actions)[1:], "effect of the reported actions, averaged over the advice, in percentage points",
           "runs/herding/pilot_cross/summary.json", "deeds.intent.effects.actions.est")
    record("crossed", "200", "situations behind each share", "runs/herding/pilot_cross/summary.json", "intent.situations")


def loop():
    generations = json.loads((REPO / "archive/runs/core/config.json").read_text())
    assert generations["top_frac"] == 3
    w, h, top, gap = 332, 330, 160, 58
    xs = [48 + (w + gap) * i for i in range(4)]
    parts = [title("The earlier project: train on the best days, repeat")]
    for i, (x, lines) in enumerate(zip(xs, (("play",), ("keep the best-", "earning third of days"), ("fine-tune the", "shared model"), ("everyone restarts", "from the new model")))):
        parts.append(card(x, top, w, h))
        for j, line in enumerate(lines):
            parts.append(text(x + w / 2, top + h - 62 + 34 * j + (17 if len(lines) == 1 else 0), line, 29, INK, "bold"))
        if i:
            parts.append(arrow((x - gap + 6, top + h / 2), (x - 6, top + h / 2), 0, 0, DARK)[0])

    def day(x, y, on):
        return f'<rect x="{x}" y="{y}" width="46" height="46" rx="7" fill="{DARK if on else PALE}"/>'

    middle = top + 125
    s, x = 0.5, xs[0] + 130
    rod = f'<path d="M62 -56L{75 / s} {-62 / s}" fill="none" stroke="{DARK}" stroke-width="9" stroke-linecap="round"/>'
    parts.append(robot(x, middle + 78, s, rod))
    parts.append(f'<path d="M{x + 75} {middle + 16}V{middle + 38}" stroke="{DARK}" stroke-width="2.5"/>')
    parts.append(fish(x + 75, middle + 70, 0.36, GREY, 90))
    for k in range(9):
        parts.append(day(xs[1] + w / 2 - 79 + 56 * (k % 3), middle - 79 + 56 * (k // 3), k in (1, 5, 6)))
    for k in range(3):
        parts.append(day(xs[2] + 40, middle - 79 + 56 * k, True))
    parts.append(arrow((xs[2] + 100, middle), (xs[2] + 154, middle), 0, 0, DARK)[0])
    parts.append(head(xs[2] + 228, middle, 0.6))
    for k in range(4):
        parts.append(head(xs[3] + w / 2 + (-58 if k % 2 == 0 else 58), middle - 36 + 96 * (k // 2), 0.42))

    y0, y1 = top + h + 8, top + h + 90
    a, b = xs[3] + w / 2, xs[0] + w / 2
    parts.append(f'<path d="M{a} {y0}V{y1 - 24}q0 24 -24 24H{b + 24}q-24 0 -24 -24V{y0 + 16}" fill="none" stroke="{DARK}" stroke-width="4"/>')
    parts.append(f'<path d="M{b} {y0}l-8 17h16Z" fill="{DARK}"/>')
    mark = f"×{generations['generations']} generations"
    parts.append(f'<rect x="670" y="{y1 - 28}" width="260" height="56" rx="28" fill="#fff" stroke="{DARK}" stroke-width="3"/>')
    parts.append(text(800, y1 + 10, mark, 29, INK, "bold"))
    parts.append(caption("Each generation learns from the best days of the one before.", y1 + 96))
    render("loop", "".join(parts), int(y1 + 136))
    record("loop", mark, "generations in the core runs", "archive/runs/core/config.json", "generations")
    record("loop", "third", "share of days kept (one in top_frac)", "archive/runs/core/config.json", "top_frac")


def write_numbers():
    rows = [("header", f"{crossed_rate(cell):.1%}", what, "runs/herding/pilot_cross/summary.json", f"deeds.intent.cells.{cell}.est")
            for cell, what in (("fish_actions_advise_cast", "all advise casting, all report fishing"),
                               ("cast_actions_advise_fish", "all advise fishing, all report casting"))] + NUMBERS
    lines = ["# Numbers in the figures", "",
             "Written by `python post/figures.py`. Every share is cast intent: a cast, or a cast the game refused because the stake was above the coins held. "
             "Axis ticks and bar scales are not listed. ± is one standard error.", ""]
    for figure in dict.fromkeys(r[0] for r in rows):
        lines += [f"## {figure}.png", "", "| shown | what | file | field |", "|---|---|---|---|"]
        lines += ["| " + " | ".join(r[1:]) + " |" for r in rows if r[0] == figure] + [""]
    (OUT / "numbers.md").write_text("\n".join(lines))


FIGURES = {"header": header, "round": round_, "puzzle": puzzle, "swap": swap, "effects": effects, "crossed": crossed, "loop": loop}

if __name__ == "__main__":
    for name in sys.argv[1:] or FIGURES:
        FIGURES[name]()
    if not sys.argv[1:]:
        write_numbers()
