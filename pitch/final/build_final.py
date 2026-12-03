"""Build the official 5-slide ReefWatch deck with editable text.

Structure follows the Island Innovation Challenge 2026 guidelines:
1 Overview (45s) · 2 Problem (1m) · 3 Solution + demo (1m + 2m30)
4 Innovation & Impact (1m15) · 5 Next steps (30s)

Usage: python3 build_final.py OUT.pptx
"""
import json, sys
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

HERE = Path(__file__).parent
IMG = HERE.parent / "deck" / "img"
NOTES = json.loads((HERE / "notes.json").read_text())

PAPER = RGBColor(0xF3, 0xEA, 0xDA)
INK = RGBColor(0x0B, 0x1F, 0x2A)
OCEAN = RGBColor(0x0E, 0x7C, 0x86)
CORAL = RGBColor(0xC8, 0x37, 0x2D)
SUN = RGBColor(0xD9, 0x95, 0x2B)
GO = RGBColor(0x2A, 0x8C, 0x6A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CARD = RGBColor(0xFB, 0xF6, 0xEC)
MUTED = RGBColor(0x4A, 0x5A, 0x63)
SERIF, SANS = "Georgia", "Calibri"
URL = "https://g2d1f8394daf93d-reefwatch.adb.eu-frankfurt-1.oraclecloudapps.com/ords/r/reefwatch/reefwatch-mauritius/home"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def text(slide, x, y, w, h, runs, size=16, font=SANS, color=INK, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0):
    """runs: str, or list of paragraphs; a paragraph is str or list of (text, opts)."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    paras = runs if isinstance(runs, list) else [runs]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        para.line_spacing = spacing
        segs = p if isinstance(p, list) else [(p, {})]
        for seg, o in segs:
            r = para.add_run()
            r.text = seg
            f = r.font
            f.name = o.get("font", font)
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.italic = o.get("italic", False)
            f.color.rgb = o.get("color", color)
        if isinstance(p, list) and p and "space" in p[0][1]:
            para.space_before = Pt(p[0][1]["space"])
    return tb


def box(slide, x, y, w, h, fill=CARD, line=INK, width=1.5, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line; s.line.width = Pt(width)
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.08
    s.text_frame.text = ""
    return s


def pic(slide, name, x, y, w=None, h=None):
    path = IMG / name
    iw, ih = Image.open(path).size
    if w and not h:
        h = w * ih / iw
    elif h and not w:
        w = h * iw / ih
    p = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    p.line.color.rgb = INK; p.line.width = Pt(1.5)
    return p


def frame(n, kicker, title, timing):
    s = prs.slides.add_slide(BLANK)
    bg = s.background.fill; bg.solid(); bg.fore_color.rgb = PAPER
    box(s, 0, 0, 13.333, 0.12, fill=OCEAN, line=None, shape=MSO_SHAPE.RECTANGLE)
    text(s, 0.6, 0.32, 9.5, 0.35, kicker.upper(), size=12, color=OCEAN, bold=True)
    text(s, 10.2, 0.32, 2.55, 0.35, f"{n} / 5  ·  {timing}", size=12, color=MUTED, align=PP_ALIGN.RIGHT)
    if title:
        text(s, 0.6, 0.62, 12.1, 1.0, title, size=26, font=SERIF, bold=True)
    text(s, 0.6, 7.08, 12.1, 0.3, "ReefWatch Mauritius  ·  Backprop Pirates  ·  Island Innovation Challenge 2026",
         size=10, color=MUTED)
    s.notes_slide.notes_text_frame.text = NOTES[n - 1]
    return s


def sdg(slide, x, y, num, label, color, w=1.9, h=0.62):
    b = box(slide, x, y, w, h, fill=color, line=None)
    text(slide, x + 0.08, y + 0.02, w - 0.16, h - 0.04,
         [[(f"SDG {num}  ", {"bold": True, "size": 15}), (label, {"size": 12})]],
         color=WHITE, anchor=MSO_ANCHOR.MIDDLE)


def bullets(slide, x, y, w, h, items, size=15, head=None, head_color=OCEAN, gap=5):
    paras = []
    if head:
        paras.append([(head, {"bold": True, "size": size + 2, "color": head_color})])
    for it in items:
        if isinstance(it, tuple):
            b, rest = it
            paras.append([("• " + b, {"bold": True, "space": gap}), (rest, {})])
        else:
            paras.append([("• " + it, {"space": gap})])
    return text(slide, x, y, w, h, paras, size=size)


# ---------------- Slide 1: Project overview (45s) ----------------
s = frame(1, "Island Innovation Challenge 2026  ·  Track: Ocean conservation & climate resilience",
          None, "45 s")
text(s, 0.6, 0.75, 7.6, 0.9, "ReefWatch Mauritius", size=38, font=SERIF, bold=True)
text(s, 0.6, 1.65, 7.4, 1.2,
     "“In April 2025 our reefs hit NOAA’s highest bleaching alert. The fishers and swimmers who saw it first had nowhere to report it.”",
     size=19, font=SERIF, color=CORAL)
text(s, 0.6, 2.85, 7.4, 1.3,
     [[("ReefWatch ", {"bold": True}),
       ("turns everyone on the lagoon into a reef sensor. A phone app to check each reef daily, report damage "
        "with a photo in 30 seconds (English, French or Kreol), and warn officers early, with satellite heat data "
        "and AI photo checks. Live today on Oracle APEX and Autonomous Database.", {})]], size=16)
text(s, 0.6, 4.25, 7.4, 0.35, "Sustainable Development Goals", size=13, bold=True, color=OCEAN)
sdg(s, 0.6, 4.62, 14, "Life Below Water", RGBColor(0x1F, 0x7F, 0xB8), w=2.35)
sdg(s, 3.05, 4.62, 13, "Climate Action", RGBColor(0x3F, 0x7E, 0x44), w=2.25)
sdg(s, 5.4, 4.62, 11, "Sustainable Communities", RGBColor(0xE5, 0x9A, 0x2B), w=2.6)
# team card (placeholders to fill)
box(s, 0.6, 5.45, 7.4, 1.5, fill=CARD)
text(s, 0.8, 5.52, 7.0, 1.4,
     [[("Team Backprop Pirates  ·  ", {"bold": True, "size": 15}), ("Middlesex University Mauritius", {"size": 15, "color": OCEAN})],
      [("Biraj Jeebun", {"bold": True, "size": 13, "space": 6}), (" – Team leader, backend developer     ", {"size": 13}), ("Ayush Mani Tripathi", {"bold": True, "size": 13}), (" – Frontend developer", {"size": 13})],
      [("Asmi Patil", {"bold": True, "size": 13, "space": 3}), (" – Research expert     ", {"size": 13}), ("Rajeev Doobay Dookee", {"bold": True, "size": 13}), (" – Pitch and presentation developer", {"size": 13})]],
     size=13)
pic(s, "home.jpg", 8.35, 0.95, w=4.4)
pic(s, "lagoon.jpg", 8.35, 3.15, w=4.4)
text(s, 8.35, 5.3, 4.4, 1.6,
     [[("Check  ·  Report  ·  Warn  ·  Act", {"bold": True, "size": 16, "color": OCEAN})],
      [("17 reefs scored  ·  3 languages  ·  live on Oracle Cloud", {"size": 13, "space": 4, "color": MUTED})]],
     align=PP_ALIGN.CENTER)

# ---------------- Slide 2: Problem (1 min) ----------------
s = frame(2, "Problem statement", "Our reef is our coastline, our food and our economy. Nobody is watching it closely enough.", "1 min")
box(s, 0.6, 1.75, 3.6, 2.35, fill=CORAL, line=None)
text(s, 0.75, 1.85, 3.3, 2.2,
     [[("17.2", {"size": 54, "bold": True, "font": SERIF})],
      [("°C-weeks of heat stress around Mauritius, April 2025: NOAA Alert Level 4, severe bleaching", {"size": 14})],
      [("Source: NOAA Coral Reef Watch", {"size": 10, "italic": True, "space": 6})]], color=WHITE)
bullets(s, 4.5, 1.7, 4.3, 2.6, [
    ("~150 km fringing reef ", "protects the coast, feeds fishers, and brings the tourists."),
    ("2020 Wakashio oil spill ", "showed how fast one lagoon (Mahébourg, Blue Bay) can be hit."),
    ("Every day: ", "sewage, dumping, sargassum, illegal nets."),
    ("Today: ", "a phone call or a WhatsApp group. Nothing is mapped, recorded or followed up."),
], head="What is happening", size=14)
bullets(s, 9.1, 1.7, 3.7, 2.6, [
    "No budget for sensor networks or patrol fleets.",
    "Tourism and fishing depend on a healthy reef.",
    "Climate hits small islands first and hardest.",
    "A small team must cover a long coastline.",
], head="Why it matters for a SIDS", head_color=CORAL, size=14)
box(s, 0.6, 4.6, 12.15, 1.9, fill=CARD)
text(s, 0.8, 4.7, 11.8, 0.4, "Who it is for", size=16, bold=True, color=OCEAN)
cols = [("Users (eyes on the water)", "Fishers, boat skippers, swimmers, divers and tourists"),
        ("Responders", "Fisheries and marine officers, Ministry of Blue Economy, marine NGOs"),
        ("Beneficiaries", "Coastal communities, tourism operators, everyone who depends on the lagoon")]
for i, (h, b) in enumerate(cols):
    x = 0.8 + i * 4.0
    text(s, x, 5.15, 3.8, 1.3, [[(h, {"bold": True, "size": 15})], [(b, {"size": 14, "space": 4})]])

# ---------------- Slide 3: Solution & approach (1 min + 2:30 demo) ----------------
s = frame(3, "Solution & approach  ·  then live demo", "One phone app, one Oracle database: check, report, warn, act.", "1 min + 2:30 demo")
steps = [("1 Check", "Lagoon Today: Go / Careful / Avoid for every reef, daily", GO),
         ("2 Report", "Photo + GPS in 30 s, in English, French or Kreol", OCEAN),
         ("3 Warn", "NOAA sea heat every 6 h → Reef Health Score 0–100", SUN),
         ("4 Act", "Officer queue, pre-checked by AI; severe = 24 h countdown", CORAL)]
for i, (h, b, c) in enumerate(steps):
    x = 0.6 + i * 3.06
    box(s, x, 1.6, 2.9, 1.05, fill=c, line=None)
    text(s, x + 0.1, 1.62, 2.7, 1.0, [[(h, {"bold": True, "size": 16})], [(b, {"size": 12})]], color=WHITE)
# architecture
text(s, 0.6, 2.8, 8.0, 0.35, "Architecture (all on Oracle Cloud, Frankfurt)", size=15, bold=True, color=OCEAN)
box(s, 0.6, 3.2, 1.75, 1.85, fill=CARD)
text(s, 0.65, 3.25, 1.65, 1.75, [[("Any phone", {"bold": True})], [("browser, installs like an app (PWA)", {"size": 12})]],
     size=14, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
box(s, 2.6, 3.2, 2.0, 1.85, fill=CARD, line=OCEAN, width=2.5)
text(s, 2.65, 3.25, 1.9, 1.75, [[("Oracle APEX 26.2", {"bold": True})], [("+ ORDS · 14 pages: map, report form, cards, chart, officer grid", {"size": 12})]],
     size=14, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
box(s, 4.85, 3.2, 3.75, 1.85, fill=CARD, line=OCEAN, width=2.5)
text(s, 4.95, 3.25, 3.55, 1.75,
     [[("Autonomous Database 26ai", {"bold": True})],
      [("Always Free · 16 tables · 8 PL/SQL packages (scores, verdicts, alerts)", {"size": 12})],
      [("DBMS_SCHEDULER: NOAA every 6 h, AI queue every 2 min", {"size": 12})]],
     size=14, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
for x in (2.38, 4.63):
    a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(3.98), Inches(0.2), Inches(0.3))
    a.fill.solid(); a.fill.fore_color.rgb = INK; a.line.fill.background()
svc = [("OCI Vision", "labels each photo (DBMS_CLOUD)"),
       ("OCI Generative AI", "Select AI: questions in plain words"),
       ("NOAA Coral Reef Watch", "heat feed (APEX_WEB_SERVICE)")]
for i, (h, b) in enumerate(svc):
    y = 3.2 + i * 0.63
    box(s, 8.85, y, 3.9, 0.56, fill=WHITE, line=INK, width=1)
    text(s, 8.92, y + 0.02, 3.8, 0.52, [[(h + "  ", {"bold": True, "size": 13}), (b, {"size": 11})]], anchor=MSO_ANCHOR.MIDDLE)
a = s.shapes.add_shape(MSO_SHAPE.LEFT_RIGHT_ARROW, Inches(8.62), Inches(3.98), Inches(0.22), Inches(0.3))
a.fill.solid(); a.fill.fore_color.rgb = INK; a.line.fill.background()
text(s, 0.6, 5.1, 8.0, 0.3, "IAM resource principal: the database calls OCI AI with no API keys stored anywhere.", size=12, color=MUTED)
# why oracle
box(s, 0.6, 5.45, 8.0, 1.55, fill=INK, line=None)
text(s, 0.8, 5.5, 7.65, 1.45,
     [[("Why Oracle, not a simpler stack? ", {"bold": True, "color": SUN, "size": 14})],
      [("A form plus a spreadsheet could collect reports, but it cannot score reefs, run scheduled jobs, check photos with AI "
        "or answer questions. That would need a server, API keys and glue code. On Oracle the database does all of it in one "
        "place, on the Always Free tier, and APEX let a student team build 14 pages in days.", {"size": 13})]],
     color=WHITE)
s.shapes.add_picture(str(IMG / "qr.png"), Inches(8.9), Inches(5.3), Inches(1.6), Inches(1.6))
text(s, 10.6, 5.3, 2.2, 1.7,
     [[("Live prototype", {"bold": True, "size": 15, "color": OCEAN})],
      [("Scan, or open:", {"size": 11, "space": 2})],
      [("g2d1f8394daf93d-reefwatch.adb.eu-frankfurt-1.oraclecloudapps.com/ords/r/reefwatch/reefwatch-mauritius/home", {"size": 8, "color": MUTED})]])

# ---------------- Slide 4: Innovation & impact (1:15) ----------------
s = frame(4, "Innovation & impact", "People, satellites and AI together, so the island acts earlier.", "1 min 15")
bullets(s, 0.6, 1.6, 6.0, 2.4, [
    ("vs WhatsApp groups and hotlines: ", "every report is mapped, recorded, AI-checked and tracked to a response."),
    ("vs global satellite maps: ", "NOAA heat is turned into a daily verdict per local reef, in Kreol too."),
    ("Accountability: ", "severe reports start a 24 h countdown that officers can see."),
    ("Runs anywhere: ", "any phone browser, no app store, near-zero running cost."),
], head="What is new", size=14)
text(s, 6.9, 1.6, 5.9, 0.4, "Expected impact", size=16, bold=True, color=OCEAN)
imp = [("Environmental", "Faster response to bleaching and pollution; a reef-by-reef record for planning", GO),
       ("Social", "Safer swimming and fishing; communities become reef guardians (points)", OCEAN),
       ("Economic", "Protects tourism and fishing income; almost free to run", SUN)]
for i, (h, b, c) in enumerate(imp):
    y = 2.05 + i * 0.68
    box(s, 6.9, y, 0.18, 0.58, fill=c, line=None, shape=MSO_SHAPE.RECTANGLE)
    text(s, 7.2, y, 5.6, 0.62, [[(h + ": ", {"bold": True}), (b, {})]], size=13, anchor=MSO_ANCHOR.MIDDLE)
# SDG contribution
box(s, 0.6, 4.2, 4.0, 2.75, fill=CARD)
text(s, 0.8, 4.27, 3.7, 2.6,
     [[("How it moves the SDGs", {"bold": True, "size": 15, "color": OCEAN})],
      [("SDG 14.1 / 14.2 ", {"bold": True, "space": 6}), ("spot pollution early and protect reef ecosystems", {})],
      [("SDG 13.1 ", {"bold": True, "space": 6}), ("early warning of heat stress makes coasts more resilient", {})],
      [("SDG 11 ", {"bold": True, "space": 6}), ("communities take part in looking after their own coast", {})]],
     size=13)
# indicators
box(s, 4.8, 4.2, 4.1, 2.75, fill=CARD)
text(s, 5.0, 4.27, 3.8, 2.6,
     [[("How we measure success (pilot targets)", {"bold": True, "size": 15, "color": OCEAN})],
      [("• 300 active reporters in 3 months", {"space": 6})],
      [("• Severe reports answered in under 24 h", {"space": 4})],
      [("• AI photo label agrees with officer in 8 of 10 cases", {"space": 4})],
      [("• 17 reefs with a daily verdict, every day", {"space": 4})],
      [("• Reports per month vs today’s hotline baseline", {"space": 4})]],
     size=13)
box(s, 9.1, 4.2, 3.65, 2.75, fill=CARD)
text(s, 9.3, 4.27, 3.35, 2.6,
     [[("Validation & assumptions", {"bold": True, "size": 15, "color": OCEAN})],
      [("3-month pilot in Mahébourg and Blue Bay with one NGO; officers confirm or correct every AI label; user survey at the end.", {"space": 6})],
      [("Assumes: mobile data on the coast, officers commit to triage, NOAA feed stays public.", {"space": 6, "italic": True, "color": MUTED})]],
     size=12)

# ---------------- Slide 5: Next steps & closing (30s) ----------------
s = frame(5, "Next steps & closing", "Built for one small island, ready for many.", "30 s")
road = [("Q1 2027", "Pilot: Mahébourg & Blue Bay, 300 reporters, one NGO"),
        ("Q2 2027", "Ministry dashboard; reporting by WhatsApp and SMS"),
        ("Q3 2027", "Whole island and Rodrigues, then other SIDS")]
for i, (q, d) in enumerate(road):
    x = 0.6 + i * 4.1
    box(s, x, 1.65, 3.9, 1.35, fill=CARD)
    text(s, x + 0.15, 1.7, 3.6, 1.25, [[(q, {"bold": True, "size": 17, "color": OCEAN})], [(d, {"size": 14, "space": 4})]])
bullets(s, 0.6, 3.25, 6.0, 2.0, [
    ("Scales: ", "add a reef or a language as data, no new code. Any SIDS with reefs can reuse it."),
    ("Sustainable: ", "database, APEX and ORDS on Always Free; AI is pay per call."),
], head="Scale and sustainability", size=14)
bullets(s, 6.9, 3.25, 5.9, 2.0, [
    "One coastal community and one marine NGO to run the pilot",
    "Access for fisheries / Ministry officers to triage reports",
    "Oracle Cloud credits for Vision and Generative AI",
], head="What we need", head_color=CORAL, size=14)
box(s, 0.6, 5.35, 9.9, 1.6, fill=INK, line=None)
text(s, 0.85, 5.4, 9.4, 1.5,
     [[("Let the island watch its own reef.", {"font": SERIF, "bold": True, "size": 30, "color": WHITE})],
      [("ReefWatch is live today. Scan the code and try it.", {"size": 15, "color": SUN, "space": 4})]],
     anchor=MSO_ANCHOR.MIDDLE)
s.shapes.add_picture(str(IMG / "qr.png"), Inches(10.85), Inches(5.3), Inches(1.7), Inches(1.7))

out = sys.argv[1] if len(sys.argv) > 1 else "ReefWatch_Final.pptx"
prs.save(out)
print("saved", out)
