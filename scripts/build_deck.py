#!/usr/bin/env python3
"""Builds pitch/ReefWatch_Pitch.pptx (5 slides, 16:9). Requires python-pptx."""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "pitch", "img")
OUT = os.path.join(ROOT, "pitch", "ReefWatch_Pitch.pptx")

NAVY = RGBColor(0x03, 0x04, 0x5E)
OCEAN = RGBColor(0x00, 0x77, 0xB6)
TEAL = RGBColor(0x00, 0xB4, 0xD8)
FOAM = RGBColor(0xCA, 0xF0, 0xF8)
SAND = RGBColor(0xF8, 0xF4, 0xEC)
CORAL = RGBColor(0xF4, 0xA2, 0x61)
RED = RGBColor(0xE6, 0x39, 0x46)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREY = RGBColor(0x4A, 0x55, 0x68)
FONT = "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def bg(slide, colour):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = colour


def box(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, radius=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1.5)
    s.shadow.inherit = False
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    return s


def text(slide, x, y, w, h, runs, size=18, colour=NAVY, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=1.1):
    """runs: str, or list of paragraphs; a paragraph is str or list of (text, {opts})."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = anchor
    paras = [runs] if isinstance(runs, str) else runs
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        items = [(para, {})] if isinstance(para, str) else para
        for t, o in items:
            r = p.add_run()
            r.text = t
            r.font.name = FONT
            r.font.size = Pt(o.get("size", size))
            r.font.bold = o.get("bold", bold)
            r.font.color.rgb = o.get("colour", colour)
        if isinstance(para, list) and para and para[0][1].get("space_after"):
            p.space_after = Pt(para[0][1]["space_after"])
    return tb


def footer(slide, n, dark=False):
    c = FOAM if dark else GREY
    text(slide, 0.6, 7.0, 8, 0.35, "ReefWatch Mauritius · Backprop Pirates · Island Innovation Challenge 2026", size=11, colour=c)
    text(slide, 12.1, 7.0, 0.7, 0.35, f"{n}/5", size=11, colour=c, align=PP_ALIGN.RIGHT)


def tag(slide, x, y, label, fill=TEAL, colour=WHITE, w=None):
    w = w or (0.16 * len(label) + 0.5)
    b = box(slide, x, y, w, 0.42, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    tf = b.text_frame
    tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(13), True, colour
    return b


# ---------------------------------------------------------------- slide 1: problem
s = prs.slides.add_slide(BLANK)
bg(s, NAVY)
box(s, 0, 0, 0.25, 7.5, fill=TEAL)
text(s, 0.8, 0.6, 7.5, 0.5, "REEFWATCH MAURITIUS", size=16, colour=TEAL, bold=True)
text(s, 0.8, 1.05, 7.6, 2.2, [[("Our reef is changing.", {"size": 46, "bold": True, "colour": WHITE})],
                              [("Nobody is keeping track.", {"size": 46, "bold": True, "colour": CORAL})]],
     spacing=1.0)
text(s, 0.8, 3.15, 7.3, 1.6,
     "Mauritius is ringed by about 150 km of fringing reef that protects the coast, feeds fishers and draws "
     "tourists. The people who see the damage first have nowhere to report it.",
     size=19, colour=FOAM, spacing=1.15)

cards = [
    ("Marine heatwaves", "Mass coral bleaching in 1998, 2016 and the 2023-24 global event", CORAL),
    ("Dumping and sargassum", "Rubbish on beaches and in rivers, seaweed piling up on the east coast", RED),
    ("Pollution", "The 2020 MV Wakashio spill at Pointe d'Esny showed how fast a lagoon can be hit", TEAL),
]
for i, (h, b, c) in enumerate(cards):
    y = 1.0 + i * 1.75
    box(s, 8.9, y, 3.85, 1.5, fill=RGBColor(0x0B, 0x16, 0x6E), shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    box(s, 8.9, y, 0.12, 1.5, fill=c)
    text(s, 9.2, y + 0.15, 3.4, 0.45, h, size=19, colour=WHITE, bold=True)
    text(s, 9.2, y + 0.6, 3.45, 0.85, b, size=14, colour=FOAM, spacing=1.05)

box(s, 0.8, 5.0, 7.3, 1.55, fill=RGBColor(0x0B, 0x16, 0x6E), shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
text(s, 1.05, 5.12, 6.9, 1.35,
     [[("Today: ", {"bold": True, "colour": CORAL}),
       ("a phone call, a Facebook post, a WhatsApp group. No map, no hotspots, no record of whether "
        "anyone responded or how long it took.", {"colour": WHITE})]], size=18, spacing=1.15)
footer(s, 1, dark=True)

# ---------------------------------------------------------------- slide 2: solution
s = prs.slides.add_slide(BLANK)
bg(s, SAND)
text(s, 0.6, 0.45, 12, 0.5, "THE SOLUTION", size=16, colour=OCEAN, bold=True)
text(s, 0.6, 0.85, 12.2, 1.0, "Every fisher, diver and beachgoer becomes a reef sensor",
     size=36, bold=True, colour=NAVY)
steps = [
    ("1", "Report", "in 30 seconds", "Photo + GPS from any phone, in English, French or Kreol. Each report earns Reef points.", "fa-camera"),
    ("2", "Check", "with AI", "OCI Vision labels the photo, suggests a severity and flags photos that don't match.", ""),
    ("3", "Warn", "before bleaching", "NOAA satellite heat stress every 6 h, plus a live 0-100 Reef Health Score per site.", ""),
    ("4", "Act", "against the clock", "Severe reports alert the right team with a 24 or 72 h countdown until action.", ""),
    ("5", "Measure", "the impact", "A public dashboard shows reef monitored, response time and waste removed.", ""),
]
w, gap, x0, y0 = 2.3, 0.18, 0.6, 2.2
for i, (n, h1, h2, body, _) in enumerate(steps):
    x = x0 + i * (w + gap)
    box(s, x, y0, w, 3.55, fill=WHITE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    c = box(s, x + 0.25, y0 + 0.3, 0.75, 0.75, fill=OCEAN if i < 4 else CORAL, shape=MSO_SHAPE.OVAL)
    tf = c.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = n
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(24), True, WHITE
    text(s, x + 0.22, y0 + 1.2, w - 0.4, 0.5, h1, size=24, bold=True, colour=NAVY)
    text(s, x + 0.22, y0 + 1.65, w - 0.4, 0.4, h2, size=15, colour=OCEAN, bold=True)
    text(s, x + 0.22, y0 + 2.1, w - 0.4, 1.4, body, size=14, colour=GREY, spacing=1.1)
    if i < 4:
        a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + w - 0.02), Inches(y0 + 0.55), Inches(0.22), Inches(0.3))
        a.fill.solid()
        a.fill.fore_color.rgb = TEAL
        a.line.fill.background()

text(s, 0.6, 6.05, 1.6, 0.45, "Built for:", size=15, colour=GREY, bold=True)
xx = 1.85
for lbl, col, ww in [("Fishers", OCEAN, 1.15), ("Divers", TEAL, 1.05), ("Beachgoers", CORAL, 1.45),
                     ("NGOs", NAVY, 0.95), ("Ministry officers", RED, 1.95)]:
    tag(s, xx, 6.06, lbl, fill=col, w=ww)
    xx += ww + 0.15
text(s, 9.0, 6.08, 3.8, 0.4, "English · Français · Kreol. No app store.", size=14, colour=GREY, align=PP_ALIGN.RIGHT)
footer(s, 2)

# ---------------------------------------------------------------- slide 3: live demo
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
box(s, 0, 0, 13.333, 7.5, fill=SAND)
s.shapes.add_picture(os.path.join(IMG, "time_machine.png"), Inches(6.45), Inches(1.6), width=Inches(6.6))
tag(s, 0.6, 0.5, "LIVE DEMO", fill=RED, w=1.75)
text(s, 0.6, 1.1, 5.9, 1.4, "From a phone on the beach to a hotspot on the map",
     size=32, bold=True, colour=NAVY, spacing=1.0)
demo = [
    ("Lagoon Today", "A Mahebourg fisher opens today's bulletin: Blue Bay is Avoid, Ile aux Aigrettes 3 km away is fine. One tap sends it to the village WhatsApp group in Kreol."),
    ("Time Machine", "Press Play: three years of real NOAA heat turn the reefs red, then look 12 weeks ahead."),
    ("Report", "A teammate reports a severe problem here in Kreol, with GPS and a photo, and earns Reef points."),
    ("AI + alert", "OCI Vision tags the photo, an alert lands on the officer console with its countdown, and that reef's Lagoon Today verdict updates."),
]
for i, (h, b) in enumerate(demo):
    y = 2.75 + i * 0.98
    c = box(s, 0.6, y + 0.05, 0.5, 0.5, fill=OCEAN, shape=MSO_SHAPE.OVAL)
    p = c.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = str(i + 1)
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(16), True, WHITE
    text(s, 1.3, y, 5.1, 0.95, [[(h + ". ", {"bold": True, "colour": NAVY}), (b, {"colour": GREY})]],
         size=16, spacing=1.08)
text(s, 0.6, 6.55, 5.9, 0.4, "Reef Time Machine, live: real NOAA data, week of 14 Apr 2025, all 17 reefs at risk.",
     size=12, colour=GREY)
footer(s, 3)

# ---------------------------------------------------------------- slide 4: impact
s = prs.slides.add_slide(BLANK)
bg(s, NAVY)
text(s, 0.6, 0.45, 12, 0.5, "MEASURABLE IMPACT", size=16, colour=TEAL, bold=True)
text(s, 0.6, 0.85, 12.2, 0.9, "What gets measured gets protected", size=36, bold=True, colour=WHITE)
kpis = [("3,218 ha", "reef and lagoon monitored"), ("14 wks", "warning before bleaching (NOAA, today)"),
        ("91%", "severe reports answered on time"), ("57 t", "waste and sargassum removed")]
for i, (v, l) in enumerate(kpis):
    x = 0.6 + (i % 2) * 3.05
    y = 2.0 + (i // 2) * 1.85
    box(s, x, y, 2.85, 1.65, fill=RGBColor(0x0B, 0x16, 0x6E), shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    text(s, x + 0.2, y + 0.18, 2.5, 0.75, v, size=36, bold=True, colour=CORAL if i == 1 else TEAL)
    text(s, x + 0.2, y + 0.98, 2.5, 0.6, l, size=15, colour=FOAM)

box(s, 6.95, 2.0, 5.8, 3.5, fill=WHITE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
s.shapes.add_picture(os.path.join(IMG, "response_trend.png"), Inches(7.15), Inches(2.12), width=Inches(5.4))
text(s, 6.95, 5.6, 5.8, 0.5, [[("Response time: 58 h → 15 h ", {"bold": True, "colour": WHITE}),
                               ("as the loop between citizens and responders closes", {"colour": FOAM})]],
     size=15)
text(s, 0.6, 5.85, 6.0, 0.4, "6-MONTH PILOT TARGETS", size=14, bold=True, colour=TEAL)
text(s, 0.6, 6.2, 6.2, 0.7, "300 reporters · 3 districts · response under 24 h · 80% of threats resolved",
     size=15, colour=WHITE)
tag(s, 9.75, 6.2, "SDG 14 · Life Below Water", fill=OCEAN, w=3.0)
text(s, 6.95, 6.65, 5.8, 0.35, "Figures from the prototype's synthetic demo data; computed live in the app.",
     size=11, colour=FOAM)
footer(s, 4, dark=True)

# ---------------------------------------------------------------- slide 5: tech + next steps
s = prs.slides.add_slide(BLANK)
bg(s, SAND)
text(s, 0.6, 0.45, 12, 0.5, "BUILT ON ORACLE · READY TO SCALE", size=16, colour=OCEAN, bold=True)
text(s, 0.6, 0.85, 12.2, 0.9, "Low cost to run, and ready for a pilot now", size=36, bold=True, colour=NAVY)

arch = [("Citizen's phone", ["Web app (PWA)", "GPS + camera"], TEAL),
        ("Oracle APEX", ["Report form", "Lagoon Today", "Map + dashboard", "Reef Life + restoration", "Reef Guardians", "Ask ReefWatch"], OCEAN),
        ("Autonomous Database", ["Always Free on OCI", "Health score", "Alerts + jobs"], NAVY),
        ("OCI Vision + NOAA", ["AI photo triage", "Satellite heat stress"], CORAL)]
for i, (h, b, c) in enumerate(arch):
    x = 0.6 + i * 1.62
    y = 2.05
    box(s, x, y, 1.42, 2.3, fill=c, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    text(s, x + 0.08, y + 0.18, 1.26, 0.75, h, size=15, bold=True, colour=WHITE, align=PP_ALIGN.CENTER, spacing=1.0)
    text(s, x + 0.08, y + 1.0, 1.26, 1.2, b, size=11.5, colour=WHITE, align=PP_ALIGN.CENTER, spacing=1.05)
text(s, 0.6, 4.55, 6.3, 1.4,
     [[("Why it works: ", {"bold": True, "colour": NAVY}),
       ("everything runs inside one Autonomous Database: site linking, health scores, NOAA downloads, "
        "OCI Vision calls (no keys stored) and response clocks. No extra servers, and it costs nothing on OCI Always Free.",
        {"colour": GREY})]], size=15, spacing=1.12)

box(s, 7.35, 2.05, 5.4, 3.9, fill=WHITE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
text(s, 7.65, 2.2, 4.9, 0.5, "Next steps", size=20, bold=True, colour=NAVY)
road = [("Q1 2027", "Pilot with a reef NGO and the Mahébourg and Blue Bay fishing communities"),
        ("Q2 2027", "Ministry dashboard; WhatsApp and SMS reporting for people without data plans"),
        ("Q3 2027", "Roll out nationwide, then to Rodrigues and the outer islands"),
        ("Later", "Share the platform with other island states in the Indian Ocean")]
for i, (when, what) in enumerate(road):
    y = 2.8 + i * 0.77
    tag(s, 7.65, y, when, fill=OCEAN if i < 3 else CORAL, w=1.2)
    text(s, 9.0, y - 0.04, 3.6, 0.75, what, size=13.5, colour=GREY, spacing=1.05)

box(s, 0.6, 6.05, 12.15, 0.8, fill=NAVY, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.15)
text(s, 0.9, 6.1, 11.6, 0.7,
     [[("Our ask: ", {"bold": True, "colour": CORAL}),
       ("help us pilot ReefWatch with one coastal community and one NGO, and let the island watch its own reef.",
        {"colour": WHITE})]], size=17, anchor=MSO_ANCHOR.MIDDLE)
footer(s, 5)

prs.save(OUT)
print("saved", OUT)
