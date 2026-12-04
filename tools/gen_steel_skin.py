"""Generates Popamp Steel: SVG pictures, pixel fonts and skin.toml, a skin for Popamp 1.4.0.

Every window but the equalizer wears one shared navy title bar ([bars.title]) and
only its name differs (the equalizer keeps its tab, as in the original); the shaded windows share one shade bar. The controls are drawn once
each, in controls/, at the size the main window's bar view needs, and every
window and view takes them from there.

Usage: python3 -I -B tools/gen_steel_skin.py .
Needs python3-fonttools and fonts-dejavu-core.
The layout and colours follow the silver-and-navy "modern" players of the
2000s; the artwork, fonts and name are Popamp's own. The window names are
DejaVu Sans Condensed Bold outlines; display texts are own pixel fonts.
"""
import colorsys
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pixelfont as pf  # noqa: E402
import skinsvg  # noqa: E402
from skinsvg import Outlines, Svg, Toml, look2, look4, part, rrect  # noqa: E402

skinsvg.OUT = sys.argv[1]
BOLD = Outlines("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf")
T = Toml()

# --- colour sets ---------------------------------------------------------------------------------
# The silver body stays; a set changes the navy: the displays, the lamps, the
# playlist's title bar and its list. Those are the colours about the navy's
# hue that are more saturated than the silver, which is tinted a little too.
NAVY_HUE, NAVY_SATURATION = (205, 235), 0.28
FIRST_SET = "Navy"
# (name, how far its hue is turned from the navy's, its saturation as a
# share of the navy's); Graphite keeps a trace of blue, as the silver does
OTHER_SETS = (("Emerald", -80, 1), ("Ruby", 130, 1), ("Graphite", 0, 0.15))


def hls(color):
    return colorsys.rgb_to_hls(*(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def navy_name(color):
    h, _, s = hls(color)
    return f"navy-{color[1:]}" if NAVY_HUE[0] <= h * 360 <= NAVY_HUE[1] and s >= NAVY_SATURATION else None


def recoloured(color, degrees, saturation):
    h, l, s = hls(color)
    rgb = colorsys.hls_to_rgb((h + degrees / 360) % 1, l, s * saturation)
    return "#%02x%02x%02x" % tuple(round(c * 255) for c in rgb)


def colour_sets():
    """The [colors] tables, once every picture is drawn and every navy colour named."""
    navy = dict(sorted(skinsvg.NAMED.items(), key=lambda kv: hls(kv[1])[1]))
    t = Toml()
    t.table(f"[colors.{FIRST_SET}]", **navy)
    for name, degrees, saturation in OTHER_SETS:
        t.table(f"[colors.{name}]", **{k: recoloured(c, degrees, saturation) for k, c in navy.items()})
    return t.lines


def named(color):
    """A colour for skin.toml: its name if a colour set can change it."""
    return skinsvg.named(color) or color


skinsvg.class_of = navy_name

# --- palette -------------------------------------------------------------------
OUTLINE = "#000000"
LCD_BG = "#284a89"
LCD_DOT = "#002263"
LCD_EDGE = "#141822"
LCD_TEXT = "#ffffff"
LCD_DIM = "#6981ad"
INK = "#000000"
LINK = "#406aba"
# Rows of a title bar from its top, without the grip grooves.
TITLE_ROWS = ("#0b1427", "#9ba3b5", "#b3b9c9", "#6b768e", "#596580", "#414f6e", "#364565", "#283859", "#1b2c4c",
              "#172647", "#16264b", "#16274d", "#16284e", "#1c2c51", "#233458", "#354566", "#354566", "#0d1119")
# The silver under the main window's seek bar, from y = 80 down.
LOW_ROWS = ("#bec4cf", "#979eab", "#a8afbb", "#bbc0cb", "#c9cdd7", "#ccd0d9", "#d0d3db", "#ced1da", "#cbcfd8",
            "#c4c9d3", "#b9bfcb", "#b1b8c4", "#a3aab8", "#9198a6", "#838a98", "#808796", "#808896", "#808896",
            "#7e8694", "#777e8d", "#727b8a", "#707988", "#6c7482", "#666e7c", "#666e7c", "#636b79", "#5d6572",
            "#5d6572", "#59616e", "#575f6c", "#5b6370", "#626a78", "#6d7483", "#7c8392", "#636b79")
# The lighter panel at the main window's lower right, from y = 86 down.
POD_ROWS = ("#ffffff", "#ececef", "#efeff2", "#f2f2f5", "#f2f2f5", "#efeff2", "#e8e9ed", "#e2e3e9", "#dbdde4",
            "#d7d9e0", "#d2d6de", "#d4d6de", "#d5d7df", "#d5d8e0", "#d2d6de", "#d1d4dc", "#cfd2db", "#c9cdd7",
            "#c4c9d3", "#c1c6d1", "#bec4cf", "#bac0cc", "#b9bfcb", "#c3c8d3", "#d2d5dd", "#e2e3e9", "#f4f4f6",
            "#f3f3f6", "#9ea5b2")
FACE = ("#ffffff", "#f4f5f8", "#d3d7df", "#9aa1ae")
FACE_DOWN = ("#9aa1ae", "#c3c8d1", "#e6e8ed", "#f4f5f8")
RING = "#3b414c"


# --- drawing helpers ----------------------------------------------------------------
def bands(svg, x, y, w, colors):
    """One-pixel rows of `colors` from y down."""
    for i, c in enumerate(colors):
        svg.add(f'<rect x="{x}" y="{y + i}" width="{w}" height="1" fill="{c}"/>')


def columns(svg, x, y, h, colors):
    for i, c in enumerate(colors):
        svg.add(f'<rect x="{x + i}" y="{y}" width="1" height="{h}" fill="{c}"/>')


def clip(svg, d):
    svg.n += 1
    svg.defs.append(f'<clipPath id="c{svg.n}"><path d="{d}"/></clipPath>')
    return f'clip-path="url(#c{svg.n})"'


def dots(svg, ox=0, oy=0):
    """The display's dot grid: a dark dot every second pixel both ways."""
    svg.n += 1
    svg.defs.append(f'<pattern id="p{svg.n}" x="{ox}" y="{oy}" width="2" height="2" patternUnits="userSpaceOnUse">'
                    f'<rect width="1" height="1" fill="{LCD_DOT}"/></pattern>')
    return f"url(#p{svg.n})"


def lcd(svg, d, ox=0, oy=0):
    """A dotted blue display inside the outline `d`, lit from its edges."""
    svg.add(f'<path d="{d}" fill="none" stroke="{LCD_EDGE}" stroke-width="2"/>')
    svg.add(f'<path d="{d}" fill="{LCD_BG}"/>')
    svg.add(f'<path d="{d}" fill="{dots(svg, ox, oy)}"/>')
    inside = clip(svg, d)
    svg.add(f"<g {inside}>")
    for width, color, opacity in ((16, "#7d95c8", 0.18), (10, "#7d95c8", 0.25), (6, "#8aa0cc", 0.45),
                                  (4, "#8095c0", 0.7), (2, "#c6d4f0", 0.9)):
        svg.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" opacity="{opacity}"/>')
    svg.add("</g>")


def grip(svg, x0, x1, y):
    """A grip groove across a title bar, five pixels high."""
    svg.add(rrect(x0, y, x1 - x0, 5, 2.5, OUTLINE))
    svg.add(rrect(x0 + 1, y + 1, x1 - x0 - 2, 3, 1.5, svg.grad(("#f6f6f8", "#9ca3b0", "#c2c7d2"))))


def title_text(svg, text, cx, base, size):
    """Embossed silver capitals, baseline at `base`."""
    svg.add(BOLD.label(text, cx + 1, base + 1, size, OUTLINE))
    svg.add(BOLD.label(text, cx, base, size, svg.grad(("#ffffff", "#e4e6ec", "#9ca3b0", "#c9cdd6"))))


def disc(svg, cx, cy, rx, ry, face, ring=RING):
    """A domed button face in a dark ring with a soft shadow round it."""
    svg.add(f'<ellipse cx="{cx}" cy="{cy + 0.5}" rx="{rx + 1.8}" ry="{ry + 1.8}" fill="#5c6472" opacity="0.3"/>')
    svg.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx + 0.5}" ry="{ry + 0.5}" fill="{svg.grad(face)}" stroke="{ring}" '
            f'stroke-width="1.3"/>')
    svg.add(f'<ellipse cx="{cx}" cy="{cy - ry * 0.35}" rx="{rx * 0.62}" ry="{ry * 0.4}" fill="#ffffff" opacity="0.55"/>')


# --- icons, drawn round (cx, cy) --------------------------------------------------------
def tri(cx, cy, s, left=False):
    k = -1 if left else 1
    return f"M{cx - k * s * 0.45} {cy - s * 0.55} L{cx + k * s * 0.55} {cy} L{cx - k * s * 0.45} {cy + s * 0.55} Z"


ICONS = {
    "prev": lambda c, d, s: f'<path d="{tri(c - s * .28, d, s * .6, True)} {tri(c + s * .28, d, s * .6, True)}" fill="{INK}"/>',
    "play": lambda c, d, s: f'<path d="{tri(c + s * .08, d, s)}" fill="{INK}"/>',
    "pause": lambda c, d, s: f'<path d="M{c - s * .4} {d - s * .5} h{s * .28} v{s} h{-s * .28} Z '
                             f'M{c + s * .12} {d - s * .5} h{s * .28} v{s} h{-s * .28} Z" fill="{INK}"/>',
    "stop": lambda c, d, s: f'<rect x="{c - s * .42}" y="{d - s * .42}" width="{s * .84}" height="{s * .84}" fill="{INK}"/>',
    "next": lambda c, d, s: f'<path d="{tri(c - s * .28, d, s * .6)} {tri(c + s * .28, d, s * .6)}" fill="{INK}"/>',
    "eject": lambda c, d, s: f'<path d="M{c - s * .45} {d + s * .05} L{c} {d - s * .45} L{c + s * .45} {d + s * .05} Z '
                             f'M{c - s * .45} {d + s * .22} h{s * .9} v{s * .2} h{-s * .9} Z" fill="{INK}"/>',
}


# --- faces -------------------------------------------------------------------------------------
# Each draws one state of a control at (ox, oy) in the picture `svg`.
def round_face(svg, ox, oy, d, icon, s, down):
    """A round transport button d x d: a domed face and its icon."""
    c, r = d / 2, d / 2 - 2.5
    svg.add(f'<g transform="translate({ox},{oy})">')
    disc(svg, c, c, r, r, FACE_DOWN if down else FACE)
    svg.add(ICONS[icon](c + (0.5 if down else 0), c + (0.5 if down else 0), s))
    svg.add("</g>")


def box_button(name, glyph, w=8, h=8, faces=("#f1f1f5", "#b5bbc5"), border=OUTLINE):
    """Small square title bar buttons, normal and pressed."""
    svg = Svg(2 * w, h)
    for i, face in enumerate((faces, faces[::-1])):
        svg.add(f'<g transform="translate({i * w},0)">')
        svg.add(f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" fill="{svg.grad(face)}" stroke="{border}"/>')
        svg.add(glyph)
        svg.add("</g>")
    svg.save(name)


def pill_face(svg, ox, oy, w, h, text, face, text_color, down, border=OUTLINE):
    """A rounded caption button."""
    svg.add(f'<g transform="translate({ox},{oy})">')
    svg.add(rrect(0.5, 0.5, w - 1, h - 1, (h - 1) / 2, svg.grad(face[::-1] if down else face), border))
    svg.add(rrect(2, 1.5, w - 4, h / 2 - 1.5, h / 4, "#ffffff", extra=' opacity="0.25"'))
    svg.add(pf.svg_text(pf.DISPLAY, text, w / 2 + (0.5 if down else 0), (h - 6) // 2 + (1 if down else 0), text_color,
                        anchor="middle"))
    svg.add("</g>")


def pill_states(svg, ox, oy, w, h, text, faces, text_colors, on_faces=None, states=4, border=OUTLINE):
    """normal, pressed, on, on_pressed side by side, 2 apart."""
    for i in range(states):
        on, down = i >= 2, i in (1, 3)
        pill_face(svg, ox + i * (w + 2), oy, w, h, text, on_faces if on else faces, text_colors[1 if on else 0], down, border)


def thumb_face(svg, ox, oy, w, h, face):
    svg.add(rrect(ox + 0.75, oy + 0.75, w - 1.5, h - 1.5, min(w, h) / 2 - 0.75, svg.grad(face), OUTLINE, 1.5))


def thumb_pair(svg, ox, oy, w, h):
    for i, face in enumerate((FACE, FACE_DOWN)):
        thumb_face(svg, ox + i * (w + 2), oy, w, h, face)


def knob_face(svg, ox, oy, w, h, face):
    svg.add(f'<ellipse cx="{ox + w / 2}" cy="{oy + h / 2}" rx="{w / 2 - 0.75}" ry="{h / 2 - 0.75}" fill="{svg.grad(face)}" '
            f'stroke="{OUTLINE}" stroke-width="1.5"/>')
    svg.add(f'<ellipse cx="{ox + w / 2 - 1}" cy="{oy + h / 2 - 1.5}" rx="2.5" ry="1.8" fill="#ffffff" opacity="0.8"/>')


def lamp_states(s, ox, oy, w, icon):
    """A round button with a blue lamp to its right, w x 22: four states, 2 apart."""
    for i in range(4):
        on, down = i >= 2, i in (1, 3)
        s.add(f'<g transform="translate({ox + i * (w + 2)},{oy})">')
        disc(s, 10.5, 11, 8, 8, FACE_DOWN if down else FACE)
        if icon == "shuffle":
            dx = 0.5 if down else 0
            for digit, x, y in (("1", 5, 8), ("2", 8.5, 11), ("3", 12.5, 8)):
                s.add(pf.svg_text(pf.DISPLAY, digit, x + dx, y, INK))
            s.add(f'<path d="M{6 + dx} 6.5 Q10.5 3.5 {14.5 + dx} 6" stroke="#000000" fill="none"/>'
                  f'<path d="M{13 + dx} 4.5 L{15.5 + dx} 6 L{13.5 + dx} 7.5" stroke="#000000" stroke-width="0.8" fill="none"/>')
        else:
            s.add('<path d="M14 9.5 A4 4 0 1 0 12 15" stroke="#000000" stroke-width="1.3" fill="none"/>'
                  '<path d="M10 13 L12.5 15.5 L10 17.5" stroke="#000000" stroke-width="1.2" fill="none"/>')
        lx = w - 6
        if on:
            s.add(f'<circle cx="{lx}" cy="11" r="5" fill="#6e9cf5" opacity="0.35"/>')
            s.add(f'<circle cx="{lx}" cy="11" r="3.2" fill="{s.grad(("#b0d6ff", "#4573d6", "#3753d2"))}"/>')
            s.add(f'<circle cx="{lx - 0.8}" cy="10" r="1.1" fill="#ffffff" opacity="0.9"/>')
        else:
            s.add(f'<circle cx="{lx}" cy="11" r="3.2" fill="{s.grad(("#c7cfe0", "#8c99b5"))}" stroke="#7d879c" '
                  f'stroke-width="0.6"/>')
        s.add("</g>")


def slider_groove(svg, x, y, w):
    """A slider's thin groove across `w`, for an 8 high thumb at `y`."""
    svg.add(rrect(x, y + 2, w, 4, 2, "#3c424e"))
    svg.add(rrect(x + 1, y + 4, w - 2, 2, 1, "#aab1be"))


GLYPH_MENU = f'<path d="M2 2h4v1h-4z M2 4h4v1h-4z M2 6h4v1h-4z" fill="{INK}"/>'
GLYPH_MIN = f'<rect x="2" y="4" width="4" height="2" fill="{INK}"/>'
GLYPH_SHADE = f'<rect x="2" y="2" width="4" height="2" fill="{INK}"/><rect x="2" y="5" width="4" height="1" fill="{INK}"/>'
GLYPH_CLOSE = f'<path d="M2 2 L6 6 M6 2 L2 6" stroke="{INK}" stroke-width="1.2"/>'
GLYPH_MAX = f'<path d="M2 2h4v2h-4z M2 4h1v1h-1z M5 4h1v1h-1z M2 5h4v1h-4z" fill="{INK}"/>'


# --- the controls -------------------------------------------------------------------------------
# Each control is drawn once, in controls/, with all its states, at the size the bar view needs (even heights in
# a 26 high bar), and every window and view takes it from there.
TRANSPORT_D = 22
# name, icon size, actions, menu, tip
TRANSPORT = (
    ("prev", 6, {"click": "previous", "shift": "back5s", "ctrl": "start-of-list"}, "previous", "Previous"),
    ("play", 7, {"click": "play", "shift": "open-file", "ctrl": "open-url"}, "play", "Play"),
    ("pause", 6, {"click": "pause"}, "pause", "Pause"),
    ("stop", 5.5, {"click": "stop", "shift": "stop-fadeout", "ctrl": "stop-after-current"}, "stop", "Stop"),
    ("next", 6, {"click": "next", "shift": "fwd5s", "ctrl": "end-of-list"}, "next", "Next"),
    ("eject", 6.5, {"click": "open-file", "shift": "open-folder", "ctrl": "open-url"}, "eject", "Open"),
)
# Rows of controls/transport.svg: normal, pressed, and the disc the mouse hits.
TRANSPORT_ROWS = {"normal": 0, "pressed": TRANSPORT_D + 2, "hit": 2 * (TRANSPORT_D + 2)}
# The toggles, one row each in controls/toggles.svg: name, width, height, flag, command, menu, tip.
TOGGLES = (("shuffle", 33, 22, "shuffle", "toggle-shuffle", "shuffle", "Toggle Shuffle"),
           ("repeat", 30, 22, "repeat", "toggle-repeat", "repeat", "Toggle Repeat"),
           ("eq", 15, 12, "eq-window", "toggle-eq-window", None, "Toggle Equalizer"),
           ("pl", 15, 12, "playlist-window", "toggle-playlist-window", None, "Toggle Playlist Editor"))
VOLUME_W, VOLUME_H, VOLUME_FRAMES = 66, 8, 28
VOL_THUMB = (13, 8)
VOL_THUMB_Y = VOLUME_H * VOLUME_FRAMES + 2
BALANCE_W = 39
SEEK_THUMB = (28, 9)
EQ_KNOB = (11, 10)
# The equalizer's buttons, one row each in controls/eq-buttons.svg: name, width, how many states.
EQ_BUTTONS = (("on", 25, 4), ("auto", 34, 4), ("presets", 44, 2))
EQ_BUTTON_H = 13


def toggle_rows():
    """Each toggle's row in controls/toggles.svg."""
    rows, y = {}, 0
    for name, w, h, *_ in TOGGLES:
        rows[name] = (y, w, h)
        y += h + 2
    return rows, y - 2


def states(file, x, y, w, h, keys):
    return {key: part(file, x + k * (w + 2), y, w, h) for k, key in enumerate(keys)}


def look_pair(file, x, y, w, h):
    return states(file, x, y, w, h, ("normal", "pressed"))


def look_four(file, x, y, w, h):
    return states(file, x, y, w, h, ("normal", "pressed", "on", "on_pressed"))


def controls_art():
    d = TRANSPORT_D
    s = Svg(len(TRANSPORT) * (d + 2) - 2, 3 * (d + 2) - 2)
    for i, (name, size, *_) in enumerate(TRANSPORT):
        x = i * (d + 2)
        round_face(s, x, TRANSPORT_ROWS["normal"], d, name, size, False)
        round_face(s, x, TRANSPORT_ROWS["pressed"], d, name, size, True)
        s.add(f'<circle cx="{x + d / 2}" cy="{TRANSPORT_ROWS["hit"] + d / 2}" r="{d / 2 - 1.5}" fill="#000000"/>')
    s.save("controls/transport.svg")

    rows, height = toggle_rows()
    s = Svg(4 * (33 + 2) - 2, height)
    blue = ("#ffffff", "#eef0f4", "#c9ced8")
    lit = ("#e6efff", "#c4d6f7", "#93acdc")
    for name, w, h, *_ in TOGGLES:
        y = rows[name][0]
        if h == 22:
            lamp_states(s, 0, y, w, name)
        else:
            pill_states(s, 0, y, w, h, name.upper(), blue, (LINK, LINK), lit, border=RING)
    s.save("controls/toggles.svg")

    s = Svg(VOLUME_W, VOL_THUMB_Y + VOL_THUMB[1])
    fill = s.grad(("#2a416f", "#aac4f5", "#5681d4"))
    for k in range(VOLUME_FRAMES):
        y = k * VOLUME_H
        s.add(rrect(0, y + 2, VOLUME_W, 4, 2, "#3c424e"))
        s.add(rrect(1, y + 4, VOLUME_W - 2, 2, 1, "#aab1be"))
        f = 6.5 + (VOLUME_W - 13) * k / (VOLUME_FRAMES - 1)
        s.add(f'<rect x="0" y="{y + 2}" width="{f:.2f}" height="4" rx="2" fill="{fill}"/>')
    thumb_pair(s, 0, VOL_THUMB_Y, *VOL_THUMB)
    s.save("controls/volume.svg")

    s = Svg(BALANCE_W, VOLUME_H + 2 + VOL_THUMB[1])
    s.add(rrect(0, 2, BALANCE_W, 4, 2, "#000000"))
    s.add(rrect(1, 4, BALANCE_W - 2, 2, 1, "#aab1be"))
    thumb_pair(s, 0, VOLUME_H + 2, *VOL_THUMB)
    s.save("controls/balance.svg")

    w, h = SEEK_THUMB
    s = Svg(2 * w + 2, h)
    thumb_pair(s, 0, 0, w, h)
    s.save("controls/position.svg")

    w, h = EQ_KNOB
    s = Svg(2 * w + 2, h)
    for i, face in enumerate((FACE, FACE_DOWN)):
        knob_face(s, i * (w + 2), 0, w, h, face)
    s.save("controls/eq-slider.svg")

    s = Svg(4 * (34 + 2) - 2, len(EQ_BUTTONS) * (EQ_BUTTON_H + 2) - 2)
    navy = ("#5b74a6", "#3d5588", "#284173")
    bright = ("#7d9ad4", "#4f6fb6", "#2f4f96")
    for row, (name, w, n) in enumerate(EQ_BUTTONS):
        y = row * (EQ_BUTTON_H + 2)
        if n == 4:
            pill_states(s, 0, y, w, EQ_BUTTON_H, name.upper(), navy, ("#c5cede", "#ffffff"), bright)
        else:
            pill_states(s, 0, y, w, EQ_BUTTON_H, name.upper(), ("#ffffff", "#f2f2f5", "#d3d6de"), (INK, INK), states=2)
    s.save("controls/eq-buttons.svg")


def eq_button_look(row):
    _, w, n = EQ_BUTTONS[row]
    keys = ("normal", "pressed", "on", "on_pressed")[:n]
    return states("controls/eq-buttons.svg", 0, row * (EQ_BUTTON_H + 2), w, EQ_BUTTON_H, keys)


def transport_buttons(mode, place, play_cmd="play", play_tip="Play"):
    """The transport, each button at place(index, name) = {"rect": ...} or {"edges": ...}."""
    d = TRANSPORT_D
    for i, (name, _, act, menu, tip) in enumerate(TRANSPORT):
        x = i * (d + 2)
        look = {key: part("controls/transport.svg", x, y, d, d) for key, y in TRANSPORT_ROWS.items()}
        if act["click"] == "play":
            act, tip = dict(act, click=play_cmd), play_tip
        T.el(mode, type="button", **place(i, name), normal=look["normal"], pressed=look["pressed"], hit=look["hit"], **act,
             menu=menu, tip=tip)


def toggle(mode, name, place):
    rows, _ = toggle_rows()
    y, w, h = rows[name]
    _, _, _, flag, cmd, menu, tip = next(t for t in TOGGLES if t[0] == name)
    more = {"menu": menu} if menu else {}
    T.el(mode, type="toggle", **place(w, h), **look_four("controls/toggles.svg", 0, y, w, h), flag=flag, click=cmd, **more,
         tip=tip)


def volume_slider(mode, place, drop=0):
    """The volume; its thumb `drop` pixels below the track's middle (up to 2: the sheet's empty rows above the
    thumb), so that on a dark bar it sits on the groove's lit half."""
    w, h = VOL_THUMB
    T.el(mode, type="slider", **place, value="volume",
         track={"file": "controls/volume.svg", "first": [0, 0, VOLUME_W, VOLUME_H], "step": [0, VOLUME_H],
                "count": VOLUME_FRAMES},
         thumb=look_pair("controls/volume.svg", 0, VOL_THUMB_Y - drop, w, h + drop), thumb_len=w, reset=200,
         wheel_step=8, cursor="volbal", tip="Volume")


def balance_slider(mode, x, y, drop=0):
    """The balance; its thumb `drop` pixels below the track's middle, as the volume's."""
    T.el(mode, type="image", rect=[x, y, BALANCE_W, VOLUME_H], normal=part("controls/balance.svg", 0, 0, BALANCE_W, VOLUME_H))
    T.el(mode, type="slider", rect=[x, y + drop, BALANCE_W, VOLUME_H], value="balance",
         thumb=look_pair("controls/balance.svg", 0, VOLUME_H + 2, *VOL_THUMB), thumb_len=VOL_THUMB[0], reset=0, detent=16,
         cursor="volbal", tip="Balance")


def seek_slider(mode, place):
    w, h = SEEK_THUMB
    T.el(mode, type="slider", **place, value="position", thumb=look_pair("controls/position.svg", 0, 0, w, h), thumb_len=w,
         live=False, show="seekable", cursor="posbar", menu="seek")


# --- the shared title bar -------------------------------------------------------------------------
# Every window's title bar: the navy rows with a grip groove on each side of the window's embossed name. The
# corners hold the window's buttons on plain navy; the grooves run from the left corner to the name and from the
# name to the right corner, rounded at both ends.
BAR = 18
BAR_LEFT, BAR_RIGHT = 23, 40  # the corners' widths: the grooves start 19 from the left end and stop 36 from the right
NAME_GAP = 7  # between a groove's end and the name
TITLE_SIZE = 13
NAMES = {"main": "POPAMP", "playlist": "PLAYLIST", "library": "MEDIA LIBRARY"}
BAR_ROWS = (OUTLINE,) + TITLE_ROWS[1:]


def bar_piece(name, w, draw=None, shape=None, outline=None):
    """A piece of the title bar `w` wide: the navy rows, cut to `shape`, the window's outline along `outline`."""
    s = Svg(w, BAR)
    if shape:
        s.add(f"<g {clip(s, shape)}>")
    bands(s, 0, 0, w, BAR_ROWS)
    if draw:
        draw(s)
    if shape:
        s.add("</g>")
    if outline:
        s.add(f'<path d="{outline}" fill="none" stroke="{OUTLINE}"/>')
    s.save(f"title/{name}.svg")


def name_width(text, size=TITLE_SIZE):
    return math.ceil(BOLD.text_path(text, size)[1]) + 2


def title_art():
    far = 20
    bar_piece("left", BAR_LEFT, lambda s: grip(s, 19, BAR_LEFT + far, 6),
              f"M0 {BAR} V4 A4 4 0 0 1 4 0 H{BAR_LEFT} V{BAR} Z", f"M0.5 {BAR} V4.5 A4 4 0 0 1 4.5 0.5 H{BAR_LEFT}")
    w = BAR_RIGHT
    bar_piece("right", w, lambda s: grip(s, -far, 4, 6),
              f"M0 0 H{w - 4} A4 4 0 0 1 {w} 4 V{BAR} H0 Z", f"M0 0.5 H{w - 4.5} A4 4 0 0 1 {w - 0.5} 4.5 V{BAR}")
    bar_piece("fill", 8, lambda s: grip(s, -far, 8 + far, 6))
    bar_piece("plain", 8)
    bar_piece("title-left", NAME_GAP + 4, lambda s: grip(s, -far, 4, 6))
    bar_piece("title-right", NAME_GAP + 4, lambda s: grip(s, NAME_GAP, NAME_GAP + far, 6))
    for key, text in NAMES.items():
        w = name_width(text)
        s = Svg(w, BAR)
        title_text(s, text, w / 2 - 0.5, 13, TITLE_SIZE)
        s.save(f"title/name-{key}.svg")
    for name, glyph in (("menu", GLYPH_MENU), ("min", GLYPH_MIN), ("shade", GLYPH_SHADE), ("close", GLYPH_CLOSE),
                        ("max", GLYPH_MAX)):
        box_button(f"title/{name}.svg", glyph)


def title_bar_toml():
    piece = lambda name, w: {"normal": part(f"title/{name}.svg", 0, 0, w, BAR)}  # noqa: E731
    T.table("[bars.title]", height=BAR, left=piece("left", BAR_LEFT), left_fill=piece("fill", 8),
            title_left=piece("title-left", NAME_GAP + 4), title_back=piece("plain", 8),
            title_right=piece("title-right", NAME_GAP + 4), right_fill=piece("fill", 8), right=piece("right", BAR_RIGHT))


def window_head(comment, **kv):
    T.lines.append(f"\n# --- {comment} ---")
    T.table("[[window]]", **kv)


def normal_view(size, name_key=None, **kv):
    """`[window.normal]` with the shared title bar and the window's name on it."""
    head = dict(size=size, **kv, title_bar="title")
    if name_key:
        head["title_letters"] = {"normal": f"title/name-{name_key}.svg"}
    T.table("[window.normal]", **head)


def small(name):
    return look2(f"title/{name}.svg", 8, 8)


# The buttons' distances from the bar's right end, and the menu's from its left end.
CLOSE_AT, SECOND_AT, THIRD_AT, MENU_AT = 2, 12, 22, 7


def bar_buttons(buttons, shaded=True, titled=True):
    """The window's buttons on its title bar, and a pixel higher on its 14 high shade bar if it has one:
    (corner, distance, picture, what it does) each. A window without a title bar (`titled` false) has them
    on its shade bar only."""
    if not titled:
        views = (({}, 3),)
    else:
        views = (({"hide": "shaded"}, 5), ({"show": "shaded"}, 3)) if shaded else (({}, 5),)
    for view, y in views:
        for corner, at, name, kv in buttons:
            T.table("[[window.bar_button]]", type="button", corner=corner, rect=[at, y, 8, 8], **small(name), **kv, **view)


def close_button(cmd, cursor="close"):
    return ("right", CLOSE_AT, "close", {"click": cmd, "cursor": cursor, "tip": "Close"})


def shade_button(cmd, cursor=None):
    kv = {"cursor": cursor} if cursor else {}
    return ("right", SECOND_AT, "shade", {"click": cmd, **kv, "tip": "Toggle Windowshade Mode"})


# --- the shade bars ---------------------------------------------------------------------------------
# Every shaded window is a 14 high navy strip, rounded at both ends. A groove or a display can be set into it, each
# from three pieces.
SHADE_H = 14
SHADE_ROWS = (OUTLINE,) + TITLE_ROWS[1:4] + TITLE_ROWS[-10:-1] + (OUTLINE,)
FAR = 40  # how far a shape runs past a piece's edge where it goes on


def shade_piece(name, w, draw=None, corner=None):
    s = Svg(w, SHADE_H)
    h = SHADE_H
    shape = {"left": f"M{w} 0 H3 A3 3 0 0 0 0 3 V{h - 3} A3 3 0 0 0 3 {h} H{w} Z",
             "right": f"M0 0 H{w - 3} A3 3 0 0 1 {w} 3 V{h - 3} A3 3 0 0 1 {w - 3} {h} H0 Z"}.get(corner)
    if shape:
        s.add(f"<g {clip(s, shape)}>")
    bands(s, 0, 0, w, SHADE_ROWS)
    if shape:
        s.add("</g>")
        edge = {"left": f"M{w} 0.5 H3.5 A3 3 0 0 0 0.5 3.5 V{h - 3.5} A3 3 0 0 0 3.5 {h - 0.5} H{w}",
                "right": f"M0 0.5 H{w - 3.5} A3 3 0 0 1 {w - 0.5} 3.5 V{h - 3.5} A3 3 0 0 1 {w - 3.5} {h - 0.5} H0"}[corner]
        s.add(f'<path d="{edge}" fill="none" stroke="{OUTLINE}"/>')
    if draw:
        draw(s)
    s.save(f"shade/{name}.svg")


def shade_lcd_piece(name, w, x0, x1, ox):
    """A slice of a shade bar's display, from x0 to x1, its dots `ox` from the slice's left."""
    shade_piece(name, w, lambda s: lcd(s, f"M{x0} 2.5 H{x1} V11.5 H{x0} Z", ox))


def shade_art():
    shade_piece("left", 4, corner="left")
    shade_piece("fill", 8)
    shade_piece("right", 4, corner="right")
    shade_piece("grip-left", 6, lambda s: grip(s, 0, FAR, 5))
    shade_piece("grip-mid", 8, lambda s: grip(s, -FAR, 8 + FAR, 5))
    shade_piece("grip-right", 6, lambda s: grip(s, -FAR, 6, 5))
    shade_lcd_piece("lcd-left", 7, 1, 7 + FAR, 1)
    shade_lcd_piece("lcd-mid", 8, -FAR, 8 + FAR, 0)
    shade_lcd_piece("lcd-right", 7, -FAR, 6, 0)
    s = Svg(38, 8)
    for i, icon in enumerate(("prev", "play", "pause", "stop", "next")):
        s.add(ICONS[icon](4 + i * 7.5, 4, 5).replace(INK, "#d6dbe6"))
    s.save("shade/transport.svg")
    w = name_width("EQ", 10)
    s = Svg(w, SHADE_H)
    title_text(s, "EQ", w / 2 - 0.5, 11, 10)
    s.save("shade/name-eq.svg")


def shade_bar_toml(key, double, cursor):
    piece = lambda name, w: {"normal": part(f"shade/{name}.svg", 0, 0, w, SHADE_H)}  # noqa: E731
    fill = piece("fill", 8)
    T.table(f"[shade_bars.{key}]", height=SHADE_H, left=piece("left", 4), left_buttons=fill, fill=fill, right_buttons=fill,
            right=piece("right", 4))
    T.el(f"[[shade_bars.{key}.element]]", type="drag", edges=[0, 0, "end", SHADE_H], double=double, cursor=cursor)


def inset(edge, by):
    """`edge` (a number or "end-n") moved `by` to the right."""
    return edge + by if isinstance(edge, int) else f"end-{int(edge[4:]) - by}"


def shade_row(key, name, left, right, cap):
    """Three pieces of a shade bar from `left` to `right` (numbers or "end-n"): `name`-left and -right `cap` wide,
    `name`-mid tiled between."""
    head = f"[[shade_bars.{key}.element]]"
    T.el(head, type="image", edges=[left, 0, inset(left, cap), SHADE_H], normal=f"shade/{name}-left.svg")
    T.el(head, type="image", edges=[inset(left, cap), 0, inset(right, -cap), SHADE_H], normal=f"shade/{name}-mid.svg",
         fill="tile")
    T.el(head, type="image", edges=[inset(right, -cap), 0, right, SHADE_H], normal=f"shade/{name}-right.svg")


def main_shade():
    key, head = "main", "[[shade_bars.main.element]]"
    shade_bar_toml(key, "toggle-windowshade", "wsnormal")
    shade_row(key, "grip", 19, 66, 6)
    shade_row(key, "lcd", 69, 201, 7)
    T.el(head, type="text", rect=[73, 4, 124, 7], text="title")
    T.el(head, type="image", rect=[202, 3, 38, 8], normal="shade/transport.svg")
    for i, cmd in enumerate(("previous", "play", "pause", "stop", "next")):
        T.el(head, type="button", rect=[203 + i * 7, 3, 7, 8], press=cmd)


def eq_shade():
    """The shaded equalizer: its name, the volume and the balance."""
    key, head = "eq", "[[shade_bars.eq.element]]"
    shade_bar_toml(key, "toggle-eq-shade", "eqtitle")
    T.el(head, type="image", rect=[10, 0, name_width("EQ", 10), SHADE_H], normal="shade/name-eq.svg")
    # On the navy bar only the grooves' lit lower half shows: the thumbs sit on it, in the middle of the bar.
    volume_slider(head, {"rect": [50, 3, VOLUME_W, VOLUME_H]}, drop=1)
    balance_slider(head, 150, 3, drop=1)


def playlist_shade():
    """The shaded playlist: the song and the time on a display as wide as the window."""
    key, head = "playlist", "[[shade_bars.playlist.element]]"
    shade_bar_toml(key, "toggle-pl-shade", "ptbar")
    shade_row(key, "lcd", 7, "end-26", 7)
    T.el(head, type="text", edges=[11, 4, "end-74", 11], text="title")
    T.el(head, type="text", edges=["end-70", 4, "end-30", 11], text="playlist-clock", hide="stopped")


# --- main window ------------------------------------------------------------------------------
W, H = 275, 116
# The display, its edge between the outline and the dots.
MAIN_LCD = ("M5 28 A6 6 0 0 1 11 22 H264 A6 6 0 0 1 270 28 V49 A5 5 0 0 1 265 54 H115 "
            "C109 54 106.5 56.5 105 60.5 L103.8 64 C102.8 67 101 68 98 68 H9 A4 4 0 0 1 5 64 Z")
WINDOW = f"M0 4 A4 4 0 0 1 4 0 H{W - 4} A4 4 0 0 1 {W} 4 V{H - 4} A4 4 0 0 1 {W - 4} {H} H4 A4 4 0 0 1 0 {H - 4} Z"
WINDOW_EDGE = (f"M0.5 4.5 A4 4 0 0 1 4.5 0.5 H{W - 4.5} A4 4 0 0 1 {W - 0.5} 4.5 V{H - 4.5} A4 4 0 0 1 "
               f"{W - 4.5} {H - 0.5} H4.5 A4 4 0 0 1 0.5 {H - 4.5} Z")
# Where the transport buttons' centres are.
TRANSPORT_Y = 95
TRANSPORT_X = (28, 50, 73, 96, 118, 142)


def body_art(path, draw, top=BAR):
    """A 275 x 116 window's body from `top` down, under the title bar by default; `draw` adds to it in window
    coordinates."""
    svg = Svg(W, H - top)
    svg.add(f'<g transform="translate(0,-{top})">')
    svg.add(f"<g {clip(svg, WINDOW)}>")
    draw(svg)
    svg.add("</g>")
    svg.add(f'<path d="{WINDOW_EDGE}" fill="none" stroke="{OUTLINE}"/>')
    svg.add("</g>")
    svg.save(path)


def main_body(svg):
    # Silver round the display, the seek bar and the transport.
    bands(svg, 0, 18, W, ("#d4d7df", "#afb6c2", "#6d7685"))
    svg.add(f'<rect x="0" y="21" width="{W}" height="59" fill="{svg.grad(("#e8e9ee", "#f1f1f4", "#d6d9e0", "#c0c5d0"))}"/>')
    bands(svg, 0, 80, W, LOW_ROWS)
    lcd(svg, MAIN_LCD)
    # Seek groove.
    svg.add(rrect(14, 73, 252, 7, 3, svg.grad(("#7a8290", "#aab0bc", "#000000", "#616976", "#8d93a2", "#cfd2db"))))
    svg.add(f'<rect x="16" y="79" width="248" height="1" fill="#ffffff"/>')
    # The lighter panel under the toggles, its top left corner sloping in.
    pod = "M275 85 H170 Q162 85 160 92 L153 116 H275 Z"
    svg.add(f"<g {clip(svg, pod)}>")
    bands(svg, 150, 85, 125, ("#0f151e",) + POD_ROWS)
    svg.add("</g>")
    svg.add(f'<path d="M275 85.5 H170 Q162.5 85.5 160.5 92 L153.5 116" fill="none" stroke="#0f151e"/>')
    svg.add('<path d="M276 86.5 H170 Q163.5 86.5 161.5 93 L154.5 116" fill="none" stroke="#ffffff" opacity="0.8"/>')
    # The raised oval holding EQ and PL.
    svg.add(rrect(221.5, 57.5, 42, 16, 8, svg.grad(("#ffffff", "#e0e2e7", "#9ea5b2")), "#727b8a"))
    # Edges of the window body.
    columns(svg, 1, 18, H - 19, ("#9ca3b0", "#bbc1cc", "#959daa"))
    columns(svg, W - 4, 18, H - 19, ("#8b93a0", "#b9bfcb", "#dfe0e6"))
    # Display furniture: level ticks, captions.
    for y in (27, 35, 43, 51, 59):
        svg.add(f'<rect x="13" y="{y}" width="3" height="1" fill="{LCD_TEXT}"/>')
    svg.add(pf.svg_text(pf.TINY, "KBPS", 131, 44, LCD_TEXT))
    svg.add(pf.svg_text(pf.TINY, "KHZ", 171, 44, LCD_TEXT))
    # Resize-style grip at the lower right corner.
    for k in range(4):
        svg.add(f'<path d="M{259 + 3 * k} 113 L{271} {101 + 3 * k}" stroke="#4c5361" stroke-width="1.2"/>')


def main_art():
    body_art("main/body.svg", main_body)
    for name, text in (("stereo", "STEREO"), ("mono", "MONO")):
        w = pf.width(pf.TINY, text)
        s = Svg(2 * w, 5)
        for i, color in enumerate((LCD_DIM, LCD_TEXT)):
            s.add(pf.svg_text(pf.TINY, text, i * w, 0, color))
        s.save(f"main/{name}.svg")
    status_art()


def status_art():
    """Playing, paused and stopped, 12 x 9 each: a lamp and the state."""
    s = Svg(36, 9)
    for i, glyph in enumerate((
        "M8 3 h1 v5 h-1 z M9 4 h1 v3 h-1 z M10 5 h1 v1 h-1 z",
        "M8 3 h1 v5 h-1 z M10 3 h1 v5 h-1 z",
        "M8 4 h3 v3 h-3 z",
    )):
        s.add(f'<g transform="translate({i * 12},0)"><rect x="2" y="1" width="3" height="3" fill="{LCD_TEXT}"/>'
              f'<path d="{glyph}" fill="{LCD_TEXT}"/></g>')
    s.save("main/status.svg")


def status_icons(mode, x, y):
    for i, flag in enumerate(("playing", "paused", "stopped")):
        T.el(mode, type="image", rect=[x, y, 12, 9], normal=part("main/status.svg", 12 * i, 0, 12, 9), show=flag)


def main_toml():
    window_head("main window", id="main", placement="free", empty_press="move")
    normal_view([W, H], "main", see_through=True)
    n = "normal"
    T.el(n, type="image", rect=[0, BAR, W, H - BAR], normal="main/body.svg")
    T.el(n, type="drag", rect=[0, 0, W, BAR], double="toggle-windowshade", cursor="titlebar")
    # Display.
    status_icons(n, 22, 26)
    T.el(n, type="clock", rect=[36, 26, 64, 13], hide="stopped")
    T.el(n, type="button", rect=[36, 26, 64, 13], press="toggle-time-mode", menu="time")
    T.el(n, type="vis", rect=[23, 43, 77, 16])
    T.el(n, type="button", rect=[23, 43, 77, 16], press="cycle-vis-mode", menu="vis")
    T.el(n, type="marquee", rect=[111, 25, 152, 11], area=[2, 2, 148, 7], double="file-info", cursor="songname",
         tip="Song Title (right-click for options)", menu="song-title")
    T.el(n, type="text", rect=[113, 43, 15, 7], text="kbps")
    T.el(n, type="text", rect=[155, 43, 10, 7], text="khz")
    for name, x in (("mono", 217), ("stereo", 241)):
        w = pf.width(pf.TINY, name.upper())
        T.el(n, type="image", rect=[x, 45, w, 5], normal=part(f"main/{name}.svg", 0, 0, w, 5),
             on=part(f"main/{name}.svg", w, 0, w, 5), lit=name)
    # Volume, balance, EQ and PL.
    volume_slider(n, {"rect": [108, 61, VOLUME_W, VOLUME_H]})
    balance_slider(n, 176, 61)
    for name, x in (("eq", 226), ("pl", 245)):
        toggle(n, name, lambda w, h, x=x: {"rect": [x, 60, w, h]})
    seek_slider(n, {"rect": [15, 72, 250, SEEK_THUMB[1]]})
    d = TRANSPORT_D
    transport_buttons(n, lambda i, _: {"rect": [TRANSPORT_X[i] - d // 2, TRANSPORT_Y - d // 2, d, d]})
    for name, x in (("shuffle", 171), ("repeat", 209)):
        toggle(n, name, lambda w, h, x=x: {"rect": [x, 85, w, h]})
    T.table("[window.shade]", see_through=True, size=[W, SHADE_H], cursor="wsnormal", shade_bar="main")
    bar_buttons((("left", MENU_AT, "menu", {"menu_press": "main", "cursor": "mainmenu", "tip": "Main Menu"}),
                 ("right", THIRD_AT, "min", {"click": "minimize", "cursor": "min", "tip": "Minimize"}),
                 shade_button("toggle-windowshade", "winbut"), close_button("exit")))


# --- the main window as a bar ---------------------------------------------------------------------
# The bar holds the controls as the main window has them; its only pictures are its body and its displays: a fixed
# one with the play state, the time and the analyzer, then one that stretches with the song title over the seek
# groove.
BAR_H, BAR_MIN = 26, 640
BAR_LCD_Y, BAR_LCD_H = 2, 22
# The fixed display: where it starts and how wide it is
BAR_DISPLAY_X, BAR_DISPLAY_W = 158, 172
# The stretching display's fixed distances from the bar's ends, and its ends' width
BAR_SPAN, BAR_CAP = (334, 196), 12
# Rows of the stretching display: the title's display, then the seek groove
SPAN_LCD_H, SPAN_GROOVE_Y = 13, 14


def bar_body():
    s = Svg(8, BAR_H)
    bands(s, 0, 0, 8, ("#0f151e", "#ffffff"))
    s.add(f'<rect x="0" y="2" width="8" height="{BAR_H - 3}" fill="{s.grad(("#e8e9ee", "#f1f1f4", "#d6d9e0", "#c0c5d0"))}"/>')
    bands(s, 0, BAR_H - 1, 8, ("#6d7685",))
    s.save("bar/body.svg")


def rounded(x0, y0, x1, y1, r):
    return (f"M{x0 + r} {y0} H{x1 - r} A{r} {r} 0 0 1 {x1} {y0 + r} V{y1 - r} A{r} {r} 0 0 1 {x1 - r} {y1} "
            f"H{x0 + r} A{r} {r} 0 0 1 {x0} {y1 - r} V{y0 + r} A{r} {r} 0 0 1 {x0 + r} {y0} Z")


def bar_display():
    s = Svg(BAR_DISPLAY_W, BAR_LCD_H)
    lcd(s, rounded(1, 1, BAR_DISPLAY_W - 1, BAR_LCD_H - 1, 5))
    s.save("bar/display.svg")


def span_piece(name, w, x0, x1):
    """A slice of the stretching display and its groove. The shapes run from x0 to x1, past the slice's
    edges where the display goes on, so a slice shows a rounded end or only the top and bottom."""
    s = Svg(w, BAR_LCD_H)
    lcd(s, rounded(x0, 1, x1, SPAN_LCD_H, 4))
    y = SPAN_GROOVE_Y
    s.add(rrect(x0 - 1, y, x1 - x0 + 2, 7, 3, s.grad(("#7a8290", "#aab0bc", "#000000", "#616976", "#8d93a2", "#cfd2db"))))
    s.add(f'<rect x="{x0 + 1}" y="{y + 6}" width="{x1 - x0 - 2}" height="1" fill="#ffffff"/>')
    s.save(f"bar/span-{name}.svg")


def bar_art():
    bar_body()
    bar_display()
    span_piece("left", BAR_CAP, 1, BAR_CAP + FAR)
    span_piece("tile", 8, -FAR, 8 + FAR)
    span_piece("right", BAR_CAP, -FAR, BAR_CAP - 1)


def end(x):
    return f"end-{x}"


def bar_toml():
    T.lines.append("\n# --- the main window as a bar ---")
    T.table("[window.bar]", edge="bottom", size=[BAR_MIN, BAR_H])
    b = "bar"
    left, right = BAR_SPAN
    T.el(b, type="image", edges=[0, 0, "end", BAR_H], normal="bar/body.svg", fill="tile")
    T.el(b, type="button", rect=[5, 9, 8, 8], **small("menu"), menu_press="main", cursor="mainmenu", tip="Main Menu")
    d = TRANSPORT_D
    # a pixel left of where the main window has them
    transport_buttons(b, lambda i, _: {"rect": [TRANSPORT_X[i] - d // 2 - 1, (BAR_H - d) // 2, d, d]})
    x, y = BAR_DISPLAY_X, BAR_LCD_Y
    T.el(b, type="image", rect=[x, y, BAR_DISPLAY_W, BAR_LCD_H], normal="bar/display.svg")
    status_icons(b, x + 6, y + 6)
    T.el(b, type="clock", rect=[x + 20, y + 5, 64, 13], hide="stopped")
    T.el(b, type="button", rect=[x + 20, y + 5, 64, 13], press="toggle-time-mode", menu="time")
    T.el(b, type="vis", rect=[x + 90, y + 3, 77, 16])
    T.el(b, type="button", rect=[x + 90, y + 3, 77, 16], press="cycle-vis-mode", menu="vis")
    T.el(b, type="image", edges=[left, y, left + BAR_CAP, y + BAR_LCD_H], normal="bar/span-left.svg")
    T.el(b, type="image", edges=[left + BAR_CAP, y, end(right + BAR_CAP), y + BAR_LCD_H], normal="bar/span-tile.svg",
         fill="tile")
    T.el(b, type="image", edges=[end(right + BAR_CAP), y, end(right), y + BAR_LCD_H], normal="bar/span-right.svg")
    T.el(b, type="marquee", edges=[left + 5, y + 3, end(right + 5), y + 10], double="file-info", cursor="songname",
         tip="Song Title (right-click for options)", menu="song-title")
    seek_slider(b, {"edges": [left + 2, y + SPAN_GROOVE_Y - 1, end(right + 2), y + SPAN_GROOVE_Y - 1 + SEEK_THUMB[1]]})
    volume_slider(b, {"edges": [end(190), (BAR_H - VOLUME_H) // 2, end(190 - VOLUME_W), (BAR_H + VOLUME_H) // 2]})
    # each toggle's right end from the bar's end
    for name, at in (("eq", 104), ("pl", 87), ("shuffle", 49), ("repeat", 16)):
        toggle(b, name, lambda w, h, at=at: {"edges": [end(at + w), (BAR_H - h) // 2, end(at), (BAR_H + h) // 2]})
    T.el(b, type="button", edges=[end(12), 9, end(4), 17], **small("close"), click="exit", tip="Close")


# --- equalizer ---------------------------------------------------------------------------------
BANDS = ("60", "170", "310", "600", "1K", "3K", "6K", "12K", "14K", "16K")
PREAMP_X = 26
BAND_X = [84 + 18 * i for i in range(10)]
# The sliders' thumbs run between these centres: +12 dB, 0 dB, -12 dB.
EQ_TOP, EQ_MID, EQ_LOW = 42, 68, 95
# The panel the sliders stand in, with a tab on its top for the window's name: the equalizer has no title bar.
EQ_PANEL = ("M21.5 17.5 L28.5 5.5 H87.5 L94.5 17.5 H258.5 A4 4 0 0 1 262.5 21.5 V108.5 A3 3 0 0 1 259.5 111.5 "
            "H12.5 A4 4 0 0 1 8.5 107.5 V24 A6.5 6.5 0 0 1 15 17.5 Z")
# Its own shade and close buttons on the body, flat and grey: (picture, distance from the right, glyph).
EQ_CORNER_BUTTONS = (("shade", 21, GLYPH_MIN), ("close", 11, GLYPH_CLOSE))
GRAPH = (82, 18)


def eq_body(svg):
    svg.add(f'<rect width="{W}" height="{H}" fill="{svg.grad(("#e4e4ea", "#c2c7d2", "#bbc1cc", "#c8ccd6"))}"/>')
    columns(svg, 1, 0, H, ("#aab1bd", "#f0f0f3", "#d9dbe2"))
    columns(svg, W - 4, 0, H, ("#ced1da", "#f0f0f3", "#b2b8c4"))
    bands(svg, 0, 1, W, ("#989eac", "#f6f6f8"))
    svg.add(f'<path d="{EQ_PANEL}" fill="{svg.grad(("#f6f6f8", "#eeeef1", "#c8ccd6", "#bdc3ce"))}" stroke="{OUTLINE}"/>')
    svg.add(pf.svg_text(pf.DISPLAY, "EQUALIZER", 58, 9, "#1e232d", gap=2, anchor="middle"))
    # Shading below 0 dB, the scale and the sliders' grooves.
    svg.add(f'<rect x="10" y="{EQ_MID}" width="252" height="{101 - EQ_MID}" fill="#8a929f" opacity="0.12"/>')
    db_scale(svg)
    for i, cx in enumerate([PREAMP_X] + BAND_X):
        groove(svg, cx)
        if i >= 1 and i < 10:
            dotted(svg, cx + 9)
    # Captions under the sliders.
    bar = "#858d9b"
    svg.add(rrect(12, 103, 30, 8, 0, bar))
    svg.add(rrect(43, 103, 33, 8, 0, bar))
    svg.add(pf.svg_text(pf.DISPLAY, "PREAMP", 27, 104, "#ffffff", anchor="middle"))
    for cx, text in zip(BAND_X, BANDS):
        svg.add(rrect(cx - 7, 103, 16, 8, 0, bar))
        svg.add(pf.svg_text(pf.DISPLAY, text, cx + 1, 104, "#ffffff", anchor="middle"))


def eq_art():
    body_art("eq/body.svg", eq_body, top=0)
    for name, _, glyph in EQ_CORNER_BUTTONS:
        box_button(f"eq/{name}.svg", glyph.replace(INK, "#7f8794"), faces=("#ffffff00", "#ffffff00"), border="none")
    graph_art()


def db_scale(svg):
    ink = "#2c313c"
    for x in (38, 71):
        for y in range(EQ_TOP + 2, EQ_LOW, 2):
            svg.add(f'<rect x="{x}" y="{y}" width="2" height="1" fill="{ink}"/>')
    for y, text in ((EQ_TOP, "+12"), (EQ_MID, "+0"), (EQ_LOW, "-12")):
        svg.add(f'<rect x="37" y="{y}" width="6" height="1" fill="{ink}"/><rect x="69" y="{y}" width="6" height="1" fill="{ink}"/>')
        w = pf.width(pf.DISPLAY, text) + 3 + pf.width(pf.TINY, "DB")
        x = round(56.5 - w / 2)
        svg.add(pf.svg_text(pf.DISPLAY, text, x, y - 3, ink))
        svg.add(pf.svg_text(pf.TINY, "DB", x + w - pf.width(pf.TINY, "DB"), y - 2, ink))


def groove(svg, cx):
    """A slider's dark groove with a black line down its middle."""
    svg.add(rrect(cx - 4.5, EQ_TOP - 4.5, 9, 105.5 - EQ_TOP, 4.5, svg.grad(("#1e232d", "#4c5360", "#5a626f", "#4f5663", "#9ea5b2", "#a5acb9", "#d0d4dc"), 1, 0),
                  "#9ea5b2", 0.6))
    svg.add(f'<rect x="{cx + 4}" y="{EQ_TOP - 3}" width="1" height="{EQ_LOW - EQ_TOP + 6}" fill="#fefefe"/>')
    svg.add(f'<rect x="{cx}" y="{EQ_TOP}" width="1" height="{EQ_LOW - EQ_TOP}" fill="#000000"/>')


def dotted(svg, x):
    for y in range(EQ_TOP - 2, EQ_LOW + 4, 2):
        svg.add(f'<rect x="{x}" y="{y}" width="1" height="1" fill="#2c313c"/>')
    svg.add(f'<rect x="{x - 1}" y="{EQ_MID}" width="3" height="1" fill="#2c313c"/>')


GRAPH_W, GRAPH_H = 113, 19


def graph_art():
    """The equalizer curve's ground, its colour from top to bottom and the preamp's line."""
    w, h = GRAPH_W, GRAPH_H
    s = Svg(w + 3, h + 3)
    s.add(f'<rect x="0" y="0" width="{w}" height="{h}" fill="#eceef3"/>')
    for x in range(1, w, 12):
        s.add(f'<rect x="{x}" y="0" width="1" height="{h}" fill="#d5d8e0"/>')
    for y in range(2, h, 3):
        s.add(f'<rect x="0" y="{y}" width="{w}" height="1" fill="#dfe2e8"/>')
    s.add(f'<rect x="{w + 2}" y="0" width="1" height="{h}" fill="#8296c0"/>')
    s.add(f'<rect x="0" y="{h + 2}" width="{w}" height="1" fill="#9cb4d0"/>')
    s.save("eq/graph.svg")


def eq_toml():
    window_head("equalizer", id="equalizer", placement="docked", empty_press="move")
    T.table("[window.normal]", size=[W, H], see_through=True, cursor="eqnormal")
    n = "normal"
    T.el(n, type="image", rect=[0, 0, W, H], normal="eq/body.svg")
    T.el(n, type="drag", rect=[0, 0, W, BAR], double="toggle-eq-shade", cursor="eqtitle")
    shade, close = EQ_CORNER_BUTTONS
    T.el(n, type="button", rect=[W - shade[1], 3, 8, 8], **look2("eq/shade.svg", 8, 8), click="toggle-eq-shade",
         tip="Toggle Windowshade Mode")
    T.el(n, type="button", rect=[W - close[1], 3, 8, 8], **look2("eq/close.svg", 8, 8), click="toggle-eq-window",
         cursor="eqclose", tip="Close")
    T.el(n, type="toggle", rect=[16, 21, 25, EQ_BUTTON_H], **eq_button_look(0), flag="eq-on", click="toggle-eq",
         tip="Toggle Equalizer")
    T.el(n, type="toggle", rect=[41, 21, 34, EQ_BUTTON_H], **eq_button_look(1), flag="eq-autoload",
         click="toggle-eq-autoload", tip="Toggle Auto-Load Presets")
    w, h = GRAPH_W, GRAPH_H
    T.el(n, type="eq-graph", rect=[*GRAPH, w, h], ground=part("eq/graph.svg", 0, 0, w, h),
         line=part("eq/graph.svg", w + 2, 0, 1, h), preamp=part("eq/graph.svg", 0, h + 2, w, 1))
    T.el(n, type="button", rect=[219, 21, 44, EQ_BUTTON_H], **eq_button_look(2), menu_press="eq-presets",
         menu="eq-presets")
    kw, kh = EQ_KNOB
    for value, cx in [("preamp", PREAMP_X)] + [(f"eq-band-{i + 1}", x) for i, x in enumerate(BAND_X)]:
        T.el(n, type="slider", rect=[cx - 5, EQ_TOP - 5, kw, EQ_LOW - EQ_TOP + 10], value=value, vertical=True,
             thumb=look_pair("controls/eq-slider.svg", 0, 0, kw, kh), thumb_len=kh, reset=31, wheel_step=-2,
             cursor="eqslid", menu="eq-presets")
    T.table("[window.shade]", see_through=True, size=[W, SHADE_H], cursor="eqnormal", shade_bar="eq")
    bar_buttons((shade_button("toggle-eq-shade"), close_button("toggle-eq-window", "eqclose")), titled=False)


# --- playlist -------------------------------------------------------------------------------------
TOP_H, BOTTOM_H, LEFT_W, RIGHT_W = 19, 38, 7, 17
LIST_BG, LIST_SEL = "#1c3d7d", "#6788c9"
LEFT_COLS = ("#000000", "#989fac", "#e5e5eb", "#b6bcc8", "#ccd0d9", "#000000", "#7f8795")
RIGHT_COLS = ("#7f8795", "#ccd0d9") + ("#000000",) * 6 + ("#ccd0d9", "#7f8795", "#7f8795", "#000000", "#c4c9d3",
                                                          "#b6bcc8", "#e5e5eb", "#989fac", "#000000")
BOTTOM_ROWS = ("#181e27", "#d2d5dd") + ("#b2b8c4",) * 7
BOTTOM_LOW = ("#5b6370", "#6b7381", "#808896", "#5f6775", "#000000")
# Oval buttons along the bottom left: (left, label, popup items).
PL_MENUS = (
    ("add", 13, "+", [("file", "FILE", {"click": "pl-add-files"}), ("dir", "DIR", {"click": "pl-add-folder"}),
                      ("url", "URL", {"click": "pl-add-url"})]),
    ("rem", 42, "-", [("rmisc", "MISC", {"menu_release": "playlist-remove-misc"}),
                      ("rsel", "SEL", {"click": "pl-remove-selected"}),
                      ("crop", "CROP", {"click": "pl-crop-selected"}), ("sall", "ALL", {"click": "clear-playlist"})]),
    ("sel", 71, "list", [("sall", "ALL", {"click": "select-all"}), ("snone", "NONE", {"click": "select-none"}),
                         ("sinv", "INV", {"click": "invert-selection"})]),
    ("misc", 100, "dots", [("mopt", "OPTS", {"menu_release": "playlist-misc"}), ("minfo", "INFO", {"click": "file-info"}),
                           ("msort", "SORT", {"menu_release": "playlist-sort"})]),
)
LIST_MENU = [("lnew", "NEW", {"click": "clear-playlist"}), ("lsave", "SAVE", {"click": "playlist-save"}),
             ("lload", "LOAD", {"click": "playlist-open"})]
OVAL_W, OVAL_H, FOLDER_W = 23, 18, 21


def side(name, cols):
    s = Svg(len(cols), 29)
    columns(s, 0, 0, 29, cols)
    s.save(f"pl/{name}.svg")


def bottom(name, w, draw=None, corner=None, folder="pl"):
    s = Svg(w, BOTTOM_H)
    shape = {"bl": f"M0 0 H{w} V{BOTTOM_H} H4 A4 4 0 0 1 0 {BOTTOM_H - 4} Z",
             "br": f"M0 0 H{w} V{BOTTOM_H - 4} A4 4 0 0 1 {w - 4} {BOTTOM_H} H0 Z"}.get(corner, f"M0 0 H{w} V{BOTTOM_H} H0 Z")
    s.add(f"<g {clip(s, shape)}>")
    bands(s, 0, 0, w, BOTTOM_ROWS)
    mid_h = BOTTOM_H - len(BOTTOM_ROWS) - len(BOTTOM_LOW)
    s.add(f'<rect x="0" y="{len(BOTTOM_ROWS)}" width="{w}" height="{mid_h}" '
          f'fill="{s.grad(("#aeb5c1", "#c9cdd7", "#b9bfcb", "#8d94a2", "#6d7483", "#5e6673"))}"/>')
    bands(s, 0, BOTTOM_H - len(BOTTOM_LOW), w, BOTTOM_LOW)
    if corner == "bl":
        columns(s, 0, 0, BOTTOM_H, LEFT_COLS[:5])
    if corner == "br":
        columns(s, w - 5, 0, BOTTOM_H, RIGHT_COLS[-5:])
    if draw:
        draw(s)
    s.add("</g>")
    if corner:
        edge = (f"M0.5 0 V{BOTTOM_H - 4} A3.5 3.5 0 0 0 4 {BOTTOM_H - 0.5} H{w}" if corner == "bl" else
                f"M{w - 0.5} 0 V{BOTTOM_H - 4} A3.5 3.5 0 0 1 {w - 4} {BOTTOM_H - 0.5} H0")
        s.add(f'<path d="{edge}" fill="none" stroke="{OUTLINE}"/>')
    s.save(f"{folder}/{name}.svg")


def oval_icon(s, kind, cx, cy):
    if kind == "+":
        s.add(rrect(cx - 3.5, cy - 3.5, 7, 7, 1, INK))
        s.add(f'<path d="M{cx - 2} {cy} h4 M{cx} {cy - 2} v4" stroke="#ffffff"/>')
    elif kind == "-":
        s.add(rrect(cx - 3.5, cy - 3.5, 7, 7, 1, INK))
        s.add(f'<path d="M{cx - 2} {cy} h4" stroke="#ffffff"/>')
    elif kind == "list":
        for k in range(3):
            y = cy - 3 + 2.5 * k
            s.add(f'<rect x="{cx - 3}" y="{y}" width="1" height="1.2" fill="{INK}"/>')
            s.add(f'<rect x="{cx - 1}" y="{y}" width="5" height="1.2" fill="{INK}"/>')
    else:
        for k in range(8):
            a = k * math.pi / 4
            s.add(f'<rect x="{cx - 0.5 + 2.6 * math.cos(a):.2f}" y="{cy - 0.5 + 2.6 * math.sin(a):.2f}" '
                  f'width="1" height="1" fill="{INK}"/>')


def menu_buttons():
    """The playlist's oval menu buttons, drawn over the bottom's left end."""
    s = Svg(125, BOTTOM_H)
    for _, x, icon, _ in PL_MENUS:
        disc(s, x + OVAL_W / 2, 16.5, OVAL_W / 2 - 2, OVAL_H / 2 - 2.5, FACE)
        oval_icon(s, icon, x + OVAL_W / 2, 16.5)
    s.save("pl/menus.svg")


# The info display at the bottom right, inside its piece.
PL_LCD = "M10 3 H91 A6 6 0 0 1 97 9 V29 A6 6 0 0 1 91 35 H10 A6 6 0 0 1 4 29 V9 A6 6 0 0 1 10 3 Z"


def bottom_right(s):
    lcd(s, PL_LCD, 1, 1)
    for i, name in enumerate(("prev", "play", "pause", "stop", "next", "eject")):
        s.add(ICONS[name](12 + i * 9, 26, 6).replace(INK, LCD_TEXT))
    # Folder button for the list menu.
    disc(s, 116.5, 18, FOLDER_W / 2 - 2, OVAL_H / 2 - 2.5, FACE)
    s.add(f'<path d="M112.5 15.5 h3 l1 1 h4.5 v5 h-8.5 Z" fill="none" stroke="{INK}"/>')
    for k in range(4):
        s.add(f'<path d="M{135 + 3 * k} 35 L146 {24 + 3 * k}" stroke="#3c424e" stroke-width="1.2"/>')


# Where the shade arrows sit in the bottom's right end
ARROWS_X, ARROWS_Y = 133, 3


def shade_arrows():
    """The arrows for the shade mode, which only the playlist has, drawn over the bottom's right end."""
    s = Svg(10, 13)
    s.add(f'<g transform="translate({-ARROWS_X} {-ARROWS_Y})">')
    s.add(f'<path d="M138 4 L142 8 H134 Z M134 9.5 H142 M134 11 H142 L138 15 Z" fill="#102d66" stroke="#102d66" '
          f'stroke-width="0.6"/>')
    s.add("</g>")
    s.save("pl/shade-arrows.svg")


def item_art(key, text, w):
    s = Svg(2 * w, OVAL_H)
    for i, face in enumerate((FACE, FACE_DOWN)):
        s.add(f'<g transform="translate({i * w},0)">')
        s.add(rrect(0.5, 0.5, w - 1, OVAL_H - 1, (OVAL_H - 1) / 2, s.grad(face), RING))
        s.add(pf.svg_text(pf.DISPLAY, text, w / 2 + 0.5 * i, 6 + i, INK, anchor="middle"))
        s.add("</g>")
    s.save(f"pl/item-{key}.svg")


def scroll_thumb():
    s = Svg(12, 18)
    for i, face in enumerate((("#ffffff", "#c4c9d3"), ("#c4c9d3", "#ffffff"))):
        s.add(f'<g transform="translate({i * 6},0)">')
        s.add(f'<rect x="0" y="0" width="6" height="18" fill="{s.grad(face, 1, 0)}"/>')
        for y in range(3, 16, 3):
            s.add(f'<rect x="1" y="{y}" width="4" height="1" fill="#8b93a0"/>')
        s.add("</g>")
    s.save("pl/scroll-thumb.svg")


def playlist_art():
    side("left", LEFT_COLS)
    side("right", RIGHT_COLS)
    s = Svg(8, 1)
    s.add('<rect width="8" height="1" fill="#ffffff"/>')
    s.save("pl/top-edge.svg")
    bottom("bottom-left", 125, corner="bl")
    menu_buttons()
    shade_arrows()
    bottom("bottom-tile", 25)
    bottom("bottom-right", 150, bottom_right, "br")
    scroll_thumb()
    for _, _, _, items in PL_MENUS:
        for key, text, _ in items:
            item_art(key, text, OVAL_W)
    for key, text, _ in LIST_MENU:
        item_art(key, text, FOLDER_W)


def popup(left, right, top, bottom_, w, items):
    T.el("normal", type="popup", edges=[left, top, right, bottom_], above=True)
    for key, _, act in items:
        T.lines.append("[[window.normal.element.item]]")
        T.lines.append(f'normal = {skinsvg.val(part(f"pl/item-{key}.svg", 0, 0, w, OVAL_H))}')
        T.lines.append(f'pressed = {skinsvg.val(part(f"pl/item-{key}.svg", w, 0, w, OVAL_H))}')
        for k, v in act.items():
            T.lines.append(f"{k} = {skinsvg.val(v)}")


def top_frame(n):
    """Under the title bar: the white line over the list and the sides, the playlist's and the library's."""
    T.el(n, type="image", edges=[LEFT_W, BAR, f"end-{RIGHT_W}", TOP_H], normal="pl/top-edge.svg", fill="tile")


def playlist_toml():
    window_head("playlist", id="playlist", placement="docked", empty_press="nothing", wheel_scrolls_list=True)
    normal_view([W, H], "playlist", resize_step=[25, 29], see_through=True, cursor="pnormal")
    n = "normal"
    top_frame(n)
    T.el(n, type="image", edges=[0, BAR, LEFT_W, f"end-{BOTTOM_H}"], normal="pl/left.svg", fill="tile")
    T.el(n, type="image", edges=[f"end-{RIGHT_W}", BAR, "end", f"end-{BOTTOM_H}"], normal="pl/right.svg", fill="tile")
    T.el(n, type="image", edges=[125, f"end-{BOTTOM_H}", "end-150", "end"], normal="pl/bottom-tile.svg", fill="tile")
    T.el(n, type="image", edges=[0, f"end-{BOTTOM_H}", 125, "end"], normal="pl/bottom-left.svg")
    T.el(n, type="image", edges=["end-150", f"end-{BOTTOM_H}", "end", "end"], normal="pl/bottom-right.svg")
    T.el(n, type="image", edges=[0, f"end-{BOTTOM_H}", 125, "end"], normal="pl/menus.svg")
    T.el(n, type="image", edges=[f"end-{150 - ARROWS_X}", f"end-{BOTTOM_H - ARROWS_Y}", f"end-{140 - ARROWS_X}",
                                 f"end-{BOTTOM_H - ARROWS_Y - 13}"], normal="pl/shade-arrows.svg")  # fmt: skip
    T.el(n, type="drag", edges=[0, 0, "end", BAR], double="toggle-pl-shade", cursor="ptbar")
    T.el(n, type="list", edges=[LEFT_W, TOP_H, f"end-{RIGHT_W}", f"end-{BOTTOM_H}"], menu="playlist-row")
    T.el(n, type="list-scroll", edges=["end-15", TOP_H, "end-9", f"end-{BOTTOM_H}"],
         thumb=look2("pl/scroll-thumb.svg", 6, 18), cursor="pvscroll")
    T.el(n, type="text", edges=["end-141", "end-28", "end-60", "end-21"], text="playlist-time")
    T.el(n, type="text", edges=["end-76", "end-15", "end-50", "end-8"], text="playlist-clock", hide="stopped")
    for i, cmd in enumerate(("previous", "play", "pause", "stop", "next", "open-file")):
        T.el(n, type="button", edges=[f"end-{142 - i * 9}", "end-16", f"end-{133 - i * 9}", "end-7"], click=cmd)
    T.el(n, type="button", edges=["end-16", "end-35", "end-8", "end-24"], click="toggle-pl-shade",
         tip="Toggle Windowshade Mode")
    T.el(n, type="resize", edges=["end-16", "end-14", "end", "end"], cursor="psize")
    for _, left, _, items in PL_MENUS:
        popup(left, left + OVAL_W, f"end-{H - 86}", f"end-{H - 86 - OVAL_H}", OVAL_W, items)
    popup("end-44", f"end-{44 - FOLDER_W}", "end-29", "end-11", FOLDER_W, LIST_MENU)
    T.table("[window.shade]", see_through=True, size=[W, SHADE_H], resize_step=[25, 0], cursor="pnormal", shade_bar="playlist")
    bar_buttons((shade_button("toggle-pl-shade", "pwinbut"), close_button("toggle-playlist-window", "pclose")))


# --- media library ---------------------------------------------------------------------------------
# The playlist's frame under the title bar. Under the title bar a display with the song and the visualizer; over the
# bottom a band with the main window's position groove; in the bottom the status, the main window's transport in
# the middle, the volume and the folder button for the library's menu.

ML_STRIP_TOP, ML_STRIP_H = TOP_H, 48
ML_LIST_TOP = ML_STRIP_TOP + ML_STRIP_H
ML_LEFT, ML_RIGHT, ML_TILE = 220, 20, 8
# The display from the window's left, its top and bottom in the strip, and its right end from the window's end:
# its outline on the list's outline, so the display and the list stand in frames of one width
ML_LCD = (LEFT_W - 1, 3, 44)
ML_LCD_END = 6
ML_SEEK_H = 16  # the band over the bottom pieces, which lose their top two rows to it
ML_BOTTOM_H = BOTTOM_H - 2
ML_CLOCK = (34, ML_STRIP_TOP + 8)
ML_TITLE_ROW = ML_STRIP_TOP + 25
ML_RATE_ROW = ML_STRIP_TOP + 35
ML_VIS_X = ML_LEFT - 8  # the visualizer from here to the display's right, a line before it
PANEL = ("#e8e9ee", "#f1f1f4", "#d6d9e0", "#c0c5d0")  # the main window's silver
GROOVE = ("#7a8290", "#aab0bc", "#000000", "#616976", "#8d93a2", "#cfd2db")


def ml_piece(name, w, h, draw, left=False, right=False, top_line=False):
    """A piece of the strip or the band: the main window's silver, the window's edge at either end; with
    `top_line` a pixel higher, the white line under the title bar over it."""
    s = Svg(w, h + top_line)
    if top_line:
        s.add(f'<rect x="0" y="0" width="{w}" height="1" fill="#ffffff"/>')
        s.add('<g transform="translate(0,1)">')
    s.add(f'<rect x="0" y="0" width="{w}" height="{h}" fill="{s.grad(PANEL)}"/>')
    draw(s)
    if top_line:
        s.add("</g>")
    if left:
        columns(s, 0, 0, h + top_line, LEFT_COLS[:5])
    if right:
        columns(s, w - 5, 0, h + top_line, RIGHT_COLS[-5:])
    s.save(f"ml/{name}.svg")


def ml_lcd(s, x0, x1):
    """The display from `x0` to `x1`, the list's top under it."""
    _, top, bottom_ = ML_LCD
    lcd(s, rounded(x0, top, x1, bottom_, 5))
    bands(s, 0, ML_STRIP_H - 2, s.w, ("#050911", "#ffffff"))


def ml_strip_left(s):
    ml_lcd(s, ML_LCD[0], ML_LEFT + FAR)
    _, top, bottom_ = ML_LCD
    s.add(f'<rect x="{ML_VIS_X - 3}" y="{top + 5}" width="1" height="{bottom_ - top - 10}" fill="{LCD_DIM}"/>')
    row = ML_RATE_ROW - ML_STRIP_TOP
    s.add(pf.svg_text(pf.TINY, "KBPS", ML_LCD[0] + 28, row + 1, LCD_TEXT))
    s.add(pf.svg_text(pf.TINY, "KHZ", ML_LCD[0] + 68, row + 1, LCD_TEXT))


def ml_groove(s, x0, x1):
    """The position bar's groove, as the main window's."""
    s.add(rrect(x0, 4, x1 - x0, 7, 3, s.grad(GROOVE)))
    s.add(f'<rect x="{max(x0 + 2, 0)}" y="10" width="{min(x1 - 2, s.w) - max(x0 + 2, 0)}" height="1" fill="#ffffff"/>')
    bands(s, 0, 0, s.w, BOTTOM_ROWS[:2])


def ml_bottom_left(s):
    lcd(s, rounded(8, 9, 110, 29, 5), 1, 1)


def ml_bottom_right(s):
    disc(s, 116.5, 18, FOLDER_W / 2 - 2, OVAL_H / 2 - 2.5, FACE)
    s.add(f'<path d="M112.5 15.5 h3 l1 1 h4.5 v5 h-8.5 Z" fill="none" stroke="{INK}"/>')
    for k in range(4):
        s.add(f'<path d="M{135 + 3 * k} 35 L146 {24 + 3 * k}" stroke="#3c424e" stroke-width="1.2"/>')


def library_art():
    """The library's own pictures: the display, the band and the bottom's ends."""
    h, end_ = ML_STRIP_H, ML_RIGHT - ML_LCD_END
    ml_piece("strip-left", ML_LEFT, h, ml_strip_left, left=True, top_line=True)
    ml_piece("strip-mid", ML_TILE, h, lambda s: ml_lcd(s, -FAR, ML_TILE + FAR), top_line=True)
    ml_piece("strip-right", ML_RIGHT, h, lambda s: ml_lcd(s, -FAR, end_), right=True, top_line=True)
    ml_piece("seek-left", ML_LEFT, ML_SEEK_H, lambda s: ml_groove(s, ML_LCD[0] + 2, ML_LEFT + FAR), left=True)
    ml_piece("seek-mid", ML_TILE, ML_SEEK_H, lambda s: ml_groove(s, -FAR, ML_TILE + FAR))
    ml_piece("seek-right", ML_RIGHT, ML_SEEK_H, lambda s: ml_groove(s, -FAR, end_ - 2), right=True)
    bottom("bottom-left", 125, ml_bottom_left, "bl", folder="ml")
    bottom("bottom-right", 150, ml_bottom_right, "br", folder="ml")


def ml_row(n, name, top, h):
    """A row of the library's pieces `h` high: `name`-left, `name`-mid tiled and `name`-right."""
    bottom_ = top + h if isinstance(top, int) else f"end-{int(top[4:]) - h}"
    T.el(n, type="image", edges=[0, top, ML_LEFT, bottom_], normal=f"ml/{name}-left.svg")
    T.el(n, type="image", edges=[ML_LEFT, top, f"end-{ML_RIGHT}", bottom_], normal=f"ml/{name}-mid.svg", fill="tile")
    T.el(n, type="image", edges=[f"end-{ML_RIGHT}", top, "end", bottom_], normal=f"ml/{name}-right.svg")


def centre(dx):
    """A place `dx` from the window's middle."""
    return f"center+{dx}" if dx >= 0 else f"center-{-dx}"


def library_toml():
    """The library in the playlist's frame under the title bar, its lists over the scroll groove."""
    window_head("media library, in the playlist's frame", id="library", placement="docked", empty_press="nothing",
                wheel_scrolls_list=True)
    normal_view([400, 232], "library", resize_step=[25, 29], see_through=True, cursor="pnormal")
    n, top, low, b = "normal", ML_LIST_TOP, f"end-{ML_BOTTOM_H + ML_SEEK_H}", f"end-{ML_BOTTOM_H}"
    ml_row(n, "strip", BAR, ML_STRIP_TOP - BAR + ML_STRIP_H)
    T.el(n, type="image", edges=[0, top, LEFT_W, low], normal="pl/left.svg", fill="tile")
    T.el(n, type="image", edges=[f"end-{RIGHT_W}", top, "end", low], normal="pl/right.svg", fill="tile")
    ml_row(n, "seek", low, ML_SEEK_H)
    # the bottom pieces below their top two rows, which the band has
    T.el(n, type="image", edges=[125, b, "end-150", "end"], normal=part("pl/bottom-tile.svg", 0, 2, 25, ML_BOTTOM_H), fill="tile")
    T.el(n, type="image", edges=[0, b, 125, "end"], normal=part("ml/bottom-left.svg", 0, 2, 125, ML_BOTTOM_H))
    T.el(n, type="image", edges=["end-150", b, "end", "end"], normal=part("ml/bottom-right.svg", 0, 2, 150, ML_BOTTOM_H))
    T.el(n, type="drag", edges=[0, 0, "end", BAR], double="toggle-library-maximize", cursor="ptbar")
    # the display: the play state, the clock, the song, the rates and the visualizer
    cx, cy = ML_CLOCK
    status_icons(n, 20, cy)
    T.el(n, type="clock", rect=[cx, cy, 64, 13], hide="stopped")
    T.el(n, type="button", rect=[cx, cy, 64, 13], press="toggle-time-mode", menu="time")
    T.el(n, type="marquee", rect=[16, ML_TITLE_ROW, ML_VIS_X - 24, 11], area=[2, 2, ML_VIS_X - 28, 7], double="file-info",
         cursor="songname", tip="Song Title (right-click for options)", menu="song-title")
    T.el(n, type="text", rect=[18, ML_RATE_ROW, 15, 7], text="kbps")
    T.el(n, type="text", rect=[58, ML_RATE_ROW, 10, 7], text="khz")
    lt, lb = ML_STRIP_TOP + ML_LCD[1], ML_STRIP_TOP + ML_LCD[2]
    vis = [ML_VIS_X, lt + 4, f"end-{ML_LCD_END + 4}", lb - 4]
    T.el(n, type="vis", edges=vis)
    T.el(n, type="button", edges=vis, press="cycle-vis-mode", menu="vis")
    T.el(n, type="library", edges=[LEFT_W, top, "end-9", low], menu="library", thumb=look2("pl/scroll-thumb.svg", 6, 18))
    # the position bar along the band's groove
    y0 = ML_BOTTOM_H + ML_SEEK_H - 3
    seek_slider(n, {"edges": [ML_LCD[0] + 2, f"end-{y0}", f"end-{ML_LCD_END + 2}", f"end-{y0 - SEEK_THUMB[1]}"]})
    T.el(n, type="text", edges=[14, "end-25", 104, "end-18"], text="library-status")
    # the main window's transport in the middle; Play plays the track picked in the library
    d = TRANSPORT_D
    mid = (TRANSPORT_X[0] + TRANSPORT_X[-1]) // 2

    def place(i, _):
        x, y = TRANSPORT_X[i] - mid - d // 2, ML_BOTTOM_H // 2 + 1 + d // 2
        return {"edges": [centre(x), f"end-{y}", centre(x + d), f"end-{y - d}"]}

    transport_buttons(n, place, play_cmd="library-play", play_tip="Play the picked track")
    volume_slider(n, {"edges": ["end-124", "end-23", f"end-{124 - VOLUME_W}", f"end-{23 - VOLUME_H}"]})
    T.el(n, type="button", edges=["end-44", "end-29", f"end-{44 - FOLDER_W}", "end-11"], menu_release="library",
         tip="Library Menu")
    T.el(n, type="resize", edges=["end-16", "end-14", "end", "end"], cursor="psize")
    bar_buttons((("right", SECOND_AT, "max", {"click": "toggle-library-maximize", "tip": "Maximize"}),
                 close_button("toggle-library-window", "pclose")), shaded=False)


# --- plug-in windows ---------------------------------------------------------------------------------
# The frame of every plug-in window: the title bar, the playlist's left side and its mirror, and a thin bottom.
PLUGIN_BOTTOM = 8
PLUGIN_ROWS = ("#181e27", "#d2d5dd", "#b2b8c4", "#b2b8c4", "#8d94a2", "#6d7483", "#5f6775", "#000000")


def plugin_art():
    side("left", LEFT_COLS)
    s = Svg(LEFT_W, 29)
    columns(s, 0, 0, 29, LEFT_COLS[::-1])
    s.save("plugin/right.svg")
    h = PLUGIN_BOTTOM
    for name, w, corner in (("bottom-left", 8, "bl"), ("bottom-mid", 8, None), ("bottom-right", 16, "br")):
        s = Svg(w, h)
        shape = {"bl": f"M0 0 H{w} V{h} H4 A4 4 0 0 1 0 {h - 4} Z",
                 "br": f"M0 0 H{w} V{h - 4} A4 4 0 0 1 {w - 4} {h} H0 Z"}.get(corner, f"M0 0 H{w} V{h} H0 Z")
        s.add(f"<g {clip(s, shape)}>")
        bands(s, 0, 0, w, PLUGIN_ROWS)
        if corner == "bl":
            columns(s, 0, 0, h, LEFT_COLS[:5])
        if corner == "br":
            columns(s, w - 5, 0, h, LEFT_COLS[4::-1])
            for k in range(2):
                s.add(f'<path d="M{w - 11 + 3 * k} {h - 1} L{w - 6} {h - 6 + 3 * k}" stroke="#3c424e" stroke-width="1.2"/>')
        s.add("</g>")
        if corner:
            edge = (f"M0.5 0 V{h - 4} A3.5 3.5 0 0 0 4 {h - 0.5} H{w}" if corner == "bl" else
                    f"M{w - 0.5} 0 V{h - 4} A3.5 3.5 0 0 1 {w - 4} {h - 0.5} H0")
            s.add(f'<path d="{edge}" fill="none" stroke="{OUTLINE}"/>')
        s.save(f"plugin/{name}.svg")


def plugin_window():
    plugin_art()
    window_head("plug-in windows", id="plugin", placement="docked", empty_press="nothing")
    normal_view([100, 50], resize_step=[1, 1], cursor="pnormal", see_through=True)
    n, s, b = "normal", LEFT_W, PLUGIN_BOTTOM
    T.el(n, type="image", edges=[0, BAR, s, f"end-{b}"], normal="pl/left.svg", fill="tile")
    T.el(n, type="image", edges=[f"end-{s}", BAR, "end", f"end-{b}"], normal="plugin/right.svg", fill="tile")
    T.el(n, type="image", edges=[0, f"end-{b}", 8, "end"], normal="plugin/bottom-left.svg")
    T.el(n, type="image", edges=[8, f"end-{b}", "end-16", "end"], normal="plugin/bottom-mid.svg", fill="tile")
    T.el(n, type="image", edges=["end-16", f"end-{b}", "end", "end"], normal="plugin/bottom-right.svg")
    T.el(n, type="drag", edges=[0, 0, "end", BAR], cursor="ptbar")
    T.el(n, type="content", edges=[s, BAR, f"end-{s}", f"end-{b}"])
    T.el(n, type="resize", edges=["end-10", "end-8", "end", "end"], cursor="psize")
    bar_buttons((close_button("close-window", "pclose"),), shaded=False)


# --- skin ----------------------------------------------------------------------------------------
def vis_colors():
    """The analyzer's bars lit only on the display's dot rows, so they look
    segmented: colour 2 + r paints row r of the 16 from the top."""
    rows = [LCD_TEXT if r % 2 else LCD_BG for r in range(16)]
    return [LCD_BG, LCD_DOT] + rows + ["#ffffff", "#e6ecf8", "#c6d4f0", "#9fb4df", "#7d95c8", "#ffffff"]


def main():
    T.lines.append("# Popamp Steel: silver and navy, after the modern players of the 2000s, for Popamp 1.4.0.")
    T.lines.append("# Generated by tools/gen_steel_skin.py; own artwork and pixel fonts.")
    T.table("[meta]", name="Popamp Steel", author="Popamp", format_version=1, min_popamp="1.4.2")
    T.table("[text]", font="fonts/display.ttf", size=7, color=named(LCD_TEXT))
    T.table("[clock]", font="fonts/clock.ttf", size=13, color=named(LCD_TEXT))
    T.table("[title]", size=9, color="#e4e6ec")
    T.table("[playlist]", normal=named("#d4dbe8"), current=named("#9fb6e6"), normal_bg=named(LIST_BG),
            selected_bg=named(LIST_SEL))
    T.table("[vis]", colors=[named(c) for c in vis_colors()])
    meta_end = len(T.lines)
    os.makedirs(os.path.join(skinsvg.OUT, "fonts"), exist_ok=True)
    pf.save_ttf(pf.DISPLAY, os.path.join(skinsvg.OUT, "fonts/display.ttf"), "Popamp Steel Display", rise=1)
    pf.save_ttf(pf.CLOCK, os.path.join(skinsvg.OUT, "fonts/clock.ttf"), "Popamp Steel Clock", gap=3)
    controls_art()
    title_art()
    shade_art()
    title_bar_toml()
    main_shade()
    eq_shade()
    playlist_shade()
    main_art()
    main_toml()
    # Right after the main window: its bar view is part of the same window.
    bar_art()
    bar_toml()
    eq_art()
    eq_toml()
    playlist_art()
    playlist_toml()
    library_art()
    library_toml()
    plugin_window()
    T.lines[meta_end:meta_end] = colour_sets()
    T.save()

main()
