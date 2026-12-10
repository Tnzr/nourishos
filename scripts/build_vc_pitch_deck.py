from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "presentation" / "NourishOS-VC-Conference-Pitch-Deck.pptx"
TECH_CREST = ROOT / "brand" / "Pioneer_Innovations_Tech_Crest.png"

SLIDE_W = 13.333
SLIDE_H = 7.5

C = {
    "bg": RGBColor(12, 27, 22),
    "panel": RGBColor(22, 45, 37),
    "panel2": RGBColor(31, 59, 49),
    "ink": RGBColor(245, 243, 232),
    "muted": RGBColor(174, 193, 181),
    "dim": RGBColor(118, 143, 130),
    "green": RGBColor(20, 160, 138),
    "green_dark": RGBColor(14, 124, 102),
    "lime": RGBColor(176, 218, 92),
    "orange": RGBColor(230, 154, 60),
    "blue": RGBColor(86, 169, 213),
    "red": RGBColor(226, 100, 93),
    "white": RGBColor(255, 255, 255),
    "paper": RGBColor(248, 246, 238),
    "dark_text": RGBColor(19, 47, 38),
    "line": RGBColor(61, 89, 76),
}

FONT = "Aptos"


def add_rect(slide, x, y, w, h, fill, line=None, radius=False, width=1.0):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line:
        shape.line.color.rgb = line
        shape.line.width = Pt(width)
    else:
        shape.line.fill.background()
    return shape


def add_line(slide, x1, y1, x2, y2, color=None, width=1.2):
    line = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    line.line.color.rgb = color or C["line"]
    line.line.width = Pt(width)
    return line


def add_text(
    slide,
    x,
    y,
    w,
    h,
    text,
    size=18,
    color=None,
    bold=False,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    font=FONT,
    italic=False,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.text = text
    for paragraph in tf.paragraphs:
        paragraph.alignment = align
        for run in paragraph.runs:
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.italic = italic
            run.font.name = font
            run.font.color.rgb = color or C["ink"]
    return box


def add_rich_text(slide, x, y, w, h, parts, size=18, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    for text, color, bold in parts:
        r = p.add_run()
        r.text = text
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = FONT
        r.font.color.rgb = color
    return box


def add_bullets(slide, x, y, w, h, bullets, size=17, gap=8, color=None, bullet_color=None):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, item in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = 1.05
        if isinstance(item, tuple):
            lead, rest = item
            r = p.add_run()
            r.text = "• " + lead
            r.font.bold = True
            r.font.size = Pt(size)
            r.font.name = FONT
            r.font.color.rgb = bullet_color or C["lime"]
            r2 = p.add_run()
            r2.text = rest
            r2.font.size = Pt(size)
            r2.font.name = FONT
            r2.font.color.rgb = color or C["ink"]
        else:
            p.text = "• " + item
            for run in p.runs:
                run.font.size = Pt(size)
                run.font.name = FONT
                run.font.color.rgb = color or C["ink"]
    return box


def add_kicker(slide, text):
    add_text(slide, 0.58, 0.28, 5.2, 0.25, text.upper(), 9.5, C["lime"], True)


def add_footer(slide, idx, source=None):
    add_line(slide, 0.55, 7.03, 12.78, 7.03, C["line"], 0.7)
    add_text(slide, 0.58, 7.12, 5.0, 0.18, "NourishOS · Pioneer Innovations Collective", 8.5, C["dim"])
    if source:
        add_text(slide, 5.45, 7.12, 6.9, 0.18, source, 7.3, C["dim"], align=PP_ALIGN.RIGHT)
    add_text(slide, 12.45, 7.12, 0.35, 0.18, f"{idx:02d}", 8.5, C["dim"], True, PP_ALIGN.RIGHT)


def add_title(slide, title, subtitle=None, idx=1, source=None):
    add_kicker(slide, "Venture capital conference")
    add_text(slide, 0.58, 0.58, 12.0, 0.66, title, 26, C["ink"], True)
    if subtitle:
        add_text(slide, 0.6, 1.24, 11.6, 0.32, subtitle, 13, C["muted"])
    add_footer(slide, idx, source)



def add_image_contain(slide, src, x, y, w, h, border=True):
    src = Path(src)
    if border:
        add_rect(slide, x - 0.04, y - 0.04, w + 0.08, h + 0.08, C["panel2"], C["line"], True, 0.8)
    im = Image.open(src)
    ratio = im.width / im.height
    box_ratio = w / h
    if ratio > box_ratio:
        ww = w
        hh = w / ratio
        xx = x
        yy = y + (h - hh) / 2
    else:
        hh = h
        ww = h * ratio
        xx = x + (w - ww) / 2
        yy = y
    return slide.shapes.add_picture(str(src), Inches(xx), Inches(yy), Inches(ww), Inches(hh))


def add_stat(slide, x, y, w, h, value, label, accent=None, note=None):
    add_rect(slide, x, y, w, h, C["panel"], C["line"], True, 0.8)
    add_text(slide, x + 0.18, y + 0.18, w - 0.36, 0.48, value, 27, accent or C["lime"], True)
    add_text(slide, x + 0.18, y + 0.72, w - 0.36, 0.48, label, 11.5, C["ink"], True)
    if note:
        add_text(slide, x + 0.18, y + h - 0.38, w - 0.36, 0.22, note, 8.5, C["muted"])


def add_pill(slide, x, y, w, text, fill=None, color=None):
    add_rect(slide, x, y, w, 0.34, fill or C["panel2"], None, True)
    add_text(slide, x + 0.08, y + 0.075, w - 0.16, 0.18, text, 9, color or C["ink"], True, PP_ALIGN.CENTER)


def add_notes(slide, notes):
    try:
        slide.notes_slide.notes_text_frame.text = notes
    except Exception:
        pass


def new_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = C["bg"]
    return slide


def build():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)

    # 1 — Title
    s = new_slide(prs)
    add_rect(s, 0, 0, 13.333, 7.5, C["bg"])
    s.shapes.add_picture(str(TECH_CREST), Inches(0.52), Inches(0.43), Inches(0.68), Inches(0.68))
    add_text(s, 1.35, 0.57, 4.3, 0.3, "PIONEER INNOVATIONS COLLECTIVE", 10, C["muted"], True)
    add_text(s, 0.62, 1.35, 6.1, 0.8, "NourishOS", 46, C["ink"], True)
    add_text(s, 0.65, 2.14, 5.95, 0.74, "Food Sovereignty Intelligence Platform", 22, C["lime"], True)
    add_text(
        s,
        0.66,
        2.94,
        5.6,
        0.82,
        "Turning fragmented public data into investable community development plans.",
        18,
        C["muted"],
    )
    add_pill(s, 0.66, 4.0, 2.55, "Winner · 305 Hackathon", C["green_dark"], C["white"])
    add_pill(s, 3.34, 4.0, 2.25, "Miami-Dade MVP live", C["panel2"], C["ink"])
    add_image_contain(
        s,
        ROOT / "assets/screenshots/map_default_cdp.png",
        6.65,
        1.0,
        6.1,
        5.45,
    )
    add_text(
        s,
        0.66,
        6.68,
        5.9,
        0.28,
        "Bryan Garcia Rodriguez · Founder, Pioneer Innovations Collective",
        10.5,
        C["dim"],
    )
    add_notes(
        s,
        "NourishOS is the food-sovereignty intelligence venture inside Pioneer Innovations Collective. The pitch: fragmented public evidence becomes a map, qualified development leads, and review-ready action packets. The MVP won the December 305 Hackathon and is already implemented, not just a concept.",
    )

    # 2 — Problem
    s = new_slide(prs)
    add_title(s, "Food insecurity is spatial; planning evidence is fragmented", "The data exists; the decision workflow does not.", 2, "Source: USDA ERS household food security, 2024")
    add_stat(s, 0.62, 1.75, 3.25, 1.55, "13.7%", "of U.S. households food insecure in 2024", C["orange"], "18.3M households")
    add_stat(s, 0.62, 3.48, 3.25, 1.55, "$1,834", "higher annual health expenditure association", C["blue"], "Associational, not causal")
    add_bullets(
        s,
        4.25,
        1.7,
        4.2,
        3.8,
        [
            ("Fragmented inputs: ", "USDA, Census, CDC, FEMA and retailer data use different geographies and vintages."),
            ("Descriptive tools: ", "atlases show need but stop before prioritized intervention planning."),
            ("Manual coordination: ", "grant, budget and development proposals are assembled across spreadsheets and PDFs."),
            ("Community exclusion: ", "residents see deficit maps rather than assets, choices and organizing pathways."),
        ],
        15.5,
        10,
    )
    x0 = 8.82
    labels = ["USDA", "Census", "CDC", "FEMA", "Retailers", "Local assets"]
    for i, label in enumerate(labels):
        add_pill(s, x0 + (i % 2) * 1.75, 1.65 + (i // 2) * 0.67, 1.55, label, C["panel2"], C["muted"])
    add_line(s, 9.72, 3.55, 9.72, 4.05, C["orange"], 2)
    add_rect(s, 8.7, 4.08, 3.65, 1.22, C["panel"], C["orange"], True, 1.2)
    add_text(s, 8.93, 4.32, 3.18, 0.32, " fragmented evidence", 15, C["orange"], True, PP_ALIGN.CENTER)
    add_text(s, 8.93, 4.73, 3.18, 0.38, "slow grants · weak prioritization · missed investment", 9.5, C["muted"], align=PP_ALIGN.CENTER)
    add_notes(
        s,
        "The core pain is not the absence of public data. It is fragmentation and translation failure. Officials and community organizations must convert differently geocoded public datasets into defensible grant, budget and economic-development decisions. Existing atlases describe need, but do not produce costed, coordinated action.",
    )

    # 3 — Why now / market pull
    s = new_slide(prs)
    add_title(s, "Why now: public ROI pressure meets evidence-driven funding", "Food, health, resilience and economic-development budgets are converging.", 3, "Sources: U.S. Census of Governments; USDA AMS/NIFA program guidance")
    add_stat(s, 0.62, 1.66, 3.75, 1.42, "91K+", "local governments in the United States", C["lime"], "2025 Census of Governments")
    add_stat(s, 4.78, 1.66, 3.75, 1.42, "$500K", "max USDA LFPP implementation award", C["green"], "Planning awards: $25K–$100K")
    add_stat(s, 8.94, 1.66, 3.75, 1.42, "$400K", "max USDA NIFA CFP award", C["orange"], "Estimated program funding: $4.8M")
    add_bullets(
        s,
        0.78,
        3.55,
        5.5,
        2.2,
        [
            ("Grant evidence burden: ", "programs require needs assessment, feasibility, coordination and measurable outcomes."),
            ("Climate and resilience pressure: ", "food access must be planned alongside hurricane, flood and supply-chain risk."),
            ("AI is finally useful — if constrained: ", "governments need auditable evidence, not generic chatbot output."),
        ],
        16,
        10,
    )
    add_rect(s, 7.05, 3.45, 5.35, 1.95, C["panel"], C["line"], True)
    add_text(s, 7.36, 3.73, 4.75, 0.36, "Market formation thesis", 19, C["ink"], True)
    add_text(
        s,
        7.36,
        4.18,
        4.68,
        0.84,
        "NourishOS starts in food sovereignty because the need is urgent, spatially measurable and grant-aligned — then expands into broader community economic-development intelligence.",
        13.2,
        C["muted"],
    )
    add_notes(
        s,
        "This is not presented as a fully quantified TAM. The honest investor framing is market formation: tens of thousands of local governments, plus nonprofits and funders, face recurring evidence, grant and coordination work. Food sovereignty is a focused wedge with visible public funding demand and measurable outcomes.",
    )

    # 4 — Solution
    s = new_slide(prs)
    add_title(s, "NourishOS converts evidence into coordinated action", "A decision-support network — not another static dashboard.", 4)
    steps = [
        ("Evidence", "public data +\nsource lineage", C["blue"]),
        ("Signals", "transparent\nderived indicators", C["green"]),
        ("Leads", "need × opportunity\n× population", C["orange"]),
        ("Plans", "investment thesis +\nscenario comparison", C["lime"]),
        ("Action", "outreach, petitions,\nQR intake", C["red"]),
    ]
    x = 0.75
    for i, (title, body, accent) in enumerate(steps):
        add_rect(s, x, 1.75, 2.12, 1.6, C["panel"], accent, True, 1.2)
        add_text(s, x + 0.16, 1.94, 1.8, 0.32, title, 18, accent, True, PP_ALIGN.CENTER)
        add_text(s, x + 0.17, 2.4, 1.78, 0.52, body, 11.5, C["muted"], align=PP_ALIGN.CENTER)
        if i < len(steps) - 1:
            add_line(s, x + 2.12, 2.55, x + 2.47, 2.55, C["dim"], 1.6)
        x += 2.47
    add_image_contain(
        s,
        ROOT / "assets/screenshots/outreach_packet_ui.png",
        0.82,
        3.75,
        7.0,
        2.75,
    )
    add_bullets(
        s,
        8.25,
        3.82,
        4.1,
        2.3,
        [
            ("Same evidence pack, ", "different outputs for residents, nonprofits, planners and state officials."),
            ("Human-review gate ", "before external contact, distribution or petition submission."),
            ("Original indicators stay visible ", "beside derived scores, missingness and source vintages."),
        ],
        15.5,
        9,
    )
    add_notes(
        s,
        "The product workflow moves from public evidence to transparent signals, ranked leads, investable plans and review-gated activation. The key design choice is that community action artifacts are prepared by the system but remain reviewable by people before any external use.",
    )

    # 5 — Product proof
    s = new_slide(prs)
    add_title(s, "Working MVP: tract intelligence to outreach packet", "Implemented Miami-Dade prototype with real public-data extract.", 5)
    add_image_contain(s, ROOT / "assets/screenshots/map_default_cdp.png", 0.65, 1.58, 6.0, 3.8)
    add_image_contain(s, ROOT / "assets/screenshots/leads_tab_verified.png", 6.9, 1.58, 5.8, 3.8)
    metrics = [("706", "real census tracts"), ("7", "derived layers"), ("12", "ranked leads"), ("46/46", "backend tests passed")]
    x = 0.72
    for val, label in metrics:
        add_rect(s, x, 5.68, 2.85, 0.86, C["panel"], C["line"], True)
        add_text(s, x + 0.16, 5.84, 0.9, 0.28, val, 18, C["lime"], True)
        add_text(s, x + 1.08, 5.88, 1.55, 0.2, label, 9.8, C["muted"])
        x += 3.05
    add_notes(
        s,
        "The proof is implemented software: 706 Miami-Dade census tracts, seven transparent derived layers, ranked development leads, evidence panels, outreach packet generation and a validated backend test suite. Demo mode is honestly labeled when using the frozen extract rather than live Snowflake.",
    )

    # 6 — Architecture / defensibility
    s = new_slide(prs)
    add_title(s, "The defensible asset is the governed evidence workflow", "Reusable data contracts, transparent scoring and review-gated activation compound with every pilot.", 6)
    add_image_contain(s, ROOT / "assets/diagrams/evidence-ai-loop.png", 0.62, 1.52, 6.35, 4.65)
    add_bullets(
        s,
        7.45,
        1.58,
        4.8,
        4.45,
        [
            ("Data contracts: ", "GEOID-keyed lineage, source vintages, missingness and feature definitions are reusable across regions."),
            ("Transparent methods: ", "weights, normalization and uncertainty are visible enough for public-sector challenge."),
            ("Evidence-bound AI: ", "local Gemma path validated; deterministic fallback is explicitly labeled, never disguised."),
            ("Activation graph: ", "institutions, organizers, petitions, QR intake and campaign artifacts create workflow stickiness."),
            ("Governance by design: ", "operational activity and security-sensitive audit concepts stay separate."),
        ],
        15.3,
        9,
    )
    add_notes(
        s,
        "The moat is not a thin AI wrapper. It is the repeatable evidence workflow: normalized public-data contracts, transparent indicator definitions, source lineage, activation artifacts and human governance. Each pilot can improve connectors, local asset taxonomies and outreach networks.",
    )

    # 7 — Business model
    s = new_slide(prs)
    add_title(s, "Service-enabled SaaS wedge, expanding into data infrastructure", "Start where procurement and grant cycles already pay for evidence-backed planning.", 7)
    cols = [
        ("1 · Paid pilots", "90-day scoped deployments", ["Government / nonprofit buyer", "Map + indicators + plans", "Workshops and evaluation"], C["orange"]),
        ("2 · Subscriptions", "Annual pilot or program term", ["Recurring access and support", "Implementation/data services", "Premium ROI / grant modules"], C["green"]),
        ("3 · API licensing", "Partner data infrastructure", ["Indicators embedded in GovTech", "GIS and public-health platforms", "Stable contracts after pilots"], C["blue"]),
    ]
    x = 0.67
    for title, sub, bullets, accent in cols:
        add_rect(s, x, 1.66, 3.86, 3.65, C["panel"], accent, True, 1.1)
        add_text(s, x + 0.22, 1.92, 3.35, 0.35, title, 19, accent, True)
        add_text(s, x + 0.22, 2.34, 3.35, 0.32, sub, 12.5, C["muted"])
        add_bullets(s, x + 0.22, 2.86, 3.3, 1.85, bullets, 13.7, 8)
        x += 4.1
    add_rect(s, 0.68, 5.65, 11.94, 0.78, C["panel2"], None, True)
    add_text(
        s,
        0.93,
        5.89,
        11.45,
        0.38,
        "Pricing is intentionally open until pilot interviews establish cost-to-serve — the venture validates willingness to pay before publishing exact prices.",
        11,
        C["muted"],
        italic=True,
    )
    add_notes(
        s,
        "The recommended wedge is paid government and nonprofit pilots plus implementation and data services. Near-term services finance learning and integration; the productization path is recurring subscriptions, premium planning modules and eventually API licensing into GovTech, GIS and public-health platforms.",
    )

    # 8 — GTM / market formation
    s = new_slide(prs)
    add_title(s, "Go-to-market: beachhead pilots before platform expansion", "Use grant deadlines and public planning moments as demand triggers.", 8, "Sources: USDA NIFA CFP and AMS LFPP guidance")
    stages = [
        ("Beachhead", "Florida / Miami-Dade", "working demo\nlocal climate resilience\ncommunity networks"),
        ("Design partners", "1 agency + 1 community org", "live planning deadline\nco-designed outputs\npaid discovery"),
        ("Paid pilot", "90 days", "tract map\n3 development plans\nbaseline evaluation"),
        ("Expansion", "state + national", "grant-aligned deployments\nAPI partnerships\nshared indicator contracts"),
    ]
    x = 0.72
    for i, (phase, title, body) in enumerate(stages):
        add_rect(s, x, 1.65, 2.75, 2.3, C["panel"], C["line"], True)
        add_text(s, x + 0.18, 1.88, 2.35, 0.22, phase.upper(), 9.2, C["lime"], True)
        add_text(s, x + 0.18, 2.2, 2.35, 0.48, title, 13.5, C["ink"], True)
        add_text(s, x + 0.18, 2.74, 2.35, 0.82, body, 10.5, C["muted"])
        if i < 3:
            add_line(s, x + 2.75, 2.8, x + 3.02, 2.8, C["green"], 2.0)
        x += 3.02
    add_text(s, 0.72, 4.45, 4.2, 0.32, "Buyers and users", 18, C["ink"], True)
    buyer_pills = ["food policy", "economic dev", "public health", "food councils", "nonprofits", "funders"]
    for i, text in enumerate(buyer_pills):
        add_pill(s, 0.72 + (i % 3) * 1.52, 4.92 + (i // 3) * 0.5, 1.4, text, C["panel2"], C["muted"])
    add_rect(s, 5.55, 4.43, 6.95, 1.33, C["panel"], C["orange"], True, 1.0)
    add_text(s, 5.82, 4.68, 6.35, 0.28, "Visible grant demand is a wedge — not the whole market", 15.5, C["orange"], True)
    add_text(s, 5.82, 5.08, 6.25, 0.38, "CFP: $25K–$400K · LFPP planning: $25K–$100K · implementation: $100K–$500K", 11.7, C["muted"])
    add_notes(
        s,
        "The go-to-market sequence is deliberately narrow: use the working Miami-Dade product to recruit one agency and one community organization around a real planning or grant deadline; sell a scoped paid pilot; then expand through grant-aligned deployments and partner licensing.",
    )

    # 9 — Impact and ROI
    s = new_slide(prs)
    add_title(s, "Impact is the product requirement — not marketing copy", "NourishOS measures contribution carefully and avoids causal overclaiming.", 9)
    impact_cols = [
        ("Quality of life", ["lower food-access burden", "multilingual resident pathways", "community assets visible"], C["green"]),
        ("Economic development", ["local food enterprise pipeline", "public-land and production options", "coordinated institutional action"], C["orange"]),
        ("Public ROI", ["better grant targeting", "time-to-evidence reduction", "resilience and continuity planning"], C["blue"]),
    ]
    x = 0.72
    for title, bullets, accent in impact_cols:
        add_rect(s, x, 1.62, 3.8, 2.45, C["panel"], accent, True, 1.0)
        add_text(s, x + 0.22, 1.89, 3.32, 0.32, title, 18, accent, True)
        add_bullets(s, x + 0.22, 2.42, 3.22, 1.25, bullets, 13.2, 7)
        x += 4.1
    add_text(s, 0.72, 4.58, 4.2, 0.3, "Pilot measurement spine", 18, C["ink"], True)
    measures = [
        ("Coverage", "tracts, freshness, completeness"),
        ("Use", "plans, exports, repeat sessions"),
        ("Efficiency", "time saved vs baseline"),
        ("Capital alignment", "grants or budgets informed"),
        ("Community power", "workshops, languages, co-design"),
    ]
    x = 0.72
    widths = [1.85, 1.75, 2.0, 2.35, 2.65]
    for (label, desc), w in zip(measures, widths):
        add_rect(s, x, 5.05, w - 0.12, 0.92, C["panel2"], None, True)
        add_text(s, x + 0.1, 5.2, w - 0.32, 0.2, label, 10.5, C["lime"], True)
        add_text(s, x + 0.1, 5.5, w - 0.28, 0.32, desc, 7.8, C["muted"])
        x += w
    add_text(
        s,
        0.73,
        6.23,
        11.6,
        0.27,
        "Guardrail: health-cost evidence is associational; ROI is scenario-based with assumptions, ranges and sensitivity — never guaranteed savings.",
        10.8,
        C["dim"],
        italic=True,
    )
    add_notes(
        s,
        "Impact investors will ask how impact is measured. The answer is a measurement spine covering data coverage, product use, planning efficiency, capital alignment, community empowerment and longer-term outcome tracking. NourishOS does not claim direct causality for health or food-insecurity outcomes.",
    )

    # 10 — Validation and competition
    s = new_slide(prs)
    add_title(s, "Early validation is real — and the gaps are explicit", "The venture is pre-pilot revenue; the evidence shows execution speed and product discipline.", 10)
    add_rect(s, 0.66, 1.58, 4.0, 4.55, C["panel"], C["line"], True)
    add_text(s, 0.94, 1.88, 3.35, 0.32, "Validation to date", 19, C["lime"], True)
    add_bullets(
        s,
        0.94,
        2.42,
        3.35,
        3.05,
        [
            "Winner, December 305 Hackathon",
            "Working MVP merged and demoed",
            "706 Miami-Dade tracts with real public data",
            "Local Gemma inference path validated",
            "Honest fallback and demo-mode provenance",
        ],
        13.5,
        9,
    )
    rows = [
        ("USDA / federal atlases", "authoritative inputs", "descriptive, fragmented"),
        ("Enterprise GIS / consulting", "powerful customization", "expertise-heavy, generic"),
        ("NourishOS", "evidence → plan → activation", "early-stage; pilot validation needed"),
    ]
    add_text(s, 5.12, 1.64, 6.9, 0.3, "Position in the landscape", 18, C["ink"], True)
    y = 2.12
    for name, strength, limit in rows:
        accent = C["green"] if name == "NourishOS" else C["line"]
        add_rect(s, 5.12, y, 7.1, 0.92, C["panel"], accent, True, 1.0)
        add_text(s, 5.36, y + 0.14, 2.1, 0.32, name, 10.3, C["ink"], True)
        add_text(s, 7.43, y + 0.14, 2.0, 0.32, strength, 9.3, C["muted"])
        add_text(s, 9.48, y + 0.14, 2.35, 0.32, limit, 9.3, C["muted"])
        y += 1.08
    add_rect(s, 5.12, 5.58, 7.1, 0.65, C["panel2"], None, True)
    add_text(s, 5.36, 5.75, 6.6, 0.32, "Next proof required: paid pilot, cost-to-serve, user adoption and grant/planning influence.", 9.3, C["orange"], True)
    add_notes(
        s,
        "This slide deliberately separates validation from traction. NourishOS has working software, a hackathon win and technical validation, but still needs paying pilot evidence, pricing validation, user adoption and documented planning influence. That honesty is a feature in public-sector markets.",
    )

    # 11 — Roadmap / milestones
    s = new_slide(prs)
    add_title(s, "Milestone roadmap: convert product proof into pilot evidence", "Capital is most useful when tied to measurable procurement and validation gates.", 11)
    timeline = [
        ("0–30 days", "Validate", ["community + public-sector reviewer panel", "indicator and outreach review", "pilot host shortlist"], C["orange"]),
        ("31–90 days", "Pilot", ["live Snowflake deployment", "three evidence-bound development plans", "baseline metrics + evaluation"], C["green"]),
        ("3–6 months", "Productize", ["CRM/Snowflake synchronization", "procurement validation", "grant submission support"], C["blue"]),
        ("6–12 months", "Scale", ["Florida expansion", "national tract coverage", "API licensing conversations"], C["lime"]),
    ]
    x = 0.68
    for period, title, bullets, accent in timeline:
        add_text(s, x + 0.1, 1.55, 2.8, 0.2, period.upper(), 9.3, accent, True)
        add_rect(s, x, 1.86, 2.86, 3.05, C["panel"], accent, True, 1.0)
        add_text(s, x + 0.18, 2.13, 2.48, 0.34, title, 18, C["ink"], True)
        add_bullets(s, x + 0.18, 2.66, 2.46, 1.75, bullets, 11.7, 8)
        x += 3.05
    add_rect(s, 0.68, 5.35, 11.9, 0.94, C["panel2"], None, True)
    add_text(s, 0.93, 5.57, 2.2, 0.22, "Use of funds", 12, C["lime"], True)
    add_text(
        s,
        2.55,
        5.57,
        9.55,
        0.38,
        "data engineering · pilot delivery · community review stipends · procurement/security hardening · founder-led sales",
        11.5,
        C["muted"],
    )
    add_notes(
        s,
        "The roadmap is milestone-based rather than attached to an invented round size. Near-term use of funds is data engineering, pilot delivery, community review, procurement hardening and founder-led sales. Each gate produces evidence investors can inspect.",
    )

    # 12 — Team / ask
    s = new_slide(prs)
    add_title(s, "A venture studio for community-impact infrastructure", "Pioneer Innovations Collective connects engineering execution with socioeconomic-impact ventures.", 12)
    add_rect(s, 0.68, 1.55, 4.05, 4.75, C["panel"], C["line"], True)
    s.shapes.add_picture(str(TECH_CREST), Inches(0.98), Inches(1.86), Inches(0.82), Inches(0.82))
    add_text(s, 1.9, 1.93, 2.4, 0.42, "Bryan Garcia Rodriguez", 13.5, C["ink"], True)
    add_text(s, 1.9, 2.36, 2.25, 0.34, "Founder · Pioneer Innovations Collective", 8.9, C["muted"])
    add_bullets(
        s,
        0.98,
        3.0,
        3.25,
        2.5,
        [
            "Computer engineering, applied AI and geospatial product orientation",
            "IEEE Miami TEMS chair; FIU CompE PhD path",
            "Venture studio mission: community empowerment, socioeconomic mobility and quality of life",
        ],
        12.2,
        8,
    )
    add_text(s, 5.25, 1.64, 6.9, 0.32, "Conference ask", 21, C["lime"], True)
    asks = [
        ("Pilot introductions", "city/county agencies, food councils, nonprofits and economic-development teams"),
        ("Capital conversations", "impact and pre-seed investors aligned with milestone-based validation"),
        ("Data and platform partners", "Snowflake, public-data stewards, GIS/GovTech and community-review networks"),
    ]
    y = 2.18
    for title, body in asks:
        add_rect(s, 5.25, y, 6.95, 0.9, C["panel"], C["green"], True, 0.9)
        add_text(s, 5.5, y + 0.13, 2.05, 0.34, title, 10.8, C["ink"], True)
        add_text(s, 7.42, y + 0.15, 4.45, 0.38, body, 10.4, C["muted"])
        y += 1.08
    add_text(
        s,
        5.28,
        5.62,
        6.65,
        0.3,
        "Public evidence → investable food-sovereignty decisions.",
        13,
        C["ink"],
        True,
    )
    add_text(s, 5.28, 6.06, 6.5, 0.22, "b.garcia@pioneerinnovations.org · github.com/Tnzr/nourishos", 10.5, C["muted"])
    add_notes(
        s,
        "Close with the concrete conference ask. The venture is not pretending to have priced a round; it is seeking pilot introductions, aligned capital conversations and data/platform partners. NourishOS fits Pioneer Innovations Collective's mission of engineering community empowerment and socioeconomic-impact infrastructure.",
    )

    # 13 — Appendix sources
    s = new_slide(prs)
    add_title(s, "Appendix: evidence sources and honest boundaries", "Use these references when investors diligence the claims in the deck.", 13)
    add_text(s, 0.72, 1.55, 5.8, 0.3, "Evidence sources", 18, C["lime"], True)
    source_bullets = [
        "USDA ERS: 13.7% of U.S. households food insecure in 2024; 18.3M households.",
        "U.S. Census of Governments: approximately 91K local governments; about 38.7K general-purpose governments in 2025.",
        "USDA NIFA Community Food Projects: estimated $4.8M program funding; awards $25K–$400K.",
        "USDA AMS Local Food Promotion Program: planning $25K–$100K; implementation $100K–$500K.",
        "Health expenditure relationship: 2019 study estimated $1,834 higher annual expenditures; associational evidence.",
    ]
    add_bullets(s, 0.74, 2.05, 5.75, 3.4, source_bullets, 12.2, 8)
    add_text(s, 7.0, 1.55, 5.25, 0.3, "Explicit boundaries", 18, C["orange"], True)
    boundary_bullets = [
        "No paying customers, revenue, signed partners or funding are claimed.",
        "Market sizing is intentionally bottom-up and pending pilot pricing validation.",
        "Scores are prototype percentile signals, not validated policy indices.",
        "Demo mode may use a frozen real-data extract and is labeled as such.",
        "External outreach and petition workflows are human-review gated.",
        "Impact metrics are contribution measures, not proof of causality.",
    ]
    add_bullets(s, 7.02, 2.05, 5.25, 3.4, boundary_bullets, 12.2, 8)
    add_rect(s, 0.72, 5.78, 11.55, 0.52, C["panel2"], None, True)
    add_text(
        s,
        0.92,
        5.94,
        11.1,
        0.22,
        "Diligence artifacts available: white paper, business plan, technical validation log, interactive smart roadmap, repository and demo walkthrough.",
        10.6,
        C["muted"],
        align=PP_ALIGN.CENTER,
    )
    add_notes(
        s,
        "This appendix is intentionally explicit. The deck avoids invented traction, market sizing, pricing, partners and causal impact claims. Investors can inspect the repository, white paper, business plan, validation log and smart roadmap for implementation evidence.",
    )

    prs.save(OUT)
    return OUT


if __name__ == "__main__":
    print(build())
