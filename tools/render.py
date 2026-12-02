#!/usr/bin/env python3
"""Render Apex Fitness NYC Instagram graphics from a batch spec.

Usage: python3 tools/render.py batches/<batch-id>/spec.json
Writes JPEGs (1080x1350, 4:5) next to the spec: p<post>-<slide>.jpg
"""
import json
import os
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
BG = (14, 17, 22)
PANEL = (24, 29, 37)
ACCENT = (245, 165, 36)
WHITE = (245, 247, 250)
MUTED = (178, 188, 200)
MARGIN = 96

FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, f"Inter-{name}.otf"), size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_block(draw, lines, fnt, x, y, fill, spacing):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def header(draw, kicker, n):
    draw.text((MARGIN, 84), kicker.upper(), font=font("Bold", 28), fill=ACCENT)
    if n:
        f = font("Medium", 28)
        tw = draw.textlength(n, font=f)
        draw.text((W - MARGIN - tw, 84), n, font=f, fill=MUTED)
    draw.rectangle([MARGIN, 134, MARGIN + 72, 140], fill=ACCENT)


def footer(draw, swipe):
    draw.text((MARGIN, H - 120), "APEX FITNESS NYC", font=font("ExtraBold", 28), fill=WHITE)
    draw.text((MARGIN, H - 80), "@apex.fitnessnyc", font=font("Regular", 26), fill=MUTED)
    if swipe:
        f = font("Bold", 30)
        t = "SWIPE  →"
        tw = draw.textlength(t, font=f)
        draw.text((W - MARGIN - tw, H - 100), t, font=f, fill=ACCENT)


def render_slide(slide, out_path, total_slides, idx):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    kind = slide.get("v", "tip")
    n = f"{idx}/{total_slides}" if total_slides > 1 else ""
    header(d, slide.get("kicker", "Apex Fitness NYC"), n)
    max_w = W - 2 * MARGIN
    title = slide["t"]
    lines = slide.get("s", [])

    if kind in ("cover", "single"):
        size = 104 if kind == "cover" else 96
        tf = font("ExtraBold", size)
        while True:
            tl = wrap(d, title, tf, max_w)
            if len(tl) <= 5 or size <= 64:
                break
            size -= 6
            tf = font("ExtraBold", size)
        block_h = len(tl) * (size + 14)
        y = 250
        y = draw_block(d, tl, tf, MARGIN, y, WHITE, 14) + 30
        bf = font("Medium", 42)
        for ln in lines:
            for sub in wrap(d, ln, bf, max_w):
                d.text((MARGIN, y), sub, font=bf, fill=MUTED)
                y += 42 + 14
            y += 22
    elif kind == "tip":
        tf = font("ExtraBold", 80)
        tl = wrap(d, title, tf, max_w)
        y = 260
        y = draw_block(d, tl, tf, MARGIN, y, WHITE, 12) + 50
        bf = font("Medium", 44)
        for ln in lines:
            wrapped = wrap(d, ln, bf, max_w - 70)
            h = len(wrapped) * (44 + 12) + 40
            d.rounded_rectangle([MARGIN, y, W - MARGIN, y + h], radius=22, fill=PANEL)
            d.rectangle([MARGIN, y + 18, MARGIN + 8, y + h - 18], fill=ACCENT)
            ty = y + 20
            for sub in wrapped:
                d.text((MARGIN + 40, ty), sub, font=bf, fill=WHITE)
                ty += 44 + 12
            y += h + 24
    elif kind == "cta":
        tf = font("ExtraBold", 88)
        tl = wrap(d, title, tf, max_w)
        y = 260
        y = draw_block(d, tl, tf, MARGIN, y, WHITE, 14) + 30
        bf = font("Medium", 42)
        for ln in lines:
            for sub in wrap(d, ln, bf, max_w):
                d.text((MARGIN, y), sub, font=bf, fill=MUTED)
                y += 42 + 14
            y += 12
        btn = slide.get("button", "DM “APEX” to start")
        bfont = font("ExtraBold", 48)
        by = max(y + 50, 820)
        d.rounded_rectangle([MARGIN, by, W - MARGIN, by + 130], radius=26, fill=ACCENT)
        tw = d.textlength(btn, font=bfont)
        d.text(((W - tw) / 2, by + 36), btn, font=bfont, fill=BG)

    footer(d, swipe=(kind == "cover" and total_slides > 1))
    img.save(out_path, "JPEG", quality=92, optimize=True)


def main(spec_path):
    with open(spec_path) as fh:
        spec = json.load(fh)
    base = os.path.dirname(spec_path)
    for post in spec["posts"]:
        slides = post["slides"]
        for i, s in enumerate(slides, 1):
            out = os.path.join(base, f"p{post['id']}-{i}.jpg")
            render_slide(s, out, len(slides), i)
            print(out)


if __name__ == "__main__":
    main(sys.argv[1])
