"""Draws every picture on the profile, once for night (dark) and once for dawn (light).

    GITHUB_TOKEN=... python3 art/build.py

Standard library only. The hero's ridge is the last year of contributions, so
.github/workflows/ridge.yml runs this daily. One rule holds everywhere: marigold
is the part that is working. With animation off, every picture rests complete.
"""
import json
import math
import os
import pathlib
import urllib.request

HERE = pathlib.Path(__file__).parent
USER = "CTAGRAM"
GLYPHS = json.loads((HERE / "glyphs.json").read_text())

MARIGOLD, SINDOOR, RANI, PEACOCK, NEEL = "#ffb000", "#ff5426", "#e0167a", "#14c2b3", "#5546ff"
CREW = [RANI, PEACOCK, NEEL, SINDOOR]
THEMES = {
    "dark": dict(ink="#f4f1fb", soft="#8f8bbd", face="#fbf7ee", paper="#171d42", ridge="#3d4180", far="#262b5c",
                 thread="#cfcaf0", threadop=.5, glow=.42, sky="#5546ff", skyop=.20),
    "light": dict(ink="#14123a", soft="#8a86ad", face="#2b1b4d", paper="#f3f0fa", ridge="#b9b1dd", far="#dcd6ef",
                  thread="#14123a", threadop=.42, glow=.0, sky="#ff9d6b", skyop=.34),
}
EASE = "cubic-bezier(.22,1,.36,1)"


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def svg(name, theme, w, h, title, css, body, defs=""):
    t = THEMES[theme]
    base = (".th{fill:none;stroke:%s;stroke-opacity:%s;stroke-width:1.6;stroke-linecap:round}"
            ".o{fill:%s;stroke:%s;stroke-width:3;stroke-linejoin:round;stroke-linecap:round}"
            ".i{fill:none;stroke:%s;stroke-width:3;stroke-linejoin:round;stroke-linecap:round}"
            ".q{fill:none;stroke:%s;stroke-width:3;stroke-linejoin:round;stroke-linecap:round}"
            ".m{fill:%s}.ms{fill:none;stroke:%s;stroke-width:4;stroke-linecap:round;stroke-linejoin:round}"
            % (t["thread"], t["threadop"], t["paper"], t["ink"], t["ink"], t["soft"], MARIGOLD, MARIGOLD))
    defs = (f'<linearGradient id="gr" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{t["ridge"]}"/>'
            f'<stop offset="1" stop-color="{t["ridge"]}" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="gf" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{t["far"]}"/>'
            f'<stop offset="1" stop-color="{t["far"]}" stop-opacity="0"/></linearGradient>'
            f'<radialGradient id="gl"><stop stop-color="{MARIGOLD}" stop-opacity="{max(t["glow"], .3)}"/>'
            f'<stop offset=".45" stop-color="{MARIGOLD}" stop-opacity="{max(t["glow"], .3) * .3:.2f}"/>'
            f'<stop offset="1" stop-color="{MARIGOLD}" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="gm"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".12" stop-color="#fff"/>'
            '<stop offset=".88" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="ed" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="url(#gm)"/></mask>' + defs)
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">'
           f"<title>{title}</title><defs>{defs}</defs><style>{base}{css}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
           f"{body}</svg>\n")
    (HERE / f"{name}-{theme}.svg").write_text(out)


def worker(x, y, colour, t, arm=True, s=1.0, extra=""):
    """A paper worker. Feet at x,y; the raised hand is at (+9,-33) * s."""
    hand = f'<path d="M3-16L9-33" stroke="{colour}" stroke-width="3.4" stroke-linecap="round"/>' if arm else ""
    return (f'<g transform="translate({n(x)} {n(y)}) scale({s})">{hand}'
            f'<path d="M-8.500 0C-8-11-5-20 0-20S8-11 8.500 0Z" fill="{colour}"/>'
            f'<path d="M-6-21C-6-29-2-33 1-34C4-31 6-27 6-21Z" fill="{colour}"/>'
            f'<circle cy="-22.500" r="3.600" cx=".8" fill="{THEMES[t]["face"]}"/>{extra}</g>')


def ground(pts, h, fill="gr"):
    d = "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts)
    return f'<path d="{d}L{n(pts[-1][0])} {h}L{n(pts[0][0])} {h}Z" fill="url(#{fill})" mask="url(#ed)"/>'


def on(pts, x):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


# ── hero ──────────────────────────────────────────────────────────────────────

def weeks():
    q = '{user(login:"%s"){contributionsCollection{contributionCalendar{weeks{contributionDays{contributionCount}}}}}}' % USER
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q}).encode(),
                                 {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]


LANTERN = ('<path d="M-9-50C-9-60 9-60 9-50" fill="none" stroke="#c97a00" stroke-width="2.500"/>'
           '<path d="M-27-44C-53-32-53 32-27 44H27C53 32 53-32 27-44Z" fill="url(#lb)"/>'
           '<path d="M-41-27Q0-20 41-27M-46-9Q0-2 46-9M-46 9Q0 16 46 9M-41 27Q0 34 41 27" fill="none" '
           'stroke="#a85a00" stroke-opacity=".28" stroke-width="1.600"/>'
           '<rect x="-22" y="-50" width="44" height="7" rx="2" fill="#8a3f00"/>'
           '<rect x="-20" y="43" width="40" height="7" rx="2" fill="#8a3f00"/>')
LANTERN_DEFS = ('<radialGradient id="lb" cy=".55" r=".62"><stop stop-color="#ffe9b0"/><stop offset=".5" stop-color="#ffc53d"/>'
                '<stop offset="1" stop-color="#f59a00"/></radialGradient>')


def hero(theme, counts):
    t, w, h = THEMES[theme], 1200, 640
    top = math.sqrt(max(counts) or 1)
    v = [math.sqrt(c) / top for c in counts]
    v = [(v[max(i - 1, 0)] + 2 * a + v[min(i + 1, len(v) - 1)]) / 4 for i, a in enumerate(v)]
    pts = [(i * w / (len(v) - 1), 565 - 205 * a) for i, a in enumerate(v)]
    far = []
    for i in range(0, len(v), 4):
        near = [v[j] for j in range(max(i - 4, 0), min(i + 5, len(v)))]
        far.append((w - i * w / (len(v) - 1), 512 - 150 * sum(near) / len(near) - 12 * math.sin(i * 1.9)))
    far.reverse()

    lanterns = [(126 + 132 * i, 108 + 13 * math.sin(i * 2.1), c) for i, c in enumerate("RUDRAKSH")]
    lanterns += [(324 + 132 * i, 248 + 11 * math.sin(i * 2.4 + 1), c) for i, c in enumerate("BHARTI")]
    order = sorted(range(14), key=lambda i: lanterns[i][0])
    css = ("@keyframes up{from{transform:translate(var(--x),var(--y)) scale(.12)}}"
           "@keyframes un{from{stroke-dashoffset:1}}"
           "@keyframes sw{from{transform:rotate(-1.1deg)}to{transform:rotate(1.1deg)}}"
           "@keyframes fl{50%{opacity:.72}}"
           "@keyframes bob{50%{transform:translateY(-2.5px)}}"
           "@keyframes in{from{opacity:0}}"
           f".u{{animation:up 2s {EASE} backwards}}.un{{stroke-dasharray:1;stroke-linecap:butt;animation:un 2s {EASE} backwards}}"
           ".s{animation:sw 6s ease-in-out infinite alternate}.g{animation:fl 4s ease-in-out infinite}")
    threads, lamps, crew = "", "", ""
    for k, i in enumerate(order):
        lx, ly, c = lanterns[i]
        x = 78 + k * (w - 156) / 13
        y = on(pts, x) + 3
        hx, hy = x + 9, y - 33
        dx, dy = lx - hx, ly + 50 - hy
        delay = .1 + i * .08
        sway = f'animation-duration:{5.2 + (i * 37 % 23) / 10:.1f}s;animation-delay:-{i * 1.7 % 6:.1f}s'
        wrap = f'<g transform="translate({n(hx)} {n(hy)})"><g class="s" style="{sway}">'
        threads += (f'{wrap}<path class="th un" pathLength="1" style="animation-delay:{delay:.2f}s" '
                    f'd="M0 0Q{n(dx * .5 + 10 * math.sin(i))} {n(dy * .45)} {n(dx)} {n(dy)}"/></g></g>')
        glow = (f'<circle class="g" style="animation-delay:-{i * .9 % 4:.1f}s" r="104" fill="url(#gl)"/>' if t["glow"] else "")
        lamps += (f'{wrap}<g transform="translate({n(dx)} {n(dy - 50)})"><g class="u" style="--x:{n(-dx)}px;--y:{n(-dy + 50)}px;'
                  f'animation-delay:{delay:.2f}s">{glow}{LANTERN}<path d="{GLYPHS[c]}" fill="#2a1038"/></g></g></g></g>')
        crew += worker(x, y, CREW[k % 4], theme)

    # One more worker walks the whole year, week by week, carrying a light.
    dist = [0]
    for a, b in zip(pts, pts[1:]):
        dist.append(dist[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    frames = "".join(f"{d / dist[-1] * 100:.1f}%{{transform:translate({n(x)}px,{n(y + 3)}px)}}" for d, (x, y) in zip(dist, pts))
    css += (f"@keyframes wk{{{frames}}}@keyframes wf{{0%,100%{{opacity:0}}3%,97%{{opacity:1}}}}"
            ".wk{animation:wk 80s linear infinite,wf 80s linear infinite}.b{animation:bob .7s ease-in-out infinite}")
    start = pts[len(pts) // 2]
    light = f'<circle cx="16" cy="-14" r="30" fill="url(#gl)"/><path d="M5-15L16-20V-17" fill="none" stroke="{t["ink"]}" stroke-width="1.500"/><rect x="12" y="-17" width="8" height="10" rx="3" class="m"/>'
    walker = (f'<g class="wk" transform="translate({n(start[0])} {n(start[1] + 3)})"><g class="b">'
              f'{worker(0, 0, MARIGOLD if theme == "dark" else "#14123a", theme, arm=False, extra=light)}</g></g>')
    peak = max(pts, key=lambda p: -p[1])[0]
    defs = LANTERN_DEFS + (f'<radialGradient id="sk"><stop stop-color="{t["sky"]}" stop-opacity="{t["skyop"]}"/>'
                           f'<stop offset="1" stop-color="{t["sky"]}" stop-opacity="0"/></radialGradient>')
    body = (f'<ellipse cx="{n(peak)}" cy="470" rx="420" ry="165" fill="url(#sk)" mask="url(#ed)"/>'
            f'{ground(far, h, "gf")}{threads}{ground(pts, h)}{walker}{crew}{lamps}')
    svg("hero", theme, w, h, "Rudraksh Bharti, spelled in fourteen paper lanterns held up by fourteen tiny paper workers", css, body, defs)


# ── projects: 480 x 300 each, one small scene of what the thing does ──────────

def ledge(theme):
    pts = [(0, 262), (70, 246), (150, 252), (300, 244), (390, 254), (480, 240)]
    css = ("@keyframes l{0%,46%,100%{transform:translateY(0)}14%,30%{transform:translateY(-104px)}}"
           "@keyframes r{0%,50%,96%,100%{transform:translateY(0)}64%,80%{transform:translateY(-104px)}}"
           "@keyframes sun{0%,46%,100%{opacity:.12}14%,30%{opacity:1}}"
           "@keyframes vol{0%,50%,96%,100%{opacity:.12}64%,80%{opacity:1}}"
           ".l{animation:l 8s ease-in-out infinite}.r{animation:r 8s ease-in-out infinite}"
           ".sun{animation:sun 8s ease-in-out infinite}.vol{animation:vol 8s ease-in-out infinite}")
    rays = "".join(f"M{n(192 + 24 * math.cos(a))} {n(142 + 24 * math.sin(a))}L{n(192 + 33 * math.cos(a))} {n(142 + 33 * math.sin(a))}"
                   for a in (k * math.pi / 4 for k in range(8)))
    body = (f'{ground(pts, 300)}<rect class="o" x="96" y="44" width="288" height="204" rx="22"/>'
            '<path class="q" d="M120 92V196M360 92V196"/>'
            f'<circle class="q" cx="192" cy="142" r="14"/><path class="q" d="{rays}"/>'
            f'<g class="sun"><circle class="m" cx="192" cy="142" r="15.500"/><path class="ms" d="{rays}"/></g>'
            '<path class="q" d="M264 134H274L288 121V163L274 150H264Z"/><path class="q" d="M298 132Q306 142 298 152M308 123Q322 142 308 161"/>'
            '<path class="ms vol" d="M298 132Q306 142 298 152M308 123Q322 142 308 161"/>'
            '<g class="l"><circle cx="120" cy="196" r="34" fill="url(#gl)"/><circle class="m" cx="120" cy="196" r="10"/></g>'
            '<g class="r"><circle cx="360" cy="196" r="34" fill="url(#gl)"/><circle class="m" cx="360" cy="196" r="10"/></g>'
            f'{worker(60, 250, RANI, theme)}{worker(418, 251, PEACOCK, theme, arm=False)}')
    svg("ledge", theme, 480, 300, "A giant trackpad. A light slides up its left edge and the sun brightens; another slides up the right edge and the volume rises", css, body)


def dhwani(theme):
    pts = [(0, 236), (60, 226), (110, 230), (165, 206), (215, 214), (262, 188), (318, 204), (372, 192), (420, 196), (480, 184)]
    path = [(62 + k * 340 / 24, on(pts, 62 + k * 340 / 24)) for k in range(25)]
    frames = f"0%{{transform:translate({n(path[0][0])}px,{n(path[0][1])}px);opacity:0}}4%{{opacity:1}}"
    for k, (x, y) in enumerate(path):
        a, b = path[max(k - 1, 0)], path[min(k + 1, 24)]
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        frames += f"{8 + k * 70 / 24:.1f}%{{transform:translate({n(x)}px,{n(y)}px) rotate({n(ang)}deg)}}"
    x, y = path[-1]
    frames += f"94%{{transform:translate({n(x)}px,{n(y)}px);opacity:1}}100%{{transform:translate({n(x)}px,{n(y)}px);opacity:0}}"
    css = (f"@keyframes go{{{frames}}}@keyframes see{{50%{{opacity:.55}}}}"
           "@keyframes win{0%,76%{opacity:0}80%,96%{opacity:1}100%{opacity:0}}"
           "@keyframes roll{to{transform:rotate(360deg)}}"
           ".go{animation:go 11s linear infinite}.see{animation:see 1.6s ease-in-out infinite}.win{animation:win 11s linear infinite}"
           ".w{animation:roll 1.4s linear infinite}")
    plan = "M" + "L".join(f"{n(a)} {n(b - 9)}" for a, b in path)
    wheel = '<g transform="translate(%d -10)"><circle class="o" r="10"/><path class="i w" d="M-5 0H5"/></g>'
    rover = ('<g class="see"><path d="M26-31L122-62V6Z" fill="url(#cone)"/></g>'
             f'<path class="o" d="M-30-14V-28H18L28-20V-14Z"/><path class="i" d="M14-28V-38"/>'
             f'<rect class="m" x="8" y="-46" width="16" height="9" rx="3"/><path class="o" d="M-22-28V-35H-6V-28"/>{wheel % -18}{wheel % 17}')
    flag = lambda x, c, cls="": f'<path class="i" d="M{x} {n(on(pts, x))}V{n(on(pts, x) - 74)}"/><path {cls} d="M{x} {n(on(pts, x) - 74)}L{x + 32} {n(on(pts, x) - 63)}L{x} {n(on(pts, x) - 52)}Z" fill="{c}"/>'
    t = THEMES[theme]
    body = (f'{ground([(0, 210), (90, 176), (170, 196), (270, 150), (350, 178), (480, 140)], 300, "gf")}'
            f'<path class="q" stroke-dasharray="1 11" d="{plan}"/>{flag(34, t["soft"])}{flag(436, t["soft"])}'
            f'<g class="win">{flag(436, MARIGOLD)}<circle cx="450" cy="{n(on(pts, 436) - 62)}" r="42" fill="url(#gl)"/></g>'
            '<g transform="translate(240 52) rotate(-18)"><path class="q" d="M-13-9H13V9H-13ZM-17-8H-42V8H-17M17-8H42V8H17"/></g>'
            f'<path class="i" style="stroke:{SINDOOR}" d="M206 84L274 20"/>'
            f'{ground(pts, 300)}<g mask="url(#ed)"><g class="go" transform="translate({n(path[14][0])} {n(path[14][1])}) rotate(9)">{rover}</g></g>')
    defs = (f'<linearGradient id="cone"><stop stop-color="{MARIGOLD}" stop-opacity=".75"/><stop offset="1" stop-color="{MARIGOLD}" stop-opacity="0"/></linearGradient>')
    svg("dhwani", theme, 480, 300, "A small rover drives over rough ground from flag A to flag B, lighting its own way. The satellite above is crossed out", css, body, defs)


def flare(theme):
    pts = [(0, 256), (80, 244), (170, 250), (260, 242), (380, 248), (480, 236)]
    css = ("@keyframes fly{0%,12%{transform:translate(0,0) scale(1);opacity:0}16%,26%{transform:translate(0,0) scale(1);opacity:1}"
           "30%{transform:translate(0,-6px) scale(1.12)}42%{transform:translate(78px,-30px) scale(1.12)}"
           "54%{transform:translate(168px,-34px) scale(1.12)}64%,92%{transform:translate(232px,-24px) scale(1);opacity:1}100%{transform:translate(232px,-24px) scale(1);opacity:0}}"
           "@keyframes e1{0%,26%,50%,100%{opacity:0}34%,42%{opacity:1}}@keyframes e2{0%,38%,66%,100%{opacity:0}46%,56%{opacity:1}}"
           "@keyframes rp{0%,62%{transform:scale(.2);opacity:0}64%{opacity:.9}84%,100%{transform:scale(1);opacity:0}}"
           ".fly{animation:fly 6.500s ease-in-out infinite}.e1{animation:e1 6.500s infinite}.e2{animation:e2 6.500s infinite}"
           ".rp{animation:rp 6.500s ease-out infinite}.rq{animation-delay:.25s}")
    body = (f'{ground(pts, 300)}<rect class="o" x="72" y="112" width="82" height="136" rx="14"/><path class="q" d="M104 124H122"/>'
            '<path class="o" d="M246 92Q246 82 256 82H424Q434 82 434 92V214H246Z"/><path class="o" d="M222 214H458L446 230H234Z"/>'
            '<g transform="translate(345 152)"><circle class="ms rp" r="58" opacity="0"/><circle class="ms rp rq" r="58" opacity="0"/></g>'
            '<path class="ms e1" d="M154 130V230"/><path class="ms e2" d="M246 100V204"/>'
            '<g transform="translate(113 178)"><g class="fly" transform="translate(116 -44)"><circle r="46" fill="url(#gl)"/>'
            '<path class="m" d="M-17-22H7L17-12V22H-17Z"/><path d="M7-22V-12H17" fill="none" stroke="#a85a00" stroke-width="2"/>'
            '<path d="M-9 0H9M-9 9H4" stroke="#a85a00" stroke-width="2.500" stroke-linecap="round"/></g></g>'
            f'{worker(38, 251, NEEL if theme == "light" else PEACOCK, theme)}')
    svg("flare", theme, 480, 300, "A glowing file lifts off a phone, crosses the gap and lands on a laptop with a ripple", css, body)


def aiglass(theme):
    pts = [(0, 232), (84, 212), (180, 204), (290, 206), (396, 210), (480, 226)]
    bars = [18, 34, 52, 30, 44, 22]
    css = ("@keyframes look{0%,100%{transform:translate(-20px,4px)}30%,45%{transform:translate(12px,-2px)}70%,85%{transform:translate(2px,4px)}}"
           "@keyframes talk{0%,100%{transform:scaleY(.25)}50%{transform:scaleY(1)}}"
           "@keyframes led{50%{opacity:.35}}@keyframes str{0%,100%{transform:translateX(-20px)}30%,45%{transform:translateX(12px)}70%,85%{transform:translateX(2px)}}"
           ".look{animation:look 7s ease-in-out infinite}.str{animation:str 7s ease-in-out infinite}.led{animation:led 1.800s ease-in-out infinite}"
           ".tk{animation:talk 1.100s ease-in-out infinite}")
    lens = "M{0} 96H{1}Q{2} 96 {3} 112L{4} 178Q{5} 206 {6} 206H{7}Q{8} 206 {9} 178L{10} 112Q{11} 96 {0} 96Z"
    left = lens.format(82, 206, 222, 220, 210, 204, 178, 116, 88, 82, 70, 68)
    right = lens.format(274, 398, 412, 410, 398, 392, 364, 302, 276, 270, 260, 258)
    wave = "".join(f'<g transform="translate({300 + k * 14} 152)"><rect class="m tk" style="animation-delay:-{k * .37 % 1.1:.2f}s" x="-3.500" y="{-b / 2}" width="7" height="{b}" rx="3.500"/></g>'
                   for k, b in enumerate(bars))
    body = (f'{ground(pts, 300)}<path class="i" d="M68 108L34 122M412 108L446 122" stroke-width="8"/>'
            f'<path class="o" d="{left}" style="stroke-width:7"/><path class="o" d="{right}" style="stroke-width:7"/>'
            '<path class="i" d="M219 124Q240 108 261 124" style="stroke-width:7"/>'
            f'<g transform="translate(146 190)"><g class="str">{worker(0, 0, RANI, theme, s=1.5)}</g></g>'
            '<g transform="translate(148 158)"><g class="look"><circle r="54" fill="url(#gl)" opacity=".6"/>'
            '<path class="ms" d="M-34-22V-34H-22M22-34H34V-22M34 22V34H22M-22 34H-34V22"/></g></g>'
            f'{wave}<circle class="led" cx="84" cy="110" r="16" fill="url(#gl)"/><circle class="m led" cx="84" cy="110" r="4.500"/>'
            f'{worker(440, on(pts, 440) + 3, PEACOCK, theme, arm=False)}')
    svg("aiglass", theme, 480, 300, "A giant pair of glasses. One lens keeps a passing worker in frame, the other answers with a voice", css, body)


def slopgate(theme):
    pts = [(0, 238), (110, 232), (240, 230), (360, 233), (480, 226)]
    t = THEMES[theme]
    css = ("@keyframes mv{0%{transform:translateX(-60px);opacity:0}5%{opacity:1}42%,52%{transform:translateX(240px)}95%{opacity:1}100%{transform:translateX(540px);opacity:0}}"
           "@keyframes tag{0%,49%{opacity:0;transform:scale(.4)}53%,100%{opacity:1;transform:scale(1)}}"
           "@keyframes ok{0%,8%,58%,75%,100%{opacity:0}10%,20%,77%,87%{opacity:0}43%,56%{opacity:1}}"
           "@keyframes yes{0%,41%,57%,100%{opacity:0}44%,54%{opacity:1}}"
           ".mv{animation:mv 9s ease-in-out infinite}.tag{animation:tag 9s ease-out infinite}.yes{animation:yes 9s linear infinite}"
           ".d2{animation-delay:-6s}.d3{animation-delay:-3s}")
    lamp = lambda c, g, d: f'<g class="yes {d}" opacity="0"><circle cx="240" cy="98" r="60" fill="url(#{g})"/><circle cx="240" cy="98" r="13" fill="{c}"/></g>'
    ok = '<circle r="13" fill="#ffb000"/><path d="M-6 0L-1.500 5L6-5" fill="none" stroke="#2a1038" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    bad = f'<circle r="13" fill="{SINDOOR}"/><path d="M0-6V1M0 6V6.200" fill="none" stroke="#fff" stroke-width="3.400" stroke-linecap="round"/>'

    def card(mark, d, rest):
        lines = ('<circle class="q" cx="-15" cy="-46" r="4.500"/><circle class="q" cx="-15" cy="-22" r="4.500"/><path class="q" d="M-15-41V-27M-1-46H17M-1-34H17M-1-22H9"/>'
                 if mark == "ok" else '<path class="q" d="M-19-46C-13-54-9-38-3-46S7-38 17-46M-19-33C-13-41-9-25-3-33S7-25 17-33M-19-20C-13-28-9-12-3-20S7-12 17-20"/>')
        return (f'<g class="mv {d}" transform="translate({rest} 0)"><g transform="translate(0 232)"><rect class="o" x="-30" y="-62" width="60" height="58" rx="8"/>{lines}'
                f'<g transform="translate(28 -62)"><g class="tag {d}">{ok if mark == "ok" else bad}</g></g></g></g>')
    defs = (f'<radialGradient id="gs"><stop stop-color="{SINDOOR}" stop-opacity=".5"/><stop offset="1" stop-color="{SINDOOR}" stop-opacity="0"/></radialGradient>')
    body = (f'{ground([(0, 200), (120, 170), (230, 190), (340, 160), (480, 182)], 300, "gf")}{ground(pts, 300)}'
            f'<g mask="url(#ed)">{card("ok", "d1", 90)}{card("bad", "d2", 330)}{card("ok", "d3", 420)}</g>'
            f'<path class="i" style="stroke-width:9" d="M178 232V66M302 232V66"/><path class="i" style="stroke-width:9" d="M152 62Q240 42 328 62"/>'
            f'<path class="i" d="M240 54V85"/><circle class="o" cx="240" cy="98" r="13"/>'
            f'{lamp(MARIGOLD, "gl", "d1")}{lamp(SINDOOR, "gs", "d2")}{lamp(MARIGOLD, "gl", "d3")}'
            f'{worker(146, 236, NEEL if theme == "light" else PEACOCK, theme)}')
    svg("slopgate", theme, 480, 300, "Pull requests pass under a gate. Its lamp turns gold for good ones and red for spam, and each leaves with a label", css, body, defs)


def smriti(theme):
    pts = [(0, 246), (60, 238), (150, 244), (230, 236), (300, 214), (350, 176), (440, 170), (480, 178)]
    homes = [(58, 1.0), (134, .86), (210, 1.0)]
    css = ("@keyframes net{0%,34%,96%,100%{opacity:0}42%,88%{opacity:1}}.net{animation:net 9s linear infinite}"
           "@keyframes win{50%{opacity:.75}}.win{animation:win 3.500s ease-in-out infinite}")
    huts, links, dots = "", "", ""
    for k, (x, s) in enumerate(homes):
        y = on(pts, x) + 4
        huts += (f'<g transform="translate({x} {n(y)}) scale({s})"><path class="o" d="M-24 0V-32H24V0Z"/><path class="o" d="M-32-30L0-56L32-30Z"/>'
                 f'<circle class="win" style="animation-delay:-{k}s" cy="-16" r="32" fill="url(#gl)"/><rect class="m" x="-8" y="-25" width="16" height="16" rx="2"/></g>')
        sx, sy = x, y - 60 * s
        cx, cy = (sx + 396) / 2, 40 + k * 14
        d = f"M{n(sx)} {n(sy)}Q{n(cx)} {n(cy)} 392 {n(86)}"
        links += f'<path class="q" stroke-dasharray="1 10" d="{d}"/><path class="ms net" style="stroke-width:2.500" d="{d}"/>'
        q = [((1 - u) ** 2 * sx + 2 * u * (1 - u) * cx + u * u * 392, (1 - u) ** 2 * sy + 2 * u * (1 - u) * cy + u * u * 86) for u in (j / 10 for j in range(11))]
        fr = "".join(f"{44 + 4 * j + k * 3}%{{transform:translate({n(a)}px,{n(b)}px)}}" for j, (a, b) in enumerate(q))
        css += (f"@keyframes p{k}{{0%,{43 + k * 3}%{{opacity:0;transform:translate({n(q[0][0])}px,{n(q[0][1])}px)}}{44 + k * 3}%{{opacity:1}}{fr}{84 + k * 3}%{{opacity:1}}"
                f"{86 + k * 3}%,100%{{opacity:0;transform:translate({n(q[-1][0])}px,{n(q[-1][1])}px)}}}}.p{k}{{animation:p{k} 9s linear infinite}}")
        dots += f'<g class="p{k}" transform="translate({n(q[5][0])} {n(q[5][1])})"><circle r="20" fill="url(#gl)"/><circle class="m" r="6"/></g>'
    office = ('<path class="o" d="M352 176V112H432V176Z"/><path class="o" d="M344 112H440L392 88Z"/><path class="q" d="M368 124V164M384 124V164M400 124V164M416 124V164"/>')
    body = (f'{ground([(0, 206), (110, 176), (210, 200), (320, 150), (480, 128)], 300, "gf")}{links}{ground(pts, 300)}{office}{huts}{dots}'
            f'{worker(258, on(pts, 258) + 3, RANI, theme)}')
    svg("smriti", theme, 480, 300, "Three village homes stay lit with no signal. When a connection appears, their notes travel up to the district office", css, body)


# ── closing: the next lantern is blank ────────────────────────────────────────

def blank(theme):
    pts = [(0, 236), (90, 222), (190, 228), (290, 214), (390, 226), (480, 216)]
    y = on(pts, 236) + 3
    length = y - 33 - 144
    css = (f"@keyframes lift{{0%,14%,100%{{transform:translateY({n(length)}px)}}46%,90%{{transform:none}}}}"
           "@keyframes lit{0%,8%{opacity:0}22%,92%{opacity:1}100%{opacity:0}}"
           "@keyframes str{0%,14%,100%{transform:scaleY(0)}46%,90%{transform:none}}"
           ".lift{animation:lift 9s ease-in-out infinite}.lit{animation:lit 9s ease-in-out infinite}.str{animation:str 9s ease-in-out infinite}")
    paper = '<path class="o" d="M-27-44C-53-32-53 32-27 44H27C53 32 53-32 27-44Z"/><path class="q" d="M-41-22Q0-15 41-22M-46 0Q0 7 46 0M-41 22Q0 29 41 22" style="stroke-width:1.500"/>'
    body = (f'{ground(pts, 300)}<g transform="translate(245 {n(y - 33)})"><g class="str"><path class="th" style="stroke-width:2" d="M0 0V{n(-length)}"/></g></g>'
            f'{worker(236, y, PEACOCK, theme)}<g transform="translate(245 94)"><g class="lift">{paper}'
            f'<g class="lit"><circle r="92" fill="url(#gl)"/>{LANTERN}</g></g></g>')
    svg("blank", theme, 480, 300, "A worker lights a blank lantern and lets it rise. Nothing is written on it yet", css, body, LANTERN_DEFS)


if __name__ == "__main__":
    year = weeks()
    for name in THEMES:
        hero(name, year)
        for scene in (ledge, dhwani, flare, aiglass, slopgate, smriti, blank):
            scene(name)
