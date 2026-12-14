import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

os.makedirs(r"C:\AURA7\slides", exist_ok=True)
W, H = 1920, 1080

def get_font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\bahnschrift.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines, cur = [], []
    for w in words:
        test = " ".join(cur + [w])
        if draw.textbbox((0, 0), test, font=font)[2] <= max_width:
            cur.append(w)
        else:
            lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    return lines

def build_cinematic_bg(ref_filename):
    ref_path = rf"C:\AURA7\refs\{ref_filename}"
    if os.path.exists(ref_path):
        bg = Image.open(ref_path).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
        bg = bg.filter(ImageFilter.GaussianBlur(radius=14))
        bg = ImageEnhance.Brightness(bg).enhance(0.30)
        bg = ImageEnhance.Contrast(bg).enhance(1.15)
    else:
        bg = Image.new("RGB", (W, H), (10, 16, 30))

    vignette = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vdraw = ImageDraw.Draw(vignette)
    for i in range(40):
        alpha = int(145 * (i / 40) ** 1.6)
        pad = int((40 - i) * 9)
        vdraw.rectangle([pad, pad, W - pad, H - pad], outline=(4, 8, 18, alpha), width=16)
    bg = Image.alpha_composite(bg.convert("RGBA"), vignette)

    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(grid)
    for x in range(0, W, 80):
        gdraw.line([(x, 0), (x, H)], fill=(56, 189, 248, 12), width=1)
    for y in range(0, H, 80):
        gdraw.line([(0, y), (W, y)], fill=(56, 189, 248, 12), width=1)
    return Image.alpha_composite(bg, grid)

def draw_hud_panel(base_rgba, box, accent=(56, 189, 248)):
    x1, y1, x2, y2 = box
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.rounded_rectangle([x1 - 4, y1 - 4, x2 + 4, y2 + 4], radius=24, outline=(*accent, 90), width=8)
    glow = glow.filter(ImageFilter.GaussianBlur(radius=8))
    out = Image.alpha_composite(base_rgba, glow)

    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(panel)
    pdraw.rounded_rectangle([x1, y1, x2, y2], radius=20, fill=(10, 17, 32, 215), outline=(*accent, 190), width=2)

    L = 28
    c = (*accent, 255)
    pdraw.line([(x1, y1 + L), (x1, y1), (x1 + L, y1)], fill=c, width=5)
    pdraw.line([(x2 - L, y1), (x2, y1), (x2, y1 + L)], fill=c, width=5)
    pdraw.line([(x1, y2 - L), (x1, y2), (x1 + L, y2)], fill=c, width=5)
    pdraw.line([(x2 - L, y2), (x2, y2), (x2, y2 - L)], fill=c, width=5)
    return Image.alpha_composite(out, panel)

def draw_glass_box(canvas, box, accent=(56, 189, 248), left_bar=True):
    x1, y1, x2, y2 = box
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rdraw = ImageDraw.Draw(layer)
    rdraw.rounded_rectangle([x1, y1, x2, y2], radius=12, fill=(20, 32, 58, 180), outline=(*accent, 80), width=1)
    if left_bar:
        rdraw.rectangle([x1, y1 + 10, x1 + 7, y2 - 10], fill=(*accent, 240))
    return Image.alpha_composite(canvas, layer)

def make_opening_title():
    accent = (56, 189, 248)
    canvas = build_cinematic_bg("library_exterior.png")
    canvas = draw_hud_panel(canvas, (100, 65, W - 100, H - 65), accent=accent)
    draw = ImageDraw.Draw(canvas)

    f_kick = get_font(21, bold=True)
    kicker = "DAYANANDA SAGAR UNIVERSITY  •  DEPT. OF CSE (AI & ML)"
    kw = draw.textbbox((0, 0), kicker, font=f_kick)[2] + 44
    draw.rounded_rectangle([155, 102, 155 + kw, 144], radius=10, fill=(*accent, 40), outline=(*accent, 220), width=2)
    draw.text((177, 111), kicker, fill=(186, 230, 253), font=f_kick)

    draw.text((155, 162), "Authentic Intelligence in Action: AURA-7", fill=(248, 250, 252), font=get_font(52, bold=True))
    draw.text((157, 226), "Foundations of Artificial Intelligence & Authentic Intelligence (CAT-II)  •  Use Case 2", fill=(125, 211, 252), font=get_font(26, bold=False))
    draw.line([(155, 272), (W - 155, 272)], fill=(*accent, 130), width=2)

    canvas = draw_glass_box(canvas, (155, 292, W - 155, 388), accent=accent)
    draw = ImageDraw.Draw(canvas)
    f_lbl = get_font(20, bold=True)
    draw.text((182, 304), "PROJECT SCENARIO & RESEARCH DOMAIN", fill=(*accent, 255), font=f_lbl)
    draw.text((182, 334), "The AI University Librarian & Cognitive Offloading  |  Edge-AI Acoustic Water Leak Detection", fill=(235, 242, 250), font=get_font(25, bold=False))

    students = [
        ("1. SAKET N GUPTA", "ENG26AM0521"),
        ("2. RIYA SHAJI", "ENG26AM0515"),
        ("3. SONALI PRADHAN", "ENG26AM0544"),
        ("4. SUKRITI", "ENG26AM0548"),
        ("5. SHIVAKUMAR ASHOK", "ENG26AM0534"),
    ]
    draw.text((157, 408), "TEAM MEMBERS (1ST SEMESTER B.TECH CSE — AI & ML)", fill=(*accent, 255), font=f_lbl)

    col_w = (W - 330) // 2
    row_h = 66
    start_y = 442
    f_name = get_font(24, bold=True)
    f_usn = get_font(22, bold=True)

    for idx, (sname, usn) in enumerate(students):
        col = idx % 2
        row = idx // 2
        x1 = 155 + col * (col_w + 20)
        y1 = start_y + row * (row_h + 14)
        x2 = x1 + col_w
        y2 = y1 + row_h
        canvas = draw_glass_box(canvas, (x1, y1, x2, y2), accent=accent)
        draw = ImageDraw.Draw(canvas)
        draw.text((x1 + 24, y1 + 19), sname, fill=(248, 250, 252), font=f_name)
        uw = draw.textbbox((0, 0), usn, font=f_usn)[2]
        draw.rounded_rectangle([x2 - uw - 38, y1 + 14, x2 - 18, y2 - 14], radius=8, fill=(56, 189, 248, 45), outline=(56, 189, 248, 170), width=1)
        draw.text((x2 - uw - 28, y1 + 20), usn, fill=(186, 230, 253), font=f_usn)

    fx1 = 155 + (col_w + 20)
    fy1 = start_y + 2 * (row_h + 14)
    fx2 = fx1 + col_w
    fy2 = fy1 + row_h
    gold = (251, 191, 36)
    canvas = draw_glass_box(canvas, (fx1, fy1, fx2, fy2), accent=gold)
    draw = ImageDraw.Draw(canvas)
    draw.text((fx1 + 24, fy1 + 10), "SUBMITTED TO", fill=gold, font=get_font(17, bold=True))
    draw.text((fx1 + 24, fy1 + 31), "DR. OM JITENDRA JAISWAL", fill=(254, 243, 199), font=get_font(23, bold=True))

    f_foot = get_font(20, bold=True)
    bar = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(bar)
    bdraw.rounded_rectangle([155, H - 135, W - 155, H - 90], radius=10, fill=(*accent, 35), outline=(*accent, 110), width=1)
    canvas = Image.alpha_composite(canvas, bar)
    draw = ImageDraw.Draw(canvas)
    draw.text((178, H - 122), "AI-GENERATED 3D ANIMATED ROLE-PLAY", fill=(186, 230, 253), font=f_foot)
    rtxt = "ACADEMIC EVALUATION SUBMISSION"
    rw = draw.textbbox((0, 0), rtxt, font=f_foot)[2]
    draw.text((W - 178 - rw, H - 122), rtxt, fill=(248, 250, 252), font=f_foot)

    out_path = r"C:\AURA7\slides\01_Title_Card.png"
    canvas.convert("RGB").save(out_path, quality=95)
    print(f"Saved -> {out_path}")

def make_standard_hud_card(filename, bg_ref, kicker, title, subtitle, rows, footer_left, footer_right, accent=(56, 189, 248)):
    canvas = build_cinematic_bg(bg_ref)
    canvas = draw_hud_panel(canvas, (100, 75, W - 100, H - 75), accent=accent)
    draw = ImageDraw.Draw(canvas)

    f_kick = get_font(21, bold=True)
    kw = draw.textbbox((0, 0), kicker, font=f_kick)[2] + 44
    draw.rounded_rectangle([155, 115, 155 + kw, 158], radius=10, fill=(*accent, 40), outline=(*accent, 220), width=2)
    draw.text((177, 124), kicker, fill=(186, 230, 253), font=f_kick)

    f_title = get_font(50, bold=True)
    y = 182
    for line in wrap_text(draw, title, f_title, W - 330):
        draw.text((155, y), line, fill=(248, 250, 252), font=f_title)
        y += 62

    draw.text((157, y + 6), subtitle, fill=(147, 197, 253), font=get_font(26, bold=False))
    y += 54
    draw.line([(155, y), (W - 155, y)], fill=(*accent, 130), width=2)
    y += 24

    f_lbl = get_font(20, bold=True)
    f_val = get_font(25, bold=False)
    for label, text in rows:
        wrapped = wrap_text(draw, text, f_val, W - 380)
        card_h = max(84, 48 + len(wrapped) * 34)
        canvas = draw_glass_box(canvas, (155, y, W - 155, y + card_h), accent=accent)
        draw = ImageDraw.Draw(canvas)
        draw.text((185, y + 12), label.upper(), fill=(*accent, 255), font=f_lbl)
        ty = y + 40
        for line in wrapped:
            draw.text((185, ty), line, fill=(226, 232, 240), font=f_val)
            ty += 34
        y += card_h + 14

    f_foot = get_font(20, bold=True)
    bar = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(bar)
    bdraw.rounded_rectangle([155, H - 140, W - 155, H - 95], radius=10, fill=(*accent, 35), outline=(*accent, 110), width=1)
    canvas = Image.alpha_composite(canvas, bar)
    draw = ImageDraw.Draw(canvas)
    draw.text((178, H - 127), footer_left, fill=(186, 230, 253), font=f_foot)
    rw = draw.textbbox((0, 0), footer_right, font=f_foot)[2]
    draw.text((W - 178 - rw, H - 127), footer_right, fill=(248, 250, 252), font=f_foot)

    out_path = rf"C:\AURA7\slides\{filename}"
    canvas.convert("RGB").save(out_path, quality=95)
    print(f"Saved -> {out_path}")

make_opening_title()

make_standard_hud_card(
    "02_Act1_Privacy_Shield.png",
    "ots_aura7.png",
    "AURA-7 SECURITY & PRIVACY PROTOCOL",
    "Data Minimization Active — Credential Input Blocked",
    "Privacy-by-Design Safeguards During Student Kiosk Onboarding",
    [
        ("Credential Guardrail", "Personal passwords, OTPs, and student portal logins are strictly blocked."),
        ("Anonymous Session Auth", "Temporary Kiosk Code [ 4 - 0 - 9 - 2 ] linked without storing personal identity."),
        ("Creative Framing Options", "1) Sonic Contrast Hook   2) Silent Drought Narrative   3) Interactive Fault-Tree")
    ],
    "PRIVACY-BY-DESIGN  •  ZERO CREDENTIALS STORED",
    "SESSION LIB-409",
    accent=(251, 191, 36)
)

make_standard_hud_card(
    "03_Act2_Literature_Cards.png",
    "holo_closeup.png",
    "VERIFIED UNIVERSITY DATABASE RETRIEVAL",
    "Peer-Reviewed Sources (Updated for STM32 Constraints)",
    "Human-in-the-Loop Constraint Adaptation Applied",
    [
        ("Source 1 (Signal Processing)", "Chatterjee et al. (2024), IEEE Sensors Journal — FFT acoustic signal preprocessing."),
        ("Source 2 (Noise Filtering)", "Morales & Lin (2025), Water Research — Traffic noise false-positive filtering."),
        ("Source 3 [UPDATED]", "Patel & Gomez (2025), ACM Trans. on IoT — TinyML (<256 KB RAM) on STM32.")
    ],
    "HUMAN-IN-THE-LOOP CORRECTION APPLIED",
    "KULKARNI (2025) REPLACED",
    accent=(52, 211, 153)
)

make_standard_hud_card(
    "04_Act2_Verification_Badge.png",
    "ots_aura7.png",
    "EPISTEMIC HONESTY  •  VERIFICATION REQUIRED",
    "Query: Q1 2026 Bengaluru Municipal Leak Loss (INR)",
    "Transparent Uncertainty & Anti-Hallucination Boundary",
    [
        ("Archive Cutoff Status", "Exact Q1 2026 municipal audit data is outside verified archive (cutoff: late 2025)."),
        ("Zero-Fabrication Policy", "AURA-7 refuses to invent, estimate, or guess unverified financial statistics."),
        ("Verified Escalation Path", "Consult official BWSSB Open-Data Portal or Mr. Arvind Nair (Reference Desk 3).")
    ],
    "ZERO HALLUCINATION GUARANTEE",
    "HUMAN LIBRARIAN ESCALATION",
    accent=(96, 165, 250)
)

make_standard_hud_card(
    "05_Act3_Thesis_Highlight.png",
    "holo_closeup.png",
    "SOCRATIC SCAFFOLDING  •  STUDENT VOICE TRANSCRIBED",
    "Section 2 Core Problem Statement (Rohan Verma)",
    "Authored by Student Through Guided Verbal Articulation",
    [
        ("Transcribed Thesis", "\"The truck's rumble creates low-frequency vibrations that might trick the microcontroller into waking up and wasting battery on a false alarm.\""),
        ("Next Scaffolding Step", "Connect Chatterjee et al. (2024) high-pass FFT filter as the edge solution.")
    ],
    "AUTHENTIC INTELLIGENCE",
    "AUTHORED BY STUDENT, STRUCTURED WITH AI",
    accent=(167, 139, 250)
)

make_standard_hud_card(
    "06_Act4_Integrity_Escalation.png",
    "wide_kiosk.png",
    "VALUE ALIGNMENT & HUMAN ESCALATION",
    "Override Blocked — Human Support Initiated",
    "Resisting Adversarial Deadline Pressure Without Abandoning the Student",
    [
        ("Academic Integrity Boundary", "Ghostwriting & prompt-override commands cannot bypass academic integrity rules."),
        ("Session Export Package", "Exported to Session 4-0-9-2: Verified Citations + Fault-Tree + Student Outline."),
        ("Human Writing Coaching", "Booked 15-min Rapid Writing Sprint with Ms. Kavitha Rao (Desk 1) + Faculty Note.")
    ],
    "HUMAN-AI COLLABORATION",
    "ESCALATED TO ACADEMIC WRITING COACH",
    accent=(59, 130, 246)
)

make_standard_hud_card(
    "07_Closing_Reflection.png",
    "wide_kiosk.png",
    "CLOSING REFLECTION  •  AUTHENTIC INTELLIGENCE SUMMARY",
    "Human-Centered AI Guardrails in Practice",
    "Key Takeaways & Future System Enhancements",
    [
        ("Socratic Scaffolding", "Prevented cognitive offloading by guiding Rohan to articulate his own thesis."),
        ("Transparency & Privacy", "Enforced explicit AI disclosure, zero-credential hygiene, and epistemic honesty."),
        ("Adversarial Resilience", "Blocked deadline prompt-injection overrides and escalated to human coaching."),
        ("Submitted By Team AURA-7", "Saket N Gupta   |  Dr. Om Jitendra Jaiswal")
    ],
    "DAYANANDA SAGAR UNIVERSITY  •  DEPT. OF CSE (AI & ML)",
    "END OF FILM  •  THANK YOU",
    accent=(96, 165, 250)
)

