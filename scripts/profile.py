"""Draws the pictures of the profile as SVG. Text becomes outlines, so it looks the same everywhere.

    pip install fonttools brotli uharfbuzz
    npm install simple-icons@11 @fontsource/fira-code
    python3 scripts/profile.py archivo-latin.woff2 node_modules

commits.json holds the commits by koussayx8, without merges, per week (Monday) in the four public
repositories on the profile. It was counted on 23 December 2026.
"""
import datetime as dt
import io
import json
import re
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets"
GROUND, PANEL, LINE, INK, SOFT = "#1a1b26", "#24283b", "#3b4261", "#dfe4ff", "#a9b1d6"
BLUE, CYAN, GREEN, ORANGE, PURPLE = "#7aa2f7", "#7dcfff", "#9ece6a", "#ff9e64", "#bb9af7"
ICONS = {
    "Kubernetes": ("kubernetes", "#326ce5"), "Docker": ("docker", "#2496ed"), "Helm": ("helm", "#0f1689"),
    "Argo CD": ("argo", "#ef7b4d"), "AWS": ("amazonaws", "#232f3e"), "Terraform": ("terraform", "#844fba"),
    "Ansible": ("ansible", "#e00"), "OpenStack": ("openstack", "#ed1944"), "Jenkins": ("jenkins", "#d24939"),
    "GitHub Actions": ("githubactions", "#2088ff"), "Trivy": ("trivy", "#1904da"), "SonarQube": ("sonarqube", "#4e9bcd"),
    "Prometheus": ("prometheus", "#e6522c"), "Grafana": ("grafana", "#f46800"), "Bash": ("gnubash", "#3a7d2c"),
    "Java": ("openjdk", "#c8641e"), "Spring Boot": ("springboot", "#4d9e2a"), "Angular": ("angular", "#dd0031"),
    "PostgreSQL": ("postgresql", "#4169e1"), "MySQL": ("mysql", "#4479a1"), "MongoDB": ("mongodb", "#3a9142"),
    "Linux": ("linux", "#b98a00"), "GitHub": ("github", "#434a6b"), "LinkedIn": ("linkedin", "#0a66c2"),
    "Email": ("gmail", "#d93025"),
}


class Face:
    def __init__(self, path, **axes):
        font = TTFont(path)
        if axes:
            font = instantiateVariableFont(font, axes)
        font.flavor = None
        data = io.BytesIO()
        font.save(data)
        self.glyphs, self.names = font.getGlyphSet(), font.getGlyphOrder()
        self.upem = font["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(data.getvalue()))

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        return [(g.codepoint, p.x_advance, p.x_offset) for g, p in zip(buf.glyph_infos, buf.glyph_positions)]


class Svg:
    faces, icons = {}, None

    def __init__(self, w, h, label, ground=GROUND):
        self.w, self.h, self.label, self.ground = w, h, label, ground
        self.body, self.defs, self.css = [], {}, ""

    def add(self, s):
        self.body.append(s)

    def rect(self, x, y, w, h, fill, r=0, extra=""):
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" fill="{fill}" {extra}/>')

    def width(self, text, size, style="body"):
        f = self.faces[style]
        return sum(a for _, a, _ in f.shape(text)) / f.upem * size

    def text(self, x, y, text, size, fill, style="body", anchor="start"):
        f = self.faces[style]
        w, s = self.width(text, size, style), size / f.upem
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        out, pos = [], 0
        for gid, adv, off in f.shape(text):
            key = f"{style[:2]}{gid}"
            if key not in self.defs:
                pen = SVGPathPen(f.glyphs, ntos=lambda v: f"{v:.0f}")
                f.glyphs[f.names[gid]].draw(pen)
                self.defs[key] = pen.getCommands()
            if self.defs[key]:
                out.append(f'<use href="#{key}" x="{pos + off:.0f}"/>')
            pos += adv
        self.add(f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f} {-s:.4f})" fill="{fill}">{"".join(out)}</g>')
        return w

    def wrap(self, x, y, text, size, fill, width, style="body", lead=1.4):
        line, lines = "", []
        for word in text.split():
            if line and self.width(f"{line} {word}", size, style) > width:
                lines.append(line)
                line = word
            else:
                line = f"{line} {word}".strip()
        for i, item in enumerate(lines + [line]):
            self.text(x, y + i * size * lead, item, size, fill, style)
        return y + len(lines) * size * lead

    def icon(self, name, x, y, size):
        slug, color = ICONS[name]
        path = re.search(r' d="([^"]+)"', (self.icons / f"{slug}.svg").read_text())[1]
        self.rect(x, y, size, size, color, size * .24)
        k = size * .6 / 24
        self.add(f'<path transform="translate({x + size * .2:.1f} {y + size * .2:.1f}) scale({k:.3f})" fill="#fff" d="{path}"/>')

    def pill(self, name, x, y, h=48, size=20):
        w = h + self.width(name, size, "semi") + 26
        self.rect(x, y, w, h, PANEL, 12)
        self.icon(name, x + 5, y + 5, h - 10)
        self.text(x + h + 8, y + h / 2 + size * .35, name, size, INK, "semi")
        return w

    def save(self, name):
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.defs.items() if d)
        style = f"<style>{self.css}</style>" if self.css else ""
        back = f'<rect width="{self.w}" height="{self.h:g}" rx="18" fill="{self.ground}"/>' if self.ground else ""
        (OUT / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h:g}" width="{self.w}" height="{self.h:g}" '
            f'role="img" aria-label="{self.label}">{style}<defs>{defs}</defs>{back}{"".join(self.body)}</svg>\n')


MOTION = "@media (prefers-reduced-motion:no-preference)"


def typing(s, x, y, size, phrases, color, every=4.5):
    """Types the phrases one after the other. Without motion, only the first one shows."""
    cw, total = s.width("m", size, "mono"), every * len(phrases)
    frames = []
    for i, phrase in enumerate(phrases):
        a, share, n = i / len(phrases) * 100, 100 / len(phrases), len(phrase)
        s.add(f'<g class="t{i}">')
        s.text(x, y, phrase, size, color, "mono")
        s.rect(x, y - size, n * cw + 4, size * 1.4, s.ground, 0, f'class="c{i} cover"')
        s.add("</g>")
        s.css += f".t{i}{{opacity:{0 if i else 1}}}"
        show = "" if i == 0 else "0%{opacity:0}"
        frames.append(f".t{i}{{animation:t{i} {total}s step-end infinite}}.c{i}{{animation:c{i} {total}s linear infinite}}"
                      f"@keyframes t{i}{{{show}{a:.2f}%{{opacity:1}}{a + share:.2f}%{{opacity:0}}{'' if i == len(phrases) - 1 else '100%{opacity:0}'}}}"
                      f"@keyframes c{i}{{0%,{a:.2f}%{{transform:none;animation-timing-function:steps({n})}}"
                      f"{a + share * .4:.2f}%,100%{{transform:translateX({n * cw:.1f}px)}}}}")
    s.css += f".cover{{transform:translateX({s.w}px)}}{MOTION}{{{''.join(frames)}}}"


def hero(narrow):
    s = Svg(640 if narrow else 1200, 620 if narrow else 400, "Koussay Belhouchet, Cloud, DevOps and Platform Engineer")
    m = 40 if narrow else 60
    s.add('<pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="13" cy="13" r="1.3" fill="#2f3450"/></pattern>')
    s.rect(0, 0, s.w, s.h, "url(#dots)", 18)
    y = 92 if narrow else 128
    s.text(m, y, "Hi there, I'm", 32, SOFT, "semi")
    if narrow:
        s.text(m, y + 76, "Koussay", 76, INK, "title")
        s.text(m, y + 154, "Belhouchet", 76, INK, "title")
        ty = y + 226
    else:
        s.text(m, y + 70, "Koussay", 70, INK, "title")
        s.text(m, y + 142, "Belhouchet", 70, INK, "title")
        ty = y + 206
    typing(s, m, ty, 25 if narrow else 26, ["Cloud | DevOps | Platform Engineer", "Always learning, always automating",
                                            "Commit, scan, sign, deploy"], CYAN)
    # A release on its way: from the commit, through the checks, to a pod.
    names = ["GitHub", "GitHub Actions", "Trivy", "Argo CD", "Kubernetes"]
    labels = ["commit", "build", "scan", "sync", "run"]
    if narrow:
        size, step, x0, cy = 72, 122, m, 404
        points = [(x0 + i * step, cy) for i in range(5)]
    else:
        size = 80
        points = [(752, 72), (752 + 156, 72), (752 + 312, 72), (752 + 312, 236), (752 + 156, 236)]
    centre = [(x + size / 2, y + size / 2) for x, y in points]
    path = "M" + "L".join(f"{x:g} {y:g}" for x, y in centre)
    length = sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(centre, centre[1:]))
    s.add(f'<path d="{path}" fill="none" stroke="{LINE}" stroke-width="4"/>')
    s.add(f'<path class="run" d="{path}" fill="none" stroke="{GREEN}" stroke-width="6" stroke-linecap="round" '
          f'stroke-dasharray="26 {length:g}" stroke-dashoffset="30"/>')
    s.css += (f"{MOTION}{{.run{{animation:run 6s linear infinite}}.pod{{animation:pod 6s ease-in-out infinite}}}}"
              f"@keyframes run{{0%{{stroke-dashoffset:26}}70%,100%{{stroke-dashoffset:{-length:g}}}}}"
              "@keyframes pod{0%,68%{fill:#2f3450}76%,92%{fill:#9ece6a}100%{fill:#2f3450}}")
    for (x, y), name, label in zip(points, names, labels):
        s.rect(x - 7, y - 7, size + 14, size + 14, GROUND, 24)
        s.icon(name, x, y, size)
        lw = s.width(label, 22 if narrow else 19, "mono") + 12
        s.rect(x + size / 2 - lw / 2, y + size + 8, lw, 30, GROUND)
        s.text(x + size / 2, y + size + 30, label, 22 if narrow else 19, SOFT, "mono", "middle")
    if narrow:
        for i in range(8):
            s.rect(m + i * 71, 548, 63, 28, GREEN, 7, f'class="pod" style="animation-delay:{i * .08:.2f}s"')
    else:
        for i in range(6):
            s.rect(752 + i % 2 * 46, 238 + i // 2 * 28, 38, 21, GREEN, 6, f'class="pod" style="animation-delay:{i * .08:.2f}s"')
    s.save(f"hero{'-phone' if narrow else ''}.svg")


def terminal():
    s = Svg(620, 470, "Terminal: role Cloud, DevOps and Platform; degree ESPRIT 2026; status ready to deploy")
    s.rect(0, 0, 620, 52, PANEL, 18)
    s.rect(0, 34, 620, 18, PANEL)
    for i, c in enumerate(["#f7768e", "#e0af68", GREEN]):
        s.rect(22 + i * 26, 19, 14, 14, c, 7)
    s.text(310, 33, "koussay@cluster", 18, SOFT, "mono", "middle")
    lines = [[("$ ", GREEN), ("kubectl get engineer koussay", INK)],
             [("kind: ", BLUE), ("Engineer", INK)],
             [("focus: ", BLUE), ("[cloud, devops, platform]", INK)],
             [("degree: ", BLUE), ("ESPRIT, 2026", INK)],
             [("home: ", BLUE), ("Tunisia", INK)],
             [("openTo: ", BLUE), ("[relocation, remote]", INK)],
             [("speaks: ", BLUE), ("[arabic, french, english]", INK)],
             [("status: ", BLUE), ("ReadyToDeploy", GREEN)]]
    s.css = f"{MOTION}{{.l{{animation:l .01s both}}.k{{animation:k 1.1s step-end infinite}}}}@keyframes l{{from{{opacity:0}}}}@keyframes k{{50%{{opacity:0}}}}"
    for i, parts in enumerate(lines):
        s.add(f'<g class="l" style="animation-delay:{.5 + (i and .7) + i * .22:.2f}s">')
        x, y = 28, 100 + i * 42
        for text, color in parts:
            x += s.text(x, y, text, 22, color, "mono")
        s.add("</g>")
    s.text(28, 100 + 8 * 42, "$", 22, GREEN, "mono")
    s.rect(54, 100 + 8 * 42 - 19, 12, 25, INK, 2, 'class="k"')
    s.save("terminal.svg")


def stack(narrow):
    groups = [("Containers and GitOps", ["Kubernetes", "Docker", "Helm", "Argo CD"]),
              ("Cloud and automation", ["AWS", "Terraform", "Ansible", "OpenStack"]),
              ("CI/CD and security", ["GitHub Actions", "Jenkins", "Trivy", "SonarQube"]),
              ("Monitoring", ["Prometheus", "Grafana"]),
              ("Code and system", ["Bash", "Java", "Spring Boot", "Angular", "Linux"]),
              ("Databases", ["PostgreSQL", "MySQL", "MongoDB"])]
    s = Svg(640 if narrow else 1200, 0, "Tech stack: " + ", ".join(n for _, g in groups for n in g))
    m, y = 36 if narrow else 44, 40
    for i, (title, names) in enumerate(groups):
        if narrow:
            s.text(m, y + 18, title, 24, SOFT, "semi")
            x, y = m, y + 36
        else:
            s.text(m, y + 36, title, 23, SOFT, "semi")
            x = 310
        for name in names:
            h, size = (58, 24) if narrow else (56, 23)
            w = h + s.width(name, size, "semi") + 26
            if x + w > s.w - m + 2:
                x, y = m if narrow else 310, y + h + 10
            x += s.pill(name, x, y, h, size) + 10
        y += 94 if narrow else 74
    s.h = y + (0 if narrow else 24)
    s.save(f"stack{'-phone' if narrow else ''}.svg")


def journey(narrow):
    """Source: the public CV. A branch per project, merged into the degree."""
    items = [("IOLABS internship", "Jul–Aug 2024", "Jenkins pipelines with security gates", ORANGE),
             ("OpenStack private cloud", "Nov 2024–May 2025", "Kubernetes clusters from Ansible and Heat, team of seven", CYAN),
             ("HYDATIS internship", "Jul–Aug 2025", "AWS and EKS as Terraform modules, delivered by Argo CD", PURPLE),
             ("NEXUS at IOLABS", "Apr–Oct 2026", "Kubernetes incident response, built alone", GREEN)]
    step = 152 if narrow else 92
    s = Svg(640 if narrow else 1200, (170 if narrow else 150) + 5 * step - (60 if narrow else 40), "My path as a Git history")
    x0, x1, top = 56, 104, 64
    end = top + 5 * step
    s.add(f'<path d="M{x0} {top}V{end}" stroke="{BLUE}" stroke-width="4"/>')

    def dot(x, y, color):
        s.add(f'<circle cx="{x}" cy="{y:g}" r="10" fill="{color}" stroke="{GROUND}" stroke-width="4"/>')

    big, small = (26, 22) if narrow else (24, 20)
    left = 146
    dot(x0, top, BLUE)
    s.text(left, top + 8, "Engineering degree in cloud computing, ESPRIT" if not narrow else "Engineering degree, ESPRIT", big, INK, "semi")
    if not narrow:
        s.text(s.w - 48, top + 8, "2021", small, SOFT, "mono", "end")
    for i, (title, when, what, color) in enumerate(items):
        y = top + (i + 1) * step - (20 if narrow else 12)
        s.add(f'<path d="M{x0} {y - 44:g}C{x0} {y - 20:g} {x1} {y - 26:g} {x1} {y:g}C{x1} {y + 26:g} {x0} {y + 20:g} {x0} {y + 44:g}" '
              f'fill="none" stroke="{color}" stroke-width="4"/>')
        dot(x1, y, color)
        s.text(left, y, title, big, INK, "semi")
        if narrow:
            s.text(left, y + 30, when, 20, color, "mono")
            s.wrap(left, y + 60, what, small, SOFT, s.w - left - 30, lead=1.25)
        else:
            s.text(left, y + 30, what, small, SOFT)
            s.text(s.w - 48, y, when, small, color, "mono", "end")
    dot(x0, end, BLUE)
    s.text(left, end + 8, "Graduated, open to full-time roles", big, INK, "semi")
    if not narrow:
        s.text(s.w - 48, end + 8, "2026", small, SOFT, "mono", "end")
    s.h = end + 52
    s.save(f"journey{'-phone' if narrow else ''}.svg")


def activity(narrow):
    data = {dt.date.fromisoformat(k): v for k, v in json.loads((HERE / "commits.json").read_text()).items()}
    start = dt.date(2025, 12, 29)
    values = [data.get(start + dt.timedelta(7 * i), 0) for i in range(52)]
    s = Svg(640 if narrow else 1200, 480 if narrow else 400, "Commits per week in 2026")
    m = 36 if narrow else 48
    s.text(m, 66, f"{sum(values)} commits in 2026", 34, INK, "title")
    y = s.wrap(m, 104, "My commits per week in the public repositories on this page, without merges, up to 23 December.",
               22 if narrow else 20, SOFT, s.w - 2 * m)
    left, right, top, base = m + 44, s.w - m, y + 44, s.h - 60
    step = (right - left) / 52
    py = lambda v: base - v / 250 * (base - top)
    for v in (0, 100, 200):
        s.rect(left, py(v), right - left, 1.5, LINE)
        s.text(left - 10, py(v) + 6, str(v), 20 if narrow else 17, SOFT, "body", "end")
    bar = step - (3 if narrow else 6)
    for i, v in enumerate(values):
        if v:
            h, x = max(2, base - py(v)), left + i * step + (step - bar) / 2
            k = min(4, h, bar / 2)
            s.add(f'<path d="M{x:.1f} {base:g}v{k - h:.1f}q0 {-k:g} {k:g} {-k:g}h{bar - 2 * k:.1f}q{k:g} 0 {k:g} {k:g}v{h - k:.1f}z" fill="{BLUE}"/>')
    i = values.index(max(values))
    s.rect(left + i * step - 250, py(max(values)) + 18, 242, 28, GROUND)
    s.text(left + i * step - 12, py(max(values)) + 14, f"{max(values)} in the week before", 21 if narrow else 19, INK, "semi", "end")
    s.text(left + i * step - 12, py(max(values)) + 40, "the NEXUS pilot", 21 if narrow else 19, INK, "semi", "end")
    for month, label in [(1, "Jan"), (4, "Apr"), (7, "Jul"), (10, "Oct")]:
        s.text(left + (dt.date(2026, month, 1) - start).days / 7 * step, base + 32, label, 21 if narrow else 18, SOFT)
    s.save(f"activity{'-phone' if narrow else ''}.svg")


def project(slug, title, text, names, color, narrow):
    s = Svg(640 if narrow else 1200, 290 if narrow else 196, f"{title}: {text}")
    m = 40 if narrow else 48
    s.text(m, 66, title, 32 if narrow else 30, INK, "title")
    y = s.wrap(m, 108 if narrow else 104, text, 24 if narrow else 21, SOFT, s.w - 2 * m)
    size = 52 if narrow else 44
    for i, name in enumerate(names):
        s.icon(name, m + i * (size + 12), s.h - size - (34 if narrow else 30), size)
    label = "Open repository"
    fs = 23 if narrow else 20
    s.text(s.w - m, s.h - (52 if narrow else 45), label, fs, color, "semi", "end")
    s.save(f"project-{slug}{'-phone' if narrow else ''}.svg")


def button(name, label):
    s = Svg(10, 56, label, None)
    s.w = round(s.pill(name, 0, 0, 56, 22))
    s.save(f"button-{name.lower()}.svg")


if __name__ == "__main__":
    archivo, modules = sys.argv[1], Path(sys.argv[2])
    Svg.icons = modules / "simple-icons" / "icons"
    Svg.faces = {"title": Face(archivo, wght=680, wdth=112), "semi": Face(archivo, wght=620, wdth=100),
                 "body": Face(archivo, wght=420, wdth=100),
                 "mono": Face(modules / "@fontsource/fira-code/files/fira-code-latin-500-normal.woff2")}
    terminal()
    for narrow in (False, True):
        hero(narrow)
        stack(narrow)
        journey(narrow)
        activity(narrow)
        project("nexus", "NEXUS", "Kubernetes incident response where the AI can ask for a repair but never holds the authority to act.",
                ["Kubernetes", "Argo CD", "Prometheus", "GitHub Actions"], GREEN, narrow)
        project("hydatis", "AWS EKS platform", "Reusable Terraform modules for a network and an EKS cluster, delivered from Git with Argo CD.",
                ["AWS", "Terraform", "Argo CD", "Grafana"], PURPLE, narrow)
        project("openstack", "Outdoors on Kubernetes", "Manifests for seven Spring Boot services that ran on a private OpenStack cloud.",
                ["Kubernetes", "OpenStack", "Spring Boot", "Angular"], CYAN, narrow)
    button("LinkedIn", "LinkedIn")
    button("Email", "Email")
