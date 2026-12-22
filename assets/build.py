"""Builds the README images. Edit the text or colours below, then run:

    pip install fonttools brotli uharfbuzz
    python assets/build.py path/to/Portfolio/fonts

Text becomes outlines because GitHub does not load web fonts inside images.
"""
import io
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).parent
W = 1000
THEMES = {
    "light": {"ink": "#000", "paper": "#fff", "card": "#f2f2f2", "muted": "#595959", "edge": "none"},
    "dark": {"ink": "#fff", "paper": "#000", "card": "#151b23", "muted": "#a3abb5", "edge": "#ffffff26"},
}
STACK = [  # name, tile colour, text colour ("ink" tiles flip with the theme)
    ("TypeScript", "#007acc", "#fff"), ("JavaScript", "#f7df1e", "#000"), ("Rust", "ink", "paper"),
    ("Python", "#3670a0", "#fff"), ("Next.js", "ink", "paper"), ("Node.js", "#4e8340", "#fff"),
    ("HTML5", "#cf4823", "#fff"), ("Figma", "#d3441a", "#fff"), ("WebGL", "#990000", "#fff"),
    ("Electron", "#191970", "#fff"), ("Supabase", "#3ecf8e", "#000"), ("Bootstrap", "#7952b3", "#fff"),
]
PROJECTS = [  # file name, title, description lines, language, note
    ("autobright", "AutoBrightWin10", ["Automatic screen brightness for Windows,", "using your webcam as a light sensor."], "Rust", ""),
    ("macmoji", "macmoji", ["macOS emoji for Windows 11, in any app", "that uses the Windows emoji font."], "Rust", "Fork of jjjuk/emoji-win"),
    ("aulert", "Aulert", ["A heads-up for Google Classroom: grades,", "deadline changes and teacher comments."], "TypeScript", "Private repo"),
]
SMILE = "M69 322C110 345 150 353 190 351C250 348 310 318 350 286C385 257 410 225 435 193"
SPRING = "cubic-bezier(.34,1.56,.64,1)"


class Font:
    def __init__(self, path):
        self.tt = TTFont(path)
        self.tt.flavor = None  # harfbuzz needs plain sfnt, not woff2
        raw = io.BytesIO()
        self.tt.save(raw)
        self.hb = hb.Font(hb.Face(raw.getvalue()))
        self.glyphs = self.tt.getGlyphSet()
        self.upem = self.tt["head"].unitsPerEm

    def glyph_paths(self, text, size, x, y, max_w=W):
        """One path per glyph, kerned, plus the total width."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        s, start, out = size / self.upem, x, []
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
            self.glyphs[self.tt.getGlyphName(info.codepoint)].draw(
                TransformPen(pen, (s, 0, 0, -s, x + pos.x_offset * s, y - pos.y_offset * s)))
            out.append(pen.getCommands())
            x += pos.x_advance * s
        assert x - start <= max_w, f"{text!r} is {x - start:.0f}px wide, only {max_w}px available"
        return out, x - start

    def text(self, text, size, x, y, fill, max_w=W):
        paths, _ = self.glyph_paths(text, size, x, y, max_w)
        return f'<path fill="{fill}" d="{"".join(paths)}"/>'

    def width(self, text, size):
        return self.glyph_paths(text, size, 0, 0)[1]


def svg(name, h, label, body, css="", w=W):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w:g}" height="{h:g}" role="img" aria-label="{label}">'
        f"<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>\n",
        encoding="utf-8", newline="\n")


def banner(display, body):
    letters, _ = display.glyph_paths("@Sapfire151", 117, 54, 158, W - 108)
    name = "".join(f'<path class="l" style="animation-delay:{i * 45}ms" d="{d}"/>' for i, d in enumerate(letters))
    svg("banner.svg", 440, "@Sapfire151, student developer and frontend designer", f"""
<defs><radialGradient id="g" cx="0" cy="0" r="1.414"><stop stop-color="#000"/><stop offset=".5" stop-color="#3433cd"/><stop offset=".7" stop-color="#1f84d1"/><stop offset=".8" stop-color="#15add4"/><stop offset="1" stop-color="#00ffd9"/></radialGradient></defs>
<rect width="{W}" height="440" rx="36" fill="url(#g)"/>
<g fill="#fff">{name}</g>
{body.text("Student developer", 38, 58, 338, "#fff", 460)}{body.text("and frontend designer", 38, 58, 384, "#fff", 460)}
<g transform="translate(500 62)" fill="none" stroke="#fff" stroke-width="29" stroke-linecap="round">
<g class="e"><path d="M170 165L175 213M244 147L250 206"/></g><path class="s" pathLength="1" d="{SMILE}"/></g>""", f"""
.l{{animation:rise .7s {SPRING} backwards}}
.s{{stroke-dasharray:1 2;animation:draw .9s .55s cubic-bezier(.65,0,.35,1) backwards}}
.e{{transform-origin:210px 182px;animation:blink 5.5s 2s infinite}}
@keyframes rise{{from{{opacity:0;transform:translateY(50px)}}}}
@keyframes draw{{from{{stroke-dashoffset:1.1;opacity:0}}1%{{opacity:1}}}}
@keyframes blink{{0%,4%,100%{{transform:none}}2%{{transform:scaleY(.08)}}}}""")


def cards(display, body, bold):
    for slug, title, lines, language, note in PROJECTS:
        for theme, t in THEMES.items():
            right = W - 48 - bold.width(language, 26)
            tags = bold.text(language, 26, right, 78, t["ink"])
            if note:
                tags += body.text(note, 26, right - 24 - body.width(note, 26), 78, t["muted"])
            svg(f"{slug}-{theme}.svg", 208, f"{title}: {' '.join(lines)}", f"""
<rect width="{W}" height="208" rx="36" fill="{t['card']}"/>{display.text(title, 44, 46, 80, t['ink'], 500)}{tags}
{"".join(body.text(line, 30, 48, 128 + i * 40, t['ink'], W - 96) for i, line in enumerate(lines))}""")


def stack(display, per_row=4):
    size, tile_h, gap = 29, 70, 12
    rows = [STACK[i:i + per_row] for i in range(0, len(STACK), per_row)]
    for theme, t in THEMES.items():
        out, n = "", 0
        for r, row in enumerate(rows):
            widths = [display.width(name, size) for name, *_ in row]
            pad = (W - gap * (len(row) - 1) - sum(widths)) / len(row) / 2  # stretch tiles so every row fills the width
            assert pad >= 16, f"stack row {r + 1} is too full"
            x, y = 0, r * (tile_h + gap)
            for (name, bg, fg), w in zip(row, widths):
                out += (f'<g class="t" style="animation-delay:{n * 40}ms"><rect x="{x + 1:.1f}" y="{y + 1}" width="{w + 2 * pad - 2:.1f}" height="{tile_h - 2}" rx="20" '
                        f'fill="{t.get(bg, bg)}" stroke="{t["edge"]}" stroke-width="2"/>{display.text(name, size, x + pad, y + 45.5, t.get(fg, fg))}</g>')
                x, n = x + w + 2 * pad + gap, n + 1
        svg(f"stack-{theme}.svg", len(rows) * (tile_h + gap) - gap, "Tech stack: " + ", ".join(n for n, *_ in STACK), out, f"""
.t{{transform-box:fill-box;transform-origin:center;animation:pop .5s {SPRING} backwards}}@keyframes pop{{from{{opacity:0;transform:scale(.7)}}}}""")


if __name__ == "__main__":
    fonts = Path(sys.argv[1])
    display, body, bold = (Font(fonts / f"{n}.woff2") for n in ("unbounded-700", "instrument-sans-400", "instrument-sans-700"))
    banner(display, body)
    cards(display, body, bold)
    stack(display)
