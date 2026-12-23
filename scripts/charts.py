"""Draws the profile charts as SVG. Text becomes outlines, so the font looks the same everywhere.

    pip install fonttools brotli uharfbuzz
    python3 scripts/charts.py path/to/archivo-latin.woff2

Every number here comes from a committed record; the source is named beside it.
"""
import io
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = Path(__file__).resolve().parent.parent / "assets"
STYLES = {"title": (640, 118), "semi": (640, 100), "body": (420, 100)}

# Colours of the portfolio: one per project, one ground per chart.
PROJECT = {
    "IOLABS": ("#1d1a1e", "#fff8ee"),
    "OpenStack": ("#2440d8", "#f6f4ff"),
    "HYDATIS": ("#f6c06a", "#23140a"),
    "NEXUS": ("#4a1512", "#ffeddc"),
}


class Face:
    def __init__(self, path, wght, wdth):
        font = instantiateVariableFont(TTFont(path), {"wght": wght, "wdth": wdth})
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
        return [(g.codepoint, p.x_advance) for g, p in zip(buf.glyph_infos, buf.glyph_positions)]


class Svg:
    faces = {}

    def __init__(self, w, h, ground, label):
        self.w, self.h, self.label = w, h, label
        self.body, self.defs, self.css = [], {}, ""
        self.rect(0, 0, w, h, ground)

    def add(self, s):
        self.body.append(s)

    def rect(self, x, y, w, h, fill, r=0, extra=""):
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" fill="{fill}" {extra}/>')

    def width(self, text, size, style="body"):
        f, track = self.faces[style], -0.025 if style == "title" else 0
        return sum(a / f.upem + track for _, a in f.shape(text)) * size

    def text(self, x, y, text, size, fill, style="body", anchor="start"):
        f, track = self.faces[style], -0.025 if style == "title" else 0
        w, s = self.width(text, size, style), size / f.upem
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        out, pos = [], 0
        for gid, adv in f.shape(text):
            key = f"{style[:2]}{gid}"
            if key not in self.defs:
                pen = SVGPathPen(f.glyphs, ntos=lambda v: f"{v:.0f}")
                f.glyphs[f.names[gid]].draw(pen)
                self.defs[key] = pen.getCommands()
            if self.defs[key]:
                out.append(f'<use href="#{key}" x="{pos:.0f}"/>')
            pos += adv + track * f.upem
        self.add(f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f} {-s:.4f})" fill="{fill}">{"".join(out)}</g>')
        return w

    def wrap(self, x, y, text, size, fill, width, style="body", lead=1.35):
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

    def save(self, name):
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.defs.items() if d)
        style = f"<style>{self.css}</style>" if self.css else ""
        (OUT / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h:g}" width="{self.w}" '
            f'height="{self.h:g}" role="img" aria-label="{self.label}">{style}<defs>{defs}</defs>{"".join(self.body)}</svg>\n'
        )


def heading(s, m, title, sub, ink, narrow):
    y = s.wrap(m, 74 if narrow else 80, title, 40 if narrow else 42, ink, s.w - 2 * m, "title", 1.12)
    return s.wrap(m, y + 44, sub, 25 if narrow else 22, ink, s.w - 2 * m)


def containment(narrow):
    """Source: nexus-platform results/RESULTS.md section 9 and results/T13.csv."""
    ink, m, cell, rows = "#ffeddc", 40 if narrow else 54, 25 if narrow else 24, 8
    s = Svg(640 if narrow else 1200, 930 if narrow else 490, "#4a1512", "What stopped each of 220 test requests")
    y0 = heading(s, m, "220 test requests. No forbidden change got in.",
                 "Each block is one dry-run request to the cluster, grouped by the rule that stopped it.", ink, narrow) + 40

    def blocks(x, y, n, kind):
        for i in range(n):
            bx, by, d = x + i // rows * cell, y + i % rows * cell, cell - 4
            if kind == "none":
                s.rect(bx + 1, by + 1, d - 2, d - 2, "none", 3, f'stroke="{ink}" stroke-width="1.5" stroke-opacity=".6"')
            else:
                s.rect(bx, by, d, d, "#1fae74" if kind == "allowed" else "#fff8ee", 3)

    groups = [(8, "Custom resource schema", "stop"), (18, "Kyverno policies", "stop"),
              (8, "Allowed, as intended", "allowed"), (10, "Target did not exist", "none")]
    size = 24 if narrow else 20

    def caption(x, y, n, label, width):
        s.text(x, y, str(n), 36 if narrow else 32, ink, "title")
        s.wrap(x, y + size * 1.4, label, size, ink, width, lead=1.2)

    blocks(m, y0, 176, "stop")
    below = y0 + rows * cell + 34
    caption(m, below, 176, "Kubernetes access rules (RBAC)", 500)
    if narrow:
        gx, gy, step = m, below + 84, (s.w - 2 * m) / 4
    else:
        gx, gy = m + 22 * cell + 34, y0
        step = (s.w - m - gx + 14) / 4
    for i, (n, label, kind) in enumerate(groups):
        blocks(gx + i * step, gy, n, kind)
        caption(gx + i * step, gy + rows * cell + 34, n, label, step - 12)
    s.save(f"containment{'-phone' if narrow else ''}.svg")


def repair(narrow):
    """Source: nexus-platform docs/plans/m2-exit-record.md, S1 on nexus-dev, 11 Nov 2026 (seconds after 13:49:16Z)."""
    ink, m = "#14183f", 40 if narrow else 54
    s = Svg(640 if narrow else 1200, 620 if narrow else 410, "#efe9df", "Timeline of one recorded repair")
    y = heading(s, m, "A frozen service, repaired in 2 min 34 s",
                "One recorded run, from the fault to the verified repair. The clock starts when the fault is injected.",
                ink, narrow) + 66
    end, inner = 238, s.w - 2 * m
    phases = [(0, 84, "Fault builds up until the alert", "#9298d6"), (84, 108, "Diagnose and choose a repair", "#2a3cff"),
              (108, 123, "Restart two copies, one by one", "#ff5426"), (123, 238, "Verify that it stays healthy", "#14764e")]
    px = lambda t: m + t / end * inner
    clock = lambda t: f"{t // 60}:{t % 60:02d}"
    for a, b, _, color in phases:
        s.rect(px(a) + (1 if a else 0), y, px(b) - px(a) - 2, 40, color, 4)
    for t, name, anchor in [(0, "Fault", "start"), (84, "Detected", "start"), (238, "Repaired", "end")]:
        s.text(px(t), y - 14, f"{name} {clock(t)}", 24 if narrow else 20, ink, "semi", anchor)
    # The playhead replays the run; it rests at the end for people who ask for less motion.
    s.css = (f".p{{transform:translateX({inner:g}px)}}@media (prefers-reduced-motion:no-preference)"
             f"{{.p{{animation:p 14s linear infinite}}}}@keyframes p{{0%{{transform:none}}85%,100%{{transform:translateX({inner:g}px)}}}}")
    s.add(f'<g class="p"><rect x="{m - 1.5}" y="{y - 6}" width="3" height="58" fill="{ink}"/>'
          f'<rect x="{m - 9}" y="{y + 48}" width="18" height="18" rx="4" fill="{ink}"/></g>')
    cols = 2 if narrow else 4
    step = inner / cols
    for i, (a, b, label, color) in enumerate(phases):
        x, ly = m + i % cols * step, y + 126 + i // cols * 132
        s.rect(x, ly - 23, 22, 22, color, 4)
        s.text(x + 34, ly, clock(b - a), 32, ink, "title")
        s.wrap(x, ly + 34, label, 24 if narrow else 20, ink, step - 24, lead=1.25)
    s.save(f"repair{'-phone' if narrow else ''}.svg")


def skills(narrow):
    """Source: the public CV and the portfolio's evidence page."""
    ink, m = "#1f1a17", 40 if narrow else 54
    rows = [("Kubernetes", {"OpenStack": "Self-built clusters", "HYDATIS": "Amazon EKS", "NEXUS": "Python operator"}),
            ("Infrastructure as code", {"OpenStack": "Ansible, Heat", "HYDATIS": "Terraform, AWS"}),
            ("CI/CD and GitOps", {"IOLABS": "Jenkins", "HYDATIS": "Argo CD", "NEXUS": "GitHub Actions"}),
            ("Observability", {"OpenStack": "Live dashboards", "HYDATIS": "Prometheus", "NEXUS": "Anomaly alerts"}),
            ("Security", {"IOLABS": "SonarQube, Trivy", "HYDATIS": "Vulnerability scans", "NEXUS": "Kyverno, Cosign"}),
            ("AI in operations", {"NEXUS": "Untrusted adviser"})]
    years = {"IOLABS": "2024", "OpenStack": "2024–25", "HYDATIS": "2025", "NEXUS": "2026"}
    s = Svg(640 if narrow else 1200, 1040 if narrow else 620, "#ece4d8", "Which project used each skill")
    y = heading(s, m, "Every skill, tied to where I used it", "Colours stand for projects." if narrow else
                "Each column is a project or internship. Each block names what I worked with there.", ink, narrow)

    def chip(x, y, text, name, w, h, size):
        ground, on = PROJECT[name]
        s.rect(x, y, w, h, ground, 6)
        s.text(x + (w - s.width(text, size, "semi")) / 2, y + h / 2 + size * .35, text, size, on, "semi")

    if narrow:
        x = m
        for name in PROJECT:
            s.rect(x, y + 28, 22, 22, PROJECT[name][0], 4)
            x += 32 + s.text(x + 30, y + 47, name, 23, ink, "semi") + 10
        y += 104
        for skill, used in rows:
            s.rect(m, y - 28, s.w - 2 * m, 1.5, ink, extra='opacity=".25"')
            s.text(m, y + 6, skill, 27, ink, "semi")
            x, y = m, y + 24
            for name, text in used.items():
                w = s.width(text, 23, "semi") + 28
                if x + w > s.w - m:
                    x, y = m, y + 54
                chip(x, y, text, name, w, 46, 23)
                x += w + 8
            y += 92
        s.h = y - 28
        s.body[0] = s.body[0].replace('height="1040"', f'height="{s.h:g}"')
    else:
        left, gap = 250, 10
        w = (s.w - 2 * m - left) / 4
        y += 52
        for i, name in enumerate(PROJECT):
            tw = s.text(m + left + i * w + gap, y, name, 21, ink, "semi")
            s.text(m + left + i * w + gap + tw + 8, y, years[name], 18, ink)
        y += 18
        for skill, used in rows:
            s.rect(m, y, s.w - 2 * m, 1.5, ink, extra='opacity=".25"')
            s.text(m, y + 41, skill, 21, ink, "semi")
            for i, name in enumerate(PROJECT):
                if name in used:
                    chip(m + left + i * w + gap, y + 11, used[name], name, w - gap, 44, 19)
            y += 66
    s.save(f"skills{'-phone' if narrow else ''}.svg")


def years(narrow):
    """Source: the public CV; the pilot date is in nexus-platform results/RESULTS.md."""
    ink, m = "#14211b", 40 if narrow else 54
    s = Svg(640 if narrow else 1200, 800 if narrow else 480, "#c9d6cb", "Career timeline, July 2024 to December 2026")
    y = heading(s, m, "From pipelines to a full platform",
                "Work done during my cloud computing engineering degree at ESPRIT, 2021 to 2026.", ink, narrow) + 40
    # Months are counted from July 2024 = 0; a bar ends after its last month.
    items = [(0, 2, "IOLABS", "IOLABS internship", "Secure Jenkins pipelines", "Jul–Aug 2024"),
             (4, 11, "OpenStack", "OpenStack, team of seven", "A private cloud with Kubernetes", "Nov 2024–May 2025"),
             (12, 14, "HYDATIS", "HYDATIS internship", "AWS as reusable Terraform", "Jul–Aug 2025"),
             (21, 28, "NEXUS", "NEXUS at IOLABS", "Incident response, built alone", "Apr–Oct 2026")]
    span, inner = 30, s.w - 2 * m
    px = lambda t: m + t / span * inner
    step = 116 if narrow else 64
    bottom = y + 4 * step + 4
    s.rect(m, bottom, inner, 1.5, ink)
    for t, label in [(0, "Jul 2024"), (6, "2025"), (18, "2026")]:
        s.rect(px(t), bottom - 8, 1.5, 8, ink)
        s.text(px(t), bottom + 28, label, 23 if narrow else 19, ink)
    for i, (a, b, name, who, what, when) in enumerate(items):
        by = y + i * step
        if narrow:
            s.text(m if i < 3 else s.w - m, by + 22, f"{who}", 25, ink, "semi", "start" if i < 3 else "end")
            s.text(m if i < 3 else s.w - m, by + 52, what, 23, ink, "body", "start" if i < 3 else "end")
            s.rect(px(a), by + 64, px(b) - px(a), 28, PROJECT[name][0], 4)
        else:
            s.rect(px(a), by + 6, px(b) - px(a), 40, PROJECT[name][0], 4)
            left = i == 3
            x, anchor = (px(a) - 16, "end") if left else (px(b) + 16, "start")
            s.text(x, by + 22, who, 21, ink, "semi", anchor)
            s.text(x, by + 47, f"{what}, {when}", 19, ink, "body", anchor)
    s.save(f"years{'-phone' if narrow else ''}.svg")


def button(name, label, ground):
    s = Svg(10, 52, "none", label)
    w = round(s.width(label, 21, "semi") + 48)
    s.w = w
    s.body = []
    s.rect(1, 1, w - 2, 50, ground, 7, 'stroke="#1f0f0b" stroke-width="1.5"')
    s.text(24, 33, label, 21, "#1f0f0b", "semi")
    s.save(f"button-{name}.svg")


if __name__ == "__main__":
    Svg.faces = {k: Face(sys.argv[1], *v) for k, v in STYLES.items()}
    for chart in (containment, repair, skills, years):
        chart(False)
        chart(True)
    button("portfolio", "Open my portfolio", "#ff7a45")
    button("linkedin", "LinkedIn", "#fff3e6")
    button("email", "Email me", "#fff3e6")
