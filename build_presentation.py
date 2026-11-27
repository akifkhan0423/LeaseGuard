import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

DIR = r"C:\Users\Akif Khan\OneDrive\Desktop\LeaseGuard_50pct_Development"
OUTPUT_PPTX = os.path.join(DIR, "LeaseGuard_Capstone_Phase1_Presentation.pptx")
LOGO_PATH = os.path.join(DIR, "pes_logo.png")

# Palette matching sample PPT exactly
PES_BLUE = RGBColor(2, 136, 209)       # #0288d1 (Header pill & footer seg 1)
PES_GOLD = RGBColor(255, 179, 0)      # #ffb300 (Footer seg 2)
PES_ORANGE = RGBColor(251, 140, 0)    # #fb8c00 (Footer seg 3)
PES_CORAL = RGBColor(230, 81, 0)      # #e65100 (Footer seg 4)
NAVY_TITLE = RGBColor(13, 35, 58)     # #0d233a (Primary title)
DARK_TEXT = RGBColor(30, 41, 59)      # #1e293b (Body text)
MUTED_TEXT = RGBColor(100, 116, 139)  # #64748b (Secondary text)
CARD_BG = RGBColor(240, 247, 252)     # #f0f7fc (Soft card background)
CARD_BORDER = RGBColor(186, 230, 253) # #bae6fd (Soft card border)
GREEN_BADGE = RGBColor(46, 125, 50)   # #2e7d32 (Completed / Pass)
ORANGE_BADGE = RGBColor(230, 81, 0)   # #e65100 (Planned / Difference)
WHITE = RGBColor(255, 255, 255)
LIGHT_GRAY = RGBColor(248, 250, 252)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

def add_footer(slide):
    """Adds the 4-segment colored PES footer bar."""
    seg_w = Inches(3.333)
    seg_h = Inches(0.42)
    top_y = Inches(7.08)
    
    segments = [
        ("PES University", PES_BLUE),
        ("Department of CA", PES_GOLD),
        ("Semester III", PES_ORANGE),
        ("Capstone Project - Phase 1", PES_CORAL)
    ]
    for i, (text, color) in enumerate(segments):
        left_x = seg_w * i
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left_x, top_y, seg_w, seg_h)
        shape.fill.solid()
        shape.fill.fore_color.rgb = color
        shape.line.color.rgb = color
        tf = shape.text_frame
        tf.text = text
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.font.name = "Segoe UI"

def add_header(slide, pill_text, sub_title=""):
    """Adds top-left pill badge, top-right logo, and content subtitle."""
    # Header Pill Badge
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(0.35), Inches(3.2), Inches(0.55))
    pill.fill.solid()
    pill.fill.fore_color.rgb = PES_BLUE
    pill.line.color.rgb = PES_BLUE
    tf = pill.text_frame
    tf.text = pill_text
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.font.name = "Segoe UI"
    
    # PES Logo
    if os.path.exists(LOGO_PATH):
        slide.shapes.add_picture(LOGO_PATH, Inches(12.1), Inches(0.28), height=Inches(0.72))
        
    # Content Subtitle below pill
    if sub_title:
        txBox = slide.shapes.add_textbox(Inches(0.6), Inches(1.0), Inches(11.5), Inches(0.45))
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = sub_title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = NAVY_TITLE
        p.font.name = "Segoe UI"

def add_card(slide, left, top, width, height, bg_color=CARD_BG, border_color=CARD_BORDER):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1.5)
    return card

def add_badge(slide, left, top, text, bg_color=PES_BLUE, width=Inches(1.2), height=Inches(0.32)):
    b = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    b.fill.solid()
    b.fill.fore_color.rgb = bg_color
    b.line.color.rgb = bg_color
    tf = b.text_frame
    tf.text = text
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(9.5)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.font.name = "Segoe UI"
    return b

print("Setup helper functions complete.")
