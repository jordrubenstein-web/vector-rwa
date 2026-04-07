#!/usr/bin/env python3
"""
Generate Vector RWA investor pitch deck (PowerPoint).
Strata-inspired depth: geometric accents, violet/cyan energy, tables & roadmap panels.
Run: python generate_deck.py
"""

from pathlib import Path
from typing import Optional

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE as M
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# --- Vector design system (HTML prototype + elevated “crypto-institutional” energy) ---
COLOR_BG = RGBColor(0x08, 0x0A, 0x14)
COLOR_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
COLOR_CYAN = RGBColor(0x22, 0xD3, 0xEE)
COLOR_AMBER = RGBColor(0xFB, 0xBF, 0x24)
COLOR_VIOLET = RGBColor(0x8B, 0x5C, 0xF6)
COLOR_VIOLET_DEEP = RGBColor(0x4C, 0x1D, 0x95)
COLOR_MUTED = RGBColor(0x64, 0x74, 0x8B)
COLOR_SLATE = RGBColor(0xCB, 0xD5, 0xE1)
COLOR_PANEL = RGBColor(0x15, 0x18, 0x2E)
COLOR_PANEL_EDGE = RGBColor(0x33, 0x38, 0x55)

FONT_MAIN = "Calibri"
FONT_MONO = "Courier New"


def _no_line(shape) -> None:
    shape.line.fill.background()


def _set_slide_background(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _try_transparency(fill, amount: float) -> None:
    try:
        fill.fore_color.transparency = amount
    except (AttributeError, TypeError):
        pass


def _decorate_slide(slide, prs) -> None:
    """Strata-style energy: glow orbs, triangles, top accent — drawn first (behind text)."""
    sw, sh = prs.slide_width, prs.slide_height

    # Top gradient strip (cyan → transparent feel via narrow bar + violet sibling)
    top_bar = slide.shapes.add_shape(M.RECTANGLE, 0, 0, sw, Inches(0.11))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = COLOR_CYAN
    _try_transparency(top_bar.fill, 0.15)
    _no_line(top_bar)

    glow = slide.shapes.add_shape(M.OVAL, sw - Inches(4.2), -Inches(1.8), Inches(6.5), Inches(6.5))
    glow.fill.solid()
    glow.fill.fore_color.rgb = COLOR_VIOLET_DEEP
    _try_transparency(glow.fill, 0.88)
    _no_line(glow)

    glow2 = slide.shapes.add_shape(M.OVAL, -Inches(2.5), sh - Inches(3.5), Inches(5.5), Inches(5.5))
    glow2.fill.solid()
    glow2.fill.fore_color.rgb = RGBColor(0x0E, 0x4F, 0x5C)
    _try_transparency(glow2.fill, 0.9)
    _no_line(glow2)

    # Floating “glass” panels (tilted rounded rects) — right side depth
    panel = slide.shapes.add_shape(M.ROUNDED_RECTANGLE, sw - Inches(3.4), Inches(1.2), Inches(2.6), Inches(4.2))
    panel.fill.solid()
    panel.fill.fore_color.rgb = COLOR_VIOLET
    _try_transparency(panel.fill, 0.92)
    panel.rotation = -12
    _no_line(panel)

    tri = slide.shapes.add_shape(M.ISOSCELES_TRIANGLE, Inches(0.2), Inches(4.8), Inches(1.4), Inches(1.2))
    tri.fill.solid()
    tri.fill.fore_color.rgb = COLOR_CYAN
    _try_transparency(tri.fill, 0.82)
    tri.rotation = 15
    _no_line(tri)

    tri2 = slide.shapes.add_shape(
        M.ISOSCELES_TRIANGLE, sw - Inches(1.8), Inches(5.5), Inches(1.1), Inches(1.0)
    )
    tri2.fill.solid()
    tri2.fill.fore_color.rgb = COLOR_VIOLET
    _try_transparency(tri2.fill, 0.85)
    tri2.rotation = -25
    _no_line(tri2)


def _apply_run_font(run, size_pt: int, bold: bool = False, color: RGBColor = COLOR_WHITE, font: str = FONT_MAIN):
    run.font.name = font
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = color


def _add_bullets(tf, items, size_pt: int = 16, color: RGBColor = COLOR_SLATE):
    tf.clear()
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.space_after = Pt(10)
        p.font.size = Pt(size_pt)
        p.font.color.rgb = color
        p.font.name = FONT_MAIN
        for run in p.runs:
            run.font.size = Pt(size_pt)
            run.font.color.rgb = color
            run.font.name = FONT_MAIN


def _set_notes(slide, text: str) -> None:
    ns = slide.notes_slide
    ntf = ns.notes_text_frame
    ntf.clear()
    p = ntf.paragraphs[0]
    p.text = text
    p.font.size = Pt(11)
    p.font.name = FONT_MAIN
    p.font.color.rgb = RGBColor(0x33, 0x33, 0x33)


def _add_eyebrow_and_title_block(slide, left, w, title_top, title: str, hook_number: Optional[str], title_size: int):
    tb_eye = slide.shapes.add_textbox(left, Inches(0.42), w, Inches(0.38))
    tf_e = tb_eye.text_frame
    p = tf_e.paragraphs[0]
    p.text = "VECTOR RWA · INSTITUTIONAL INFRASTRUCTURE DEBT"
    p.alignment = PP_ALIGN.LEFT
    _apply_run_font(p.runs[0], 9, bold=True, color=COLOR_CYAN)
    p.space_after = Pt(0)

    if hook_number:
        tb_big = slide.shapes.add_textbox(left, title_top, w * 0.62, Inches(1.15))
        tf_b = tb_big.text_frame
        p = tf_b.paragraphs[0]
        p.text = hook_number
        if p.runs:
            _apply_run_font(p.runs[0], 56, bold=True, color=COLOR_AMBER, font=FONT_MONO)
        title_top = Inches(1.92)

    # Logo chip “V” (Vector mark) — top right
    chip = slide.shapes.add_shape(M.ROUNDED_RECTANGLE, left + w - Inches(1.15), Inches(0.38), Inches(0.95), Inches(0.95))
    chip.fill.solid()
    chip.fill.fore_color.rgb = RGBColor(0x14, 0x1E, 0x35)
    chip.line.color.rgb = COLOR_CYAN
    chip.line.width = Pt(1.25)
    ctf = chip.text_frame
    ctf.clear()
    cp = ctf.paragraphs[0]
    cp.text = "V"
    cp.alignment = PP_ALIGN.CENTER
    ctf.vertical_anchor = MSO_ANCHOR.MIDDLE
    _apply_run_font(cp.runs[0], 28, bold=True, color=COLOR_CYAN)

    tb_title = slide.shapes.add_textbox(left, title_top, w - Inches(1.2), Inches(1.05))
    tf_t = tb_title.text_frame
    p = tf_t.paragraphs[0]
    p.text = title
    p.space_after = Pt(6)
    if p.runs:
        _apply_run_font(p.runs[0], title_size if not hook_number else 22, bold=True, color=COLOR_WHITE)

    return title_top


def _add_visual_caption(slide, left, title_top, hook_number: Optional[str], w, visual: str):
    off = Inches(1.0 if hook_number else 0.78)
    tb_vis = slide.shapes.add_textbox(left, title_top + off, w, Inches(0.5))
    tf_v = tb_vis.text_frame
    p = tf_v.paragraphs[0]
    p.text = f"Visual: {visual}"
    if p.runs:
        _apply_run_font(p.runs[0], 11, bold=False, color=COLOR_MUTED, font=FONT_MAIN)
        p.runs[0].font.italic = True


def _add_branded_slide(
    prs,
    title: str,
    visual: str,
    bullets: list,
    notes: str,
    hook_number: Optional[str] = None,
):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_background(slide, COLOR_BG)
    _decorate_slide(slide, prs)

    left = Inches(0.55)
    w = prs.slide_width - Inches(1.1)
    title_top = Inches(0.82)
    title_top = _add_eyebrow_and_title_block(slide, left, w, title_top, title, hook_number, 28)
    _add_visual_caption(slide, left, title_top, hook_number, w, visual)

    bullet_top = title_top + Inches(1.65 if hook_number else 1.4)
    tb_bul = slide.shapes.add_textbox(left, bullet_top, w * 0.92, prs.slide_height - bullet_top - Inches(0.55))
    tf_bul = tb_bul.text_frame
    tf_bul.word_wrap = True
    tf_bul.clear()
    _add_bullets(tf_bul, bullets, size_pt=17, color=COLOR_SLATE)

    _set_notes(slide, notes)
    return slide


def _style_table_header(table, cols: int) -> None:
    for c in range(cols):
        cell = table.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_PANEL
        p = cell.text_frame.paragraphs[0]
        p.font.bold = True
        p.font.size = Pt(12)
        p.font.color.rgb = COLOR_CYAN
        p.font.name = FONT_MAIN


def _add_friction_slide(prs, notes: str):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_background(slide, COLOR_BG)
    _decorate_slide(slide, prs)
    left = Inches(0.55)
    w = prs.slide_width - Inches(1.1)
    title_top = _add_eyebrow_and_title_block(
        slide, left, w, Inches(0.82), "Why $2.2B Infrastructure Deals Are Still Inefficient", None, 26
    )
    _add_visual_caption(
        slide,
        left,
        title_top,
        None,
        w,
        "Split panel + comparison table: Traditional bank path vs Vector clearing (institutional, not retail).",
    )

    # Left column: bullets in panel
    panel_left = slide.shapes.add_shape(M.ROUNDED_RECTANGLE, left, Inches(2.35), Inches(6.15), Inches(4.55))
    panel_left.fill.solid()
    panel_left.fill.fore_color.rgb = COLOR_PANEL
    panel_left.line.color.rgb = COLOR_PANEL_EDGE
    panel_left.line.width = Pt(1)
    pl_tf = panel_left.text_frame
    pl_tf.clear()
    pl_tf.margin_left = Inches(0.15)
    pl_tf.margin_top = Inches(0.12)
    h = pl_tf.paragraphs[0]
    h.text = "The friction (sponsor view)"
    _apply_run_font(h.runs[0], 13, bold=True, color=COLOR_AMBER)
    items = [
        "6–9 month close cycles — syndication, covenants, amendment risk.",
        "~7.5% blended bank cost — coupon + fees + OID compounding against equity.",
        "~$700M equity gap — dilution or stalled phase-2 capex.",
        "Secondary liquidity ≈ zero — LPs wait for refi, M&A, or distress.",
    ]
    for i, item in enumerate(items):
        p = pl_tf.add_paragraph()
        p.text = item
        p.space_after = Pt(8)
        p.level = 0
        p.font.size = Pt(14)
        p.font.color.rgb = COLOR_SLATE
        p.font.name = FONT_MAIN

    # Right: comparison table
    tbl_left = left + Inches(6.45)
    tbl_top = Inches(2.35)
    rows, cols = 5, 3
    tbl_w = w - Inches(6.45)
    tbl_h = Inches(4.55)
    table_shape = slide.shapes.add_table(rows, cols, tbl_left, tbl_top, tbl_w, tbl_h)
    table = table_shape.table
    headers = ["Dimension", "Bank-led deal", "Vector clearing"]
    for c, h in enumerate(headers):
        table.cell(0, c).text = h
    data = [
        ("Close / execution", "6–9 mo. syndication", "Programmable close, waitlist-matched"),
        ("All-in cost", "~7.5%+ blended", "3.0% fixed digital debt (target)"),
        ("Equity gap", "~$700M pressure", "More retained equity vs. bank path"),
        ("Secondary liquidity", "Illiquid until exit", "FIFO queue + USYC idle yield"),
    ]
    for r, row in enumerate(data, start=1):
        for c, val in enumerate(row):
            table.cell(r, c).text = val
            for p in table.cell(r, c).text_frame.paragraphs:
                p.font.size = Pt(11)
                p.font.name = FONT_MAIN
                p.font.color.rgb = COLOR_SLATE if c < 2 else COLOR_CYAN
    _style_table_header(table, cols)
    for r in range(1, rows):
        for c in range(cols):
            table.cell(r, c).fill.solid()
            table.cell(r, c).fill.fore_color.rgb = RGBColor(0x0F, 0x12, 0x22)

    _set_notes(slide, notes)


def _add_borrower_math_slide(prs, notes: str):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_background(slide, COLOR_BG)
    _decorate_slide(slide, prs)
    left = Inches(0.55)
    w = prs.slide_width - Inches(1.1)
    title_top = _add_eyebrow_and_title_block(
        slide, left, w, Inches(0.82), "3.0% vs 7.5% — The Math Is Aggressive", None, 26
    )
    _add_visual_caption(
        slide,
        left,
        title_top,
        None,
        w,
        "Two-column rate stack: simple 10-yr interest + sponsor-modeled $652M cash-flow line.",
    )

    rows, cols = 4, 3
    table_shape = slide.shapes.add_table(rows, cols, left, Inches(2.35), w, Inches(2.05))
    table = table_shape.table
    hdr = ["Metric", "Traditional bank path", "Vector"]
    for c, h in enumerate(hdr):
        table.cell(0, c).text = h
    _style_table_header(table, cols)
    table.cell(1, 0).text = "10-yr simple interest (illustr.)"
    table.cell(1, 1).text = "~$1.65B ($2.2B × 7.5% × 10)"
    table.cell(1, 2).text = "~$660M ($2.2B × 3.0% × 10)"
    table.cell(2, 0).text = "Rate differential (simple)"
    table.cell(2, 1).text = "—"
    table.cell(2, 2).text = "~$990M less interest vs. simple bank model"
    table.cell(3, 0).text = "Sponsor model (underwriting)"
    table.cell(3, 1).text = "~$652M cash flow at risk (10 yr)"
    table.cell(3, 2).text = "Fixed stack + waitlist liquidity"
    for r in range(rows):
        for c in range(cols):
            for p in table.cell(r, c).text_frame.paragraphs:
                p.font.size = Pt(12 if r else 12)
                p.font.name = FONT_MAIN
                p.font.color.rgb = COLOR_SLATE if c == 0 else (COLOR_AMBER if r == 3 and c == 1 else COLOR_SLATE)
            if r > 0:
                table.cell(r, c).fill.solid()
                table.cell(r, c).fill.fore_color.rgb = RGBColor(0x0F, 0x12, 0x22)

    tb = slide.shapes.add_textbox(left, Inches(4.55), w * 0.95, Inches(2.4))
    tf = tb.text_frame
    tf.clear()
    _add_bullets(
        tf,
        [
            "Same $2.2B asset — different coupon: programmable terms, not syndicate drift.",
            "Headline opportunity: retain nine figures of cash & equity vs. bank stack (modeled).",
            "Waitlist-only liquidity: investors get process, not a volatile float.",
        ],
        size_pt=16,
        color=COLOR_SLATE,
    )
    _set_notes(slide, notes)


def _add_roadmap_slide(prs, notes: str):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_background(slide, COLOR_BG)
    _decorate_slide(slide, prs)
    left = Inches(0.55)
    w = prs.slide_width - Inches(1.1)
    title_top = _add_eyebrow_and_title_block(
        slide, left, w, Inches(0.82), "195MW Today — $30B Infrastructure Portfolio Tomorrow", None, 24
    )
    _add_visual_caption(
        slide,
        left,
        title_top,
        None,
        w,
        "Roadmap ribbon: cyan milestone cards (Strata-style) + thesis bullets left.",
    )

    # Left thesis
    tb = slide.shapes.add_textbox(left, Inches(2.25), Inches(5.9), Inches(4.85))
    tf = tb.text_frame
    tf.clear()
    _add_bullets(
        tf,
        [
            "Genesis: 195MW / ~$2.2B — prove clearing, settlement, sponsor dashboard.",
            "Phase 2: 3–5 sponsors — $5–8B follow-on programs.",
            "Phase 3: power, fiber, logistics — same rails, new SPVs.",
            "Target: ~$30B AUM — institutional pipeline, not retail hype.",
        ],
        size_pt=15,
        color=COLOR_SLATE,
    )

    # Right roadmap cards
    card_w = Inches(5.85)
    card_left = left + Inches(6.55)
    cards = [
        ("GENESIS · 2026", "195MW data center · $2.2B all-in · pilot clearing + Circle/Jupiter rails", COLOR_CYAN),
        ("SCALE · 2027–28", "Multi-sponsor book · $5–8B programs · repeat SPV + legal playbooks", COLOR_VIOLET),
        ("DOMINANCE · 2029–30", "Multi-asset infrastructure debt · path to ~$30B AUM", COLOR_AMBER),
    ]
    y = Inches(2.2)
    for title, body, accent in cards:
        card = slide.shapes.add_shape(M.ROUNDED_RECTANGLE, card_left, y, card_w, Inches(1.35))
        card.fill.solid()
        card.fill.fore_color.rgb = RGBColor(0x12, 0x16, 0x28)
        card.line.color.rgb = accent
        card.line.width = Pt(2)
        ctf = card.text_frame
        ctf.clear()
        ctf.margin_left = Inches(0.18)
        ctf.margin_top = Inches(0.1)
        p0 = ctf.paragraphs[0]
        p0.text = title
        _apply_run_font(p0.runs[0], 13, bold=True, color=accent)
        p1 = ctf.add_paragraph()
        p1.text = body
        p1.font.size = Pt(12)
        p1.font.color.rgb = COLOR_SLATE
        p1.font.name = FONT_MAIN
        p1.space_after = Pt(4)
        y += Inches(1.48)

    _set_notes(slide, notes)


def _add_appendix_slide(prs, title: str, body: str, notes: str, subtitle_accent: RGBColor):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_background(slide, COLOR_BG)
    _decorate_slide(slide, prs)
    left = Inches(0.55)
    w = prs.slide_width - Inches(1.1)

    panel = slide.shapes.add_shape(M.ROUNDED_RECTANGLE, left, Inches(0.4), w, Inches(6.75))
    panel.fill.solid()
    panel.fill.fore_color.rgb = RGBColor(0x0E, 0x10, 0x1E)
    panel.line.color.rgb = COLOR_VIOLET
    panel.line.width = Pt(1.5)
    p_tf = panel.text_frame
    p_tf.clear()
    p_tf.margin_left = Inches(0.35)
    p_tf.margin_top = Inches(0.28)
    p_tf.word_wrap = True

    h = p_tf.paragraphs[0]
    h.text = title
    _apply_run_font(h.runs[0], 12, bold=True, color=subtitle_accent)

    p2 = p_tf.add_paragraph()
    p2.text = body
    for run in p2.runs:
        _apply_run_font(run, 12, bold=False, color=COLOR_SLATE)
    p2.space_before = Pt(10)

    _set_notes(slide, notes)


def build_presentation() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    _add_branded_slide(
        prs,
        title="$652M. That's What Inefficient Debt Costs a Single Project.",
        visual="Hero numeral + cyan top rail + violet glow — data-center scale, institutional glow.",
        bullets=[
            "195MW hyperscale data center — flagship institutional asset class.",
            "$2.2B all-in build — bank-scale financing requirement.",
            "Traditional 7.5% bank debt burns ~$652M of sponsor cash flow over 10 years (underwriting model).",
            "Vector replaces rate drag with a fixed 3.0% digital debt stack — retain equity, fund construction.",
        ],
        notes=(
            "Open with the number, not the logo. Pause on $652M. "
            "Frame: this is one project, one capital stack. "
            "Transition: friction isn't 'crypto' — it's cost of capital and trapped liquidity."
        ),
        hook_number="$652M",
    )

    _add_friction_slide(
        prs,
        notes=(
            "Speak in infrastructure language: DSCR, covenants, trapped equity. "
            "Avoid token vocabulary here. The pain is structural."
        ),
    )

    _add_branded_slide(
        prs,
        title="Vector: Private Digital Debt Clearing for Infrastructure",
        visual="Flow diagram: Sponsor → Vector SPV → qualified LPs; USDC/USYC rail beneath (glowing panels).",
        bullets=[
            "Private digital clearinghouse on Solana — gated issuance & settlement, not a public coin.",
            "Fixed 3.0% coupon on tokenized project debt — replaces bank spread with programmable terms.",
            "Waitlist-only liquidity loop — demand is queued; stability over speculation.",
            "Circle USDC / USYC for settlement — institutional money movement, not retail volatility.",
        ],
        notes=(
            "Position Vector as infrastructure finance infrastructure. "
            "Emphasize waitlist-only: we engineer scarcity and process, not hype."
        ),
    )

    _add_branded_slide(
        prs,
        title="Built on Institutional-Grade Rails",
        visual="Three pillars: Circle Arc · Token-2022 · Jupiter — violet connectors, cyan labels.",
        bullets=[
            "Circle Arc + CCTP — mint/redeem, treasury-grade USDC flows, cross-chain where required.",
            "Solana Token-2022 — transfer hooks, allowlists, compliance at the ledger.",
            "Anchor bond escrow — custody + default path (program-defined).",
            "Jupiter — routing & lending TVL for secondary and collateralized USDC draws.",
        ],
        notes=(
            "This slide is for CFOs and crypto partners. "
            "Circle: settlement volume. Jupiter: routing + lending TVL. Solana: throughput and programmability."
        ),
    )

    _add_borrower_math_slide(
        prs,
        notes=(
            "Be precise: $652M is the sponsor-modeled cash-flow hit vs. bank stack (fees, timing, equity gap). "
            "The headline rate spread supports a nine-figure retained-capital story."
        ),
    )

    _add_branded_slide(
        prs,
        title="3% Fixed Yield · 90% LTV · Waitlist-Only Liquidity",
        visual="Circular waitlist loop + violet arc: subscribe → vault → USYC baseline → FIFO match.",
        bullets=[
            "Programmable debt notes — real-asset exposure, not a meme ticker.",
            "90% LTV on eligible notes — USDC against face (Jupiter-aligned; demo 1% APR illustrative).",
            "Waitlist-only: matching engine — demand > controlled supply by design.",
            "Queued USDC → USYC / T-bill baseline (~4.85% APY illustrative) — capital never sleeps.",
        ],
        notes=(
            "Contrast with public DEX coins: no open-ended float. "
            "Stability is a feature — waitlist is the product."
        ),
    )

    _add_branded_slide(
        prs,
        title="Capital Never Sits Idle — Liquidity Waterfall",
        visual="Waterfall: LP Vaults → USYC → private orderbook → matched fill (cyan arrows).",
        bullets=[
            "LP Vaults aggregate qualified USDC — KYC-verified, per-series issuance.",
            "Idle balances sweep to USYC-style yield — Treasury-linked baseline until matched.",
            "Private orderbook + FIFO Request Queue — Exit & Loan clear against vault headroom.",
            "Unmatched capital keeps earning baseline — no fire-sale into a public pool.",
        ],
        notes="Walk the waterfall slowly. This is the answer to 'what happens between subscribe and exit.'",
    )

    _add_branded_slide(
        prs,
        title="Private Placement — Not a Public 'Crypto Coin'",
        visual="Contrast grid: chaotic DEX (muted) vs. Vector gated network (violet checkmarks).",
        bullets=[
            "Reg D / Reg S private placement mindset — accredited / QIB paths (jurisdiction-specific).",
            "Pilot: 10 KYC-verified institutional allocators (illustrative) — no retail app.",
            "No exchange listing narrative — secondary liquidity is permissioned & hook-gated.",
            "Each project = distinct legal entity & series — Terracap, Phoenix Ridge, Atlas Row (prototype).",
        ],
        notes=(
            "General counsel will love this slide. "
            "Emphasize niche network: small, known counterparties; not Twitter speculation."
        ),
    )

    _add_branded_slide(
        prs,
        title="Vector Earns When Deals Clear",
        visual="Fee matrix: issuance %, clearing bps, vault spread — amber totals row.",
        bullets=[
            "Success-based issuance fee — e.g. ~0.75% at close (vs. 2–3% traditional tables).",
            "Clearing & matching fees — per fill on the private orderbook / queue.",
            "Vault / yield spread — bps on USYC routing & idle liquidity.",
            "Alignment: no clear, no revenue — conviction over vanity TVL.",
        ],
        notes=(
            "Keep fees competitive vs. IB and placement agents. "
            "Vector monetizes process and software, not hidden carry."
        ),
    )

    _add_roadmap_slide(
        prs,
        notes=(
            "This is a sponsor's strategic roadmap. "
            "Show discipline: one perfect pilot, then copy-paste legal and tech."
        ),
    )

    _add_branded_slide(
        prs,
        title="Compliance & Legal — SPVs + 2026 Stablecoin Framework",
        visual="Org chart + shield iconography: SPV stack + Token-2022 policy engine (violet).",
        bullets=[
            "Isolated SPV per project — bankruptcy-remote ring-fence; clean investor recourse.",
            "Token-2022 hooks enforce KYC / transfer rules — policy follows the instrument.",
            "2026 stablecoin framework — USDC as regulated payment stablecoin partner where applicable.",
            "PPM, subscription, custody — private credit docs, faster settlement.",
        ],
        notes=(
            "Don't overclaim legal outcomes — frame as intent and structure. "
            "Invite counsel early; Circle/Jupiter as technical and compliance partners."
        ),
    )

    _add_branded_slide(
        prs,
        title="The Genesis Block — Pilot Launch",
        visual="Hero CTA panel: cyan border, Q3 2026, ‘Join the pilot’ — high energy close.",
        bullets=[
            "Pilot: Q3 2026 — devnet → audited mainnet path.",
            "First asset: Terracap ‘Northern Lights’ 195MW — Larry issuance track.",
            "Ask: sponsor partnership + Circle (Arc / USDC / USYC) + Jupiter (routing / lending TVL).",
            "The waitlist is open. The cap table is not.",
        ],
        notes=(
            "Close with urgency and selectivity. "
            "Ask for a second meeting and a term sheet on the pilot, not vague 'exploration.'"
        ),
    )

    larry_body = (
        "Larry — quick version. You're staring at a two-point-two billion dollar data center with a real problem: "
        "the bank wants seven-and-a-half percent, and that coupon doesn't just show up on a spreadsheet — it walks out "
        "of your equity story. We're talking on the order of six hundred fifty million dollars of cash flow that never "
        "makes it to your balance sheet over ten years, plus a massive equity hole to fill before you even pour concrete.\n\n"
        "Vector isn't asking you to 'buy crypto.' We're a private placement and clearing layer: we bring qualified "
        "institutional capital into a fixed three percent debt instrument tied to your project, with dollar settlement "
        "through regulated stablecoin rails. You keep more equity, you lock a lower cost of capital, and your investors "
        "get a waitlisted, controlled liquidity path — not a casino ticket.\n\n"
        "Think of it this way: same asset, same cash flows, different plumbing. The plumbing cuts your interest burden, "
        "shrinks the equity you have to give away, and gives your lenders a professional secondary and collateral workflow "
        "when they need liquidity — without turning your deal into a public coin. If you're open to it, I'd like to walk "
        "your CFO through the term sheet and the pilot timeline — we're targeting a Q3 launch with you as the anchor sponsor."
    )
    _add_appendix_slide(
        prs,
        title="APPENDIX A — Larry Conversation (2-Minute Elevator Pitch)",
        body=larry_body,
        notes=(
            "Deliver at ~130–150 words per minute for ~2 minutes. "
            "Emphasize: cost of capital, equity retention, liquidity without public speculation. "
            "Avoid: on-chain jargon, token tickers, 'DeFi'."
        ),
        subtitle_accent=COLOR_AMBER,
    )

    partner_body = (
        "Subject: Vector RWA — High-Volume Institutional Partner for USDC Minting, Settlement, and Solana TVL\n\n"
        "Team — Vector is building a private digital clearinghouse for institutional infrastructure debt, launching with a "
        "195MW / ~$2.2B data center financing. We settle in USDC and USYC-style yield sleeves, route idle liquidity through "
        "Treasury-baseline products, and use Solana Token-2022 for compliance-grade transfer controls — waitlist-only "
        "liquidity by design, stability over speculation.\n\n"
        "For Circle: we are not a retail meme flow. We are a pipeline of gated, KYC'd LPs and sponsor-led issuance that "
        "will drive repeated USDC minting, redemption, and treasury-style USYC utilization at institutional ticket sizes. "
        "We want Arc / Programmable Wallet integration, CCTP where needed, and a direct line on enterprise stablecoin policy "
        "as 2026 legislation matures.\n\n"
        "For Jupiter: Vector anchors on Solana for throughput and programmability. We need best-execution routing, "
        "deep liquidity for secondary exits, and lending-style USDC draws against eligible note collateral — TVL that "
        "compounds with every new infrastructure SPV we onboard.\n\n"
        "We're asking for technical partnership, co-marketing with the institutional desk, and priority integration support "
        "for our Q3 pilot. Happy to share architecture diagrams, compliance memo, and transaction volume model — "
        "we intend to be one of your largest non-retail, non-speculative USDC use cases in real-world asset finance.\n\n"
        "— Vector RWA / Institutional Partnerships"
    )
    _add_appendix_slide(
        prs,
        title="APPENDIX B — Technical Partner Outreach (Circle / Jupiter)",
        body=partner_body,
        notes=(
            "Customize greeting with named partner leads. "
            "Attach one-pager and architecture PDF. "
            "Tone: institutional, volume-forward, compliance-aware."
        ),
        subtitle_accent=COLOR_CYAN,
    )

    return prs


def main():
    out_dir = Path(__file__).resolve().parent
    out_path = out_dir / "vector-rwa-pitch.pptx"
    prs = build_presentation()
    prs.save(str(out_path))
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
