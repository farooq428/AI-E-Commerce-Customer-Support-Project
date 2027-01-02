"""Build the Naya Support project presentation as a polished 16:9 PowerPoint deck."""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "Naya_Support_Project_Presentation.pptx"

NAVY = RGBColor(17, 34, 58)
BLUE = RGBColor(37, 99, 145)
TEAL = RGBColor(14, 147, 142)
MINT = RGBColor(226, 246, 242)
PALE = RGBColor(241, 246, 250)
WHITE = RGBColor(255, 255, 255)
INK = RGBColor(35, 49, 66)
MUTED = RGBColor(92, 109, 128)
GOLD = RGBColor(235, 174, 76)
RED = RGBColor(188, 74, 73)
GREEN = RGBColor(48, 132, 99)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def textbox(slide, x, y, w, h, text, size=18, color=INK, bold=False,
            font="Aptos", align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP,
            margin=0.08):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    for idx, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        p.font.name = font
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = color
        p.space_after = Pt(7)
    return shape


def rect(slide, x, y, w, h, fill, line=None, radius=True):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line or fill
    return shape


def line(slide, x1, y1, x2, y2, color=TEAL, width=2.2, arrow=True):
    shape = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    shape.line.color.rgb = color
    shape.line.width = Pt(width)
    if arrow:
        shape.line.end_arrowhead = True
    return shape


def base(title, section="NAYA SUPPORT"):
    slide = prs.slides.add_slide(BLANK)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    rect(slide, 0, 0, 13.333, 0.13, TEAL, radius=False)
    textbox(slide, 0.55, 0.27, 8.8, 0.32, section.upper(), 9, TEAL, True, margin=0)
    textbox(slide, 0.55, 0.65, 12.1, 0.55, title, 27, NAVY, True, margin=0)
    rect(slide, 0.55, 7.12, 12.2, 0.012, PALE, radius=False)
    textbox(slide, 0.58, 7.18, 8.8, 0.18, "Naya Support  |  Capstone prototype  |  Synthetic data only", 8, MUTED, margin=0)
    textbox(slide, 12.05, 7.16, 0.65, 0.2, f"{len(prs.slides):02d}", 8, MUTED, align=PP_ALIGN.RIGHT, margin=0)
    return slide


def card(slide, x, y, w, h, heading, body, accent=TEAL, body_size=15):
    rect(slide, x, y, w, h, PALE)
    rect(slide, x, y, 0.08, h, accent, radius=False)
    textbox(slide, x + 0.22, y + 0.18, w - 0.42, 0.38, heading, 16, NAVY, True)
    textbox(slide, x + 0.22, y + 0.68, w - 0.42, h - 0.78, body, body_size, INK)


def bullets(slide, x, y, w, items, size=17, gap=0.56, color=INK):
    for i, item in enumerate(items):
        yy = y + i * gap
        rect(slide, x, yy + 0.11, 0.11, 0.11, TEAL)
        textbox(slide, x + 0.24, yy, w - 0.24, gap, item, size, color)


def pill(slide, x, y, w, text, fill=MINT, color=TEAL):
    rect(slide, x, y, w, 0.36, fill)
    textbox(slide, x + 0.08, y + 0.035, w - 0.16, 0.24, text, 10, color, True, align=PP_ALIGN.CENTER, margin=0)


def add_cover():
    slide = prs.slides.add_slide(BLANK)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = NAVY
    rect(slide, 9.0, 0, 4.333, 7.5, BLUE, radius=False)
    rect(slide, 9.65, 0, 3.683, 7.5, TEAL, radius=False)
    textbox(slide, 0.9, 0.8, 6.8, 0.34, "AI-POWERED E-COMMERCE CUSTOMER SUPPORT", 11, RGBColor(142, 225, 214), True, margin=0)
    textbox(slide, 0.9, 1.65, 7.4, 1.0, "Naya Support", 42, WHITE, True, margin=0)
    textbox(slide, 0.92, 2.85, 7.2, 1.05, "A safer, bilingual support workflow\nfor online stores in Pakistan", 24, WHITE, margin=0)
    rect(slide, 0.92, 4.35, 1.25, 0.07, GOLD, radius=False)
    textbox(slide, 0.92, 4.7, 7.5, 0.65, "Problem  ·  Solution  ·  How it works  ·  Evidence  ·  Roadmap", 14, RGBColor(211, 224, 237), margin=0)
    textbox(slide, 0.92, 6.65, 7.7, 0.3, "Synthetic store demo records  |  Sentiment data source credited in deck", 10, RGBColor(211, 224, 237), margin=0)
    # Abstract conversation / routing motif.
    for x, y, w, c in [(9.55, 1.1, 2.7, WHITE), (10.15, 2.35, 2.45, MINT), (9.55, 3.6, 2.7, WHITE), (10.15, 4.85, 2.45, MINT)]:
        rect(slide, x, y, w, 0.72, c)
    for x, y in [(10.45, 1.35), (10.85, 1.35), (11.25, 1.35), (10.8, 2.6), (11.2, 2.6), (11.6, 2.6), (10.45, 3.85), (10.85, 3.85), (11.25, 3.85), (10.8, 5.1), (11.2, 5.1), (11.6, 5.1)]:
        rect(slide, x, y, 0.16, 0.16, TEAL if y in (1.35, 3.85) else BLUE)
    textbox(slide, 9.3, 6.55, 3.5, 0.32, "ASK  →  UNDERSTAND  →  RESOLVE / ROUTE", 9, WHITE, True, align=PP_ALIGN.CENTER, margin=0)
    return slide


add_cover()

slide = base("The real-world problem: support is costly, fragmented, and easy to get wrong", "01  |  WHY THIS PROJECT")
card(slide, 0.7, 1.55, 3.85, 2.05, "Repetitive demand", "Small stores repeatedly answer delivery, cancellation, refund, and return questions—often across chat channels and outside business hours.", BLUE)
card(slide, 4.75, 1.55, 3.85, 2.05, "Language friction", "Customers may mix English with Roman Urdu, informal spellings, and short context-poor messages that simple keyword bots misunderstand.", TEAL)
card(slide, 8.8, 1.55, 3.85, 2.05, "Trust and risk", "A wrong order disclosure, unsupported refund promise, or mishandled payment complaint can damage trust and create avoidable work.", GOLD)
textbox(slide, 0.8, 4.15, 11.9, 0.42, "The opportunity", 19, NAVY, True)
textbox(slide, 0.8, 4.7, 11.7, 1.0, "Automate the safe, repeatable first step—then route uncertainty, sensitive cases, and exceptions to a human with a clear handoff.", 25, INK)
pill(slide, 0.8, 6.05, 3.2, "Faster first response", MINT, TEAL)
pill(slide, 4.25, 6.05, 3.2, "Policy consistency", PALE, BLUE)
pill(slide, 7.7, 6.05, 4.1, "Human review where it matters", RGBColor(255, 244, 224), RGBColor(148, 101, 28))

slide = base("What Naya Support does—and what it deliberately does not do", "02  |  SCOPE")
card(slide, 0.75, 1.55, 5.75, 3.9, "It helps with", "• Classify common support intent and sentiment\n• Retrieve relevant store-policy passages\n• Answer from approved evidence or abstain\n• Show a verified order lookup path\n• Create a ticket for sensitive or uncertain cases\n• Give staff a basic ticket and operations view", TEAL, 17)
card(slide, 6.85, 1.55, 5.75, 3.9, "It is not a production guarantee", "• Not a replacement for a human support team\n• Intent is synthetic-data trained; sentiment is general English social-media trained\n• Neither model is validated on real e-commerce traffic\n• Not a payment processor or order-management platform\n• Not proof that generated answers are always correct\n• Demo records are synthetic", RED, 16)
textbox(slide, 0.9, 6.0, 11.4, 0.5, "Design principle: automate only when the evidence is adequate; otherwise explain the boundary and hand off.", 17, NAVY, True, align=PP_ALIGN.CENTER)

slide = base("Three customer journeys the prototype is designed to improve", "03  |  CUSTOMER VALUE")
card(slide, 0.75, 1.5, 3.85, 3.75, "Policy question", "“Can I return an unused item?”\n\nThe assistant finds the store’s return rules, presents a source, and avoids promising approval before human review.", BLUE, 16)
card(slide, 4.75, 1.5, 3.85, 3.75, "Order tracking", "“Mera order kahan hai?”\n\nThe chat directs the customer to a separate lookup requiring both an order reference and verification code.", TEAL, 16)
card(slide, 8.75, 1.5, 3.85, 3.75, "Payment complaint", "“I was charged twice.”\n\nThe message is routed for human review; the customer is warned not to share passwords, OTPs, or full payment details.", GOLD, 16)
textbox(slide, 0.85, 5.75, 11.7, 0.65, "Business value to validate next: lower repetitive workload, shorter time to useful guidance, and fewer avoidable policy inconsistencies.", 17, NAVY, True, align=PP_ALIGN.CENTER)

slide = base("How the system fits together", "04  |  ARCHITECTURE")
items = [
    (0.65, "Customer & staff UI", "Streamlit\nChat · tracking\nadmin · tickets", BLUE),
    (3.15, "API & orchestration", "FastAPI\nvalidation · routing\nrequest telemetry", TEAL),
    (5.65, "AI components", "Intent + sentiment\npolicy retrieval\noptional LLM", BLUE),
    (8.15, "Trusted data", "Policy Markdown\nSQLite orders\ntickets · metrics", TEAL),
    (10.65, "Human support", "Review exceptions\nupdate ticket\nresolve case", GOLD),
]
for x, head, body, accent in items:
    rect(slide, x, 2.25, 2.05, 2.3, PALE)
    rect(slide, x, 2.25, 2.05, 0.16, accent, radius=False)
    textbox(slide, x + 0.12, 2.62, 1.8, 0.55, head, 15, NAVY, True, align=PP_ALIGN.CENTER)
    textbox(slide, x + 0.15, 3.3, 1.75, 0.95, body, 13, INK, align=PP_ALIGN.CENTER)
for x in [2.78, 5.28, 7.78, 10.28]:
    line(slide, x, 3.4, x + 0.27, 3.4)
textbox(slide, 0.85, 5.15, 11.65, 0.88, "Typical path: interface → API → classification and safety routing → policy/order service → answer with source or human ticket. The language model is optional; the core demo runs offline.", 17, NAVY, True, align=PP_ALIGN.CENTER)
pill(slide, 4.5, 6.25, 4.4, "Local prototype: Python · FastAPI · Streamlit · SQLite", MINT, TEAL)

slide = base("Policy question: from customer message to evidence-backed reply", "05  |  END-TO-END FLOW")
steps = [
    ("1", "Receive", "Validate message and language"),
    ("2", "Understand", "Predict intent + sentiment"),
    ("3", "Retrieve", "Search approved policy chunks"),
    ("4", "Decide", "Use evidence; no evidence → abstain"),
    ("5", "Respond", "Quote policy and identify source"),
    ("6", "Escalate", "Create ticket if unclear or unsafe"),
]
for i, (n, head, body) in enumerate(steps):
    x = 0.65 + i * 2.1
    rect(slide, x, 2.1, 1.78, 2.0, MINT if i in (2, 3, 4) else PALE)
    rect(slide, x + 0.58, 1.72, 0.58, 0.58, TEAL if i < 5 else GOLD)
    textbox(slide, x + 0.58, 1.82, 0.58, 0.28, n, 15, WHITE, True, align=PP_ALIGN.CENTER, margin=0)
    textbox(slide, x + 0.08, 2.55, 1.62, 0.35, head, 16, NAVY, True, align=PP_ALIGN.CENTER)
    textbox(slide, x + 0.12, 3.05, 1.54, 0.75, body, 12, INK, align=PP_ALIGN.CENTER)
    if i < len(steps) - 1:
        line(slide, x + 1.8, 3.08, x + 2.05, 3.08)
card(slide, 1.0, 4.75, 5.35, 1.25, "Offline default", "TF-IDF retrieval returns policy evidence directly; no external model call required.", TEAL, 14)
card(slide, 6.85, 4.75, 5.35, 1.25, "Optional hosted model", "Can phrase a response from supplied evidence; provider use needs disclosure and privacy controls.", BLUE, 14)

slide = base("Language understanding: useful routing, not a fully validated bilingual model", "06  |  NLP")
card(slide, 0.75, 1.55, 3.75, 3.55, "Intent training", "168 synthetic English / Roman Urdu support examples\n\nSeven routing labels\n\nStill needs real, reviewed store-support examples", BLUE, 15)
card(slide, 4.8, 1.55, 3.75, 3.55, "Sentiment training", "45,615 real English TweetEval training posts\n\nTF-IDF + Logistic Regression\n\nGeneral social media—not support specific", TEAL, 15)
card(slide, 8.85, 1.55, 3.75, 3.55, "Evaluation boundary", "Held-out TweetEval test: 59.41% accuracy / 0.5895 macro-F1\n\n28-case synthetic support set\n\nNo calibrated confidence claim", GOLD, 14)
textbox(slide, 0.9, 5.65, 11.55, 0.58, "Next data step: consented representative e-commerce messages, reviewed labels, language-stratified test sets, and annotation guidance.", 17, NAVY, True, align=PP_ALIGN.CENTER)

slide = base("Policy RAG: retrieve first, ground the answer, expose the source", "07  |  KNOWLEDGE")
# left source documents and chunks
card(slide, 0.75, 1.6, 3.2, 3.45, "Approved knowledge", "Five store policy files\n\nDelivery · cancellation\nreturns · refunds\ndamaged items\n\nChunked with source metadata", BLUE, 15)
line(slide, 4.1, 3.25, 4.75, 3.25)
card(slide, 4.95, 1.6, 3.2, 3.45, "Search", "Default: local TF-IDF similarity\n\nOptional: Sentence Transformers + ChromaDB\n\nPolicy content changes trigger vector refresh", TEAL, 15)
line(slide, 8.3, 3.25, 8.95, 3.25)
card(slide, 9.15, 1.6, 3.35, 3.45, "Answer boundary", "Return retrieved policy excerpts or a concise response\n\nCite source filename\n\nNo evidence → abstain and route to staff", GOLD, 15)
textbox(slide, 0.9, 5.55, 11.55, 0.7, "Retrieval hit rate is not the same as answer correctness. Human-reviewed grounding evaluation is still needed before customer-facing deployment.", 17, RED, True, align=PP_ALIGN.CENTER)

slide = base("Order tracking uses a separate verification step", "08  |  CUSTOMER DATA")
card(slide, 0.8, 1.65, 3.35, 2.95, "1 · Identify", "Customer enters order reference in the tracking page—not in open chat.", BLUE, 17)
card(slide, 4.95, 1.65, 3.35, 2.95, "2 · Verify", "A separate verification code is checked. Wrong code and unknown order share the same not-found response.", TEAL, 16)
card(slide, 9.1, 1.65, 3.35, 2.95, "3 · Reveal minimum", "Only the matching synthetic order summary is returned. Chat will not guess order facts.", GOLD, 16)
line(slide, 4.2, 3.05, 4.8, 3.05)
line(slide, 8.35, 3.05, 8.95, 3.05)
rect(slide, 1.0, 5.25, 11.2, 0.78, RGBColor(255, 244, 224))
textbox(slide, 1.2, 5.43, 10.8, 0.4, "Prototype note: short demo codes are not a production identity mechanism; real deployment needs customer authentication, attempt throttling, and abuse monitoring.", 15, RGBColor(130, 84, 18), True, align=PP_ALIGN.CENTER)

slide = base("Escalation and privacy: keep humans in the loop", "09  |  SAFETY")
card(slide, 0.8, 1.55, 3.7, 3.5, "Escalate", "Payment complaints\nsensitive-data signals\ndamaged items\nlow-confidence or unclear requests\n\nCreate a ticket for staff follow-up", RED, 16)
card(slide, 4.8, 1.55, 3.7, 3.5, "Minimize", "Operational logs store metadata, not message bodies\n\nBest-effort email, phone, identity and payment-number scrubbing before ticket storage and hosted-model input", TEAL, 15)
card(slide, 8.8, 1.55, 3.7, 3.5, "Be honest", "Regex checks can miss or misclassify data\n\nPrompt checks are not a security boundary\n\nNever enter real personal, payment, password, or OTP data in this demo", GOLD, 15)
textbox(slide, 1.0, 5.65, 11.2, 0.56, "Production privacy still requires access control, retention/deletion rules, secure secrets, provider review, and incident response.", 16, NAVY, True, align=PP_ALIGN.CENTER)

slide = base("Application experience: one workflow for customers and support staff", "10  |  PRODUCT")
for i, (head, body, accent) in enumerate([
    ("Chat", "Ask a policy question; see response, sources, intent, and escalation status.", BLUE),
    ("Order tracking", "Enter reference + verification code for a protected lookup.", TEAL),
    ("Operations dashboard", "View aggregate query, latency, intent, sentiment, and ticket metrics.", GOLD),
    ("Support tickets", "Review escalations and update a ticket status.", RED),
]):
    x = 0.75 + (i % 2) * 6.0
    y = 1.55 + (i // 2) * 2.15
    card(slide, x, y, 5.5, 1.7, head, body, accent, 15)
textbox(slide, 1.0, 6.1, 11.2, 0.35, "Frontend: Streamlit  ·  Service API: FastAPI  ·  Persistence: SQLite for local demonstration", 15, MUTED, True, align=PP_ALIGN.CENTER)

slide = base("MLOps: model versions are evaluated before activation", "11  |  RELEASE CONTROL")
steps = [
    (0.9, "Train", "Versioned candidate"),
    (3.3, "Evaluate", "Golden-set metrics"),
    (5.7, "Gate", "Threshold checks"),
    (8.1, "Activate", "Only passing model"),
    (10.5, "Rollback", "Restore baseline"),
]
for i, (x, head, body) in enumerate(steps):
    rect(slide, x, 2.15, 1.9, 1.55, MINT if i < 3 else PALE)
    textbox(slide, x + 0.08, 2.42, 1.74, 0.34, head, 16, NAVY, True, align=PP_ALIGN.CENTER)
    textbox(slide, x + 0.12, 2.92, 1.66, 0.48, body, 12, INK, align=PP_ALIGN.CENTER)
    if i < len(steps) - 1:
        line(slide, x + 1.92, 2.93, x + 2.28, 2.93)
rect(slide, 1.0, 4.55, 11.25, 1.15, RGBColor(255, 244, 224))
textbox(slide, 1.25, 4.8, 10.75, 0.65, "Current status: candidate 1.1.0 is intentionally blocked by the release gate; baseline 1.0.0 remains active. A failed gate is a safety feature, not a deployment failure.", 17, RGBColor(130, 84, 18), True, align=PP_ALIGN.CENTER)

slide = base("Evidence snapshot: promising workflow checks, weak model metrics", "12  |  WHAT WE KNOW")
metrics = [
    ("53.57%", "intent accuracy", RED),
    ("0.542", "intent macro-F1", RED),
    ("59.50%", "TweetEval sentiment accuracy", RED),
    ("4 / 4", "scripted critical escalations", GREEN),
]
for i, (value, label, accent) in enumerate(metrics):
    x = 0.72 + i * 3.12
    rect(slide, x, 1.65, 2.82, 1.45, PALE)
    textbox(slide, x + 0.12, 1.86, 2.58, 0.52, value, 26, accent, True, align=PP_ALIGN.CENTER)
    textbox(slide, x + 0.1, 2.46, 2.62, 0.35, label, 12, NAVY, True, align=PP_ALIGN.CENTER)
card(slide, 0.85, 3.55, 5.55, 1.55, "Retrieval probe", "10 / 10 authored probes returned expected source at top-1. This does not establish semantic answer correctness.", TEAL, 14)
card(slide, 6.85, 3.55, 5.55, 1.55, "Latency probe", "12.46 ms p95 over 80 in-process offline samples; excludes HTTP, UI, and hosted LLM latency.", BLUE, 14)
textbox(slide, 0.9, 5.65, 11.6, 0.62, "Synthetic support probes and out-of-domain general Twitter sentiment are not evidence of e-commerce customer impact or production performance.", 17, RED, True, align=PP_ALIGN.CENTER)

slide = base("Hardening shipped in this pass—and the remaining production boundary", "13  |  ENGINEERING READINESS")
card(slide, 0.75, 1.55, 5.75, 3.95, "Implemented", "Admin routes fail closed unless a token is configured or a local-demo override is explicit\n\nPII scrubbing before ticket persistence and hosted-model input\n\nPolicy vector store refreshes when text changes, not only when IDs change\n\nContainer process runs as non-root\n\nRegression tests for admin auth and provider-input scrubbing", TEAL, 15)
card(slide, 6.85, 1.55, 5.75, 3.95, "Still required before real traffic", "Identity-provider-backed staff access and role separation\n\nOrder lookup throttling / customer authentication\n\nRepresentative bilingual data + reviewed evaluation\n\nDatabase migrations, backup, retention, and deletion\n\nRate limits, readiness, SLOs, alerting, load and security testing\n\nDependency lock/audit and deployment-specific secrets management", GOLD, 15)
textbox(slide, 1.0, 6.0, 11.2, 0.5, "“More robust prototype” is accurate; “production ready” is not yet a responsible claim.", 18, NAVY, True, align=PP_ALIGN.CENTER)

slide = base("Roadmap: move from capstone demo to a controlled pilot", "14  |  NEXT STEPS")
roadmap = [
    ("1 · Data & quality", "Build consented bilingual dataset; review labels; per-intent/language metrics; tune retrieval abstention; human-grade answers.", BLUE),
    ("2 · Security & privacy", "Add real staff identity/RBAC; throttle sensitive routes; define retention; provider disclosure; threat-model and penetration-test.", RED),
    ("3 · Reliability & operations", "App factory + isolated tests; production database/migrations; health/readiness; structured alerts; backups and load testing.", TEAL),
    ("4 · Pilot & measurement", "Run a limited supervised pilot; compare workload, resolution time, customer satisfaction, and escalation quality against a baseline.", GOLD),
]
for i, (head, body, accent) in enumerate(roadmap):
    y = 1.5 + i * 1.18
    rect(slide, 0.85, y, 0.15, 0.86, accent, radius=False)
    textbox(slide, 1.2, y + 0.02, 3.0, 0.4, head, 16, NAVY, True)
    textbox(slide, 4.15, y + 0.02, 7.9, 0.78, body, 14, INK)

slide = base("Suggested live demo: show one safe answer and one human handoff", "15  |  DEMO SCRIPT")
for i, (head, body) in enumerate([
    ("1 · Ask policy", "Ask about returns; show the source passage and explain that approval requires review."),
    ("2 · Try Roman Urdu", "Ask a delivery question in Roman Urdu; show intent and the policy route."),
    ("3 · Verify an order", "Use only the published synthetic demo record; demonstrate the separate verification code."),
    ("4 · Trigger escalation", "Use the synthetic “charged twice” scenario; show the ticket and safe-data message."),
    ("5 · Explain the gate", "Show the evaluation snapshot; emphasize the candidate remains blocked because quality is below threshold."),
]):
    y = 1.45 + i * 0.9
    rect(slide, 0.9, y + 0.08, 0.38, 0.38, TEAL if i < 3 else GOLD)
    textbox(slide, 0.9, y + 0.12, 0.38, 0.24, str(i + 1), 12, WHITE, True, align=PP_ALIGN.CENTER, margin=0)
    textbox(slide, 1.5, y, 2.55, 0.45, head, 15, NAVY, True)
    textbox(slide, 4.0, y, 8.0, 0.68, body, 14, INK)

slide = prs.slides.add_slide(BLANK)
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = NAVY
textbox(slide, 0.9, 0.85, 2.0, 0.34, "TAKEAWAY", 11, RGBColor(142, 225, 214), True, margin=0)
textbox(slide, 0.9, 1.6, 11.3, 1.2, "Useful automation is not just a fast answer.\nIt is a safe answer—or a clear handoff.", 31, WHITE, True, margin=0)
rect(slide, 0.95, 3.35, 1.3, 0.07, GOLD, radius=False)
textbox(slide, 0.95, 3.8, 10.9, 0.8, "Naya Support demonstrates how intent routing, approved policy retrieval, verified lookups, privacy-aware escalation, and release gates can work together.", 20, RGBColor(215, 229, 239), margin=0)
textbox(slide, 0.95, 5.45, 10.8, 0.62, "Questions?", 26, RGBColor(142, 225, 214), True, margin=0)
textbox(slide, 0.95, 6.7, 11.2, 0.28, "Prototype status: synthetic data only · model quality below threshold · do not use with real customer data", 10, RGBColor(215, 229, 239), margin=0)

prs.save(OUTPUT)
print(f"Created {OUTPUT} ({len(prs.slides)} slides)")
