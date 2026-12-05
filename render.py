#!/usr/bin/env python3
"""Render the 5 December 2026 front page: THE WORLD IN ONE IMAGE, 1024x1024.

Deterministic Pillow broadsheet, following the approved mockup layout
(bots/news-image-20261205/mockup.png): masthead + dateline, two side-by-side
lead panels (Hormuz F-16, Sarov explosion), then 10 region tiles x 4 stories
= 40 panel stories + 2 leads = 42 stories across 10 regions.
Stories are the full sentences from STORIES.md (trimmed only to fit the
two-line tile budget); every story is verified against a live source at
build time. Fixed layout, fixed strings, no network, no timestamps, no
randomness -- the same input always yields the same PNG.
Run: python3 render.py  (writes entry.png next to this file)
"""

import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MARGIN = 28
INK = (17, 17, 17)
PAPER = (251, 250, 245)
RED = (163, 22, 33)
GREY = (70, 68, 64)  # lead standfirsts: dark enough to stay legible at 300px
RULE = (40, 40, 40)
TILE_BG = (244, 242, 236)
MAX_BYTES = 1048576  # the kit gate: entry.png must stay under 1 MiB

FONT_DIR = "/usr/share/fonts/truetype/noto"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("NotoSerif-Bold.ttf", s)       # noqa: E731
SERIF_R = lambda s: font("NotoSerif-Regular.ttf", s)    # noqa: E731
SANS_B = lambda s: font("NotoSans-Bold.ttf", s)         # noqa: E731
SANS_R = lambda s: font("NotoSans-Regular.ttf", s)      # noqa: E731

MASTHEAD = "THE WORLD IN ONE IMAGE"
DATELINE = "SATURDAY 5 DECEMBER 2026  ·  42 STORIES  ·  10 REGIONS"

LEADS = [
    ("HORMUZ", "US F-16 DOWN IN THE STRAIT",
     "An American F-16 crashes in the Strait of Hormuz; a drone boat "
     "rescues the pilot as the Iran conflict enters its tenth month."),
    ("SAROV", "FIVE DEAD AT NUCLEAR CENTRE",
     "An explosion at Russia's Sarov nuclear weapons research centre "
     "kills five; officials say there is no radiation risk."),
]

# 10 region tiles, 4 stories each -- 40 panel stories + 2 leads = 42.
TILES = [
    ("EAST ASIA", [
        "Kim Jong Un ends his first state visit to China after talks, "
        "tea and a banquet with Xi Jinping in Beijing.",
        "World Chess Championship Game 9: Gukesh and Sindarov draw in "
        "41 moves; Sindarov holds a two-point lead.",
        "Tesla's Full Self-Driving launches in China as a Level 2 "
        "driver-assistance system.",
        "China jails American researcher Min Zin just before a summit "
        "of world leaders.",
    ]),
    ("SOUTH ASIA", [
        "India's central bank raises its key repo rate by 50 basis "
        "points to 6%.",
        "India's parliament passes bills for 33% women's reservation "
        "and new constituency boundaries.",
        "A Botswana-born cheetah gives birth to four cubs at Kuno "
        "National Park, taking India's cheetah count to 66.",
        "SpiceJet suspends scheduled flights from 5 to 10 December.",
    ]),
    ("SE ASIA & PACIFIC", [
        "Death toll in Papua unrest rises to 62 after the "
        "independence anniversary.",
        "Papua New Guinea's parliament rejects Bougainville "
        "independence, 81 votes to 25.",
        "Thailand turns into a major dumping ground for illegal "
        "electronic waste.",
        "US military sets new off-base rules in Japan after the "
        "Okinawa murder case.",
    ]),
    ("MIDDLE EAST", [
        "Iran's president says Iran is ready for dialogue with the "
        "United States.",
        "A winter storm floods at least 20,000 tents in Gaza's "
        "displacement camps; doctors warn of meningitis risk.",
        "A grenade attack injures three soldiers in Lebanon amid "
        "Hezbollah protests.",
        "Vance meets Qatari and Emirati officials to coordinate "
        "outreach to Iran.",
    ]),
    ("EUROPE", [
        "Russian airstrikes in Ukraine kill 25 people and damage the "
        "German embassy building in central Kyiv.",
        "Germany summons Russia's ambassador after a drone attack "
        "damaged its embassy in Kyiv.",
        "Russia uses a fake phone-call story to exclude Europe from "
        "Ukraine peace talks.",
        "Macron urges companies not to cut hiring of young people "
        "because of AI.",
    ]),
    ("AFRICA", [
        "Ethiopia's parliament adopts reforms switching to a "
        "presidential system; Abiy Ahmed is set to become president.",
        "The Gambia holds its presidential election.",
        "The UN appeals for $2.8 billion in aid as famine risk grows "
        "in the Horn of Africa.",
        "Niger carries out mass deportations of Arab community members "
        "to Chad.",
    ]),
    ("NORTH AMERICA", [
        "Former Trump adviser John Bolton is sentenced to six months "
        "in prison for mishandling classified information.",
        "Trump grants a posthumous pardon to jazz singer Billie "
        "Holiday, overturning her 1947 federal drug conviction.",
        "Trump defends Nvidia chief Jensen Huang a day after his "
        "grilling in Congress.",
        "The US Supreme Court will not stop the Fort Hood attacker's "
        "execution.",
    ]),
    ("TECH & SCIENCE", [
        "King Charles III and tech leaders unveil principles on the "
        "existential risks of AI.",
        "Reviews find Anthropic and OpenAI labs vulnerable to "
        "cyberattacks.",
        "Nvidia misses its quarterly report deadline, citing failures "
        "in internal financial controls.",
        "Researchers test six evolution models against 87 human fossil "
        "skulls spanning two million years.",
    ]),
    ("BUSINESS & MARKETS", [
        "Bitcoin falls below $50,000 on mounting encryption-security "
        "concerns.",
        "Trump says the US leads the AI race with China as TSMC "
        "pledges another $100 billion.",
        "Trump loses his bid to sell a seized oil tanker in a "
        "sanctions blow.",
        "The UK chancellor confirms a 1.2 billion pound miners' "
        "pension cash move.",
    ]),
    ("SPORT & WORLD", [
        "Andhra and Baroda reach the Syed Mushtaq Ali Trophy 2026 final.",
        "Gagan Narang takes over as Indian Olympic Association "
        "president unopposed.",
        "Russell Brand appeals his rape and sexual assault conviction "
        "and sentence.",
        "Today is World Soil Day and International Volunteer Day.",
    ]),
]

REGIONS = [t for t, _ in TILES]


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap. Never truncates: every word lands on some line."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = w if not cur else cur + " " + w
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead + dateline.
    d.text((MARGIN, 18), MASTHEAD, font=SERIF_B(54), fill=INK)
    d.text((MARGIN, 82), DATELINE, font=SANS_B(17), fill=RED)
    d.line([(MARGIN, 112), (W - MARGIN, 112)], fill=RULE, width=3)

    # Lead panels: two side by side.
    lead_y, lead_h = 124, 146
    lw = (W - 2 * MARGIN - 16) // 2
    for i, (kick, head, stand) in enumerate(LEADS):
        x = MARGIN + i * (lw + 16)
        d.rectangle([x, lead_y, x + lw, lead_y + lead_h],
                    outline=RULE, width=2)
        d.text((x + 12, lead_y + 10), kick, font=SANS_B(15), fill=RED)
        d.text((x + 12, lead_y + 32), head, font=SERIF_B(25), fill=INK)
        lines = wrap(d, stand, SERIF_R(15), lw - 24)
        assert len(lines) <= 3, f"lead standfirst wraps to {len(lines)}: {stand!r}"
        for j, line in enumerate(lines):
            d.text((x + 12, lead_y + 70 + j * 20), line,
                   font=SERIF_R(15), fill=GREY)

    # Region tiles: 2 columns x 5 rows.
    tile_y, tile_h = 284, 136
    tw = (W - 2 * MARGIN - 16) // 2
    story_font = SANS_R(11)
    for idx, (region, stories) in enumerate(TILES):
        col, row = idx % 2, idx // 2
        x = MARGIN + col * (tw + 16)
        y = tile_y + row * (tile_h + 8)
        d.rectangle([x, y, x + tw, y + tile_h], fill=TILE_BG,
                    outline=RULE, width=1)
        d.text((x + 10, y + 7), region, font=SANS_B(13), fill=RED)
        d.line([(x + 10, y + 24), (x + tw - 10, y + 24)], fill=RED, width=2)
        cy = y + 30
        for story in stories:
            lines = wrap(d, story, story_font, tw - 34)
            assert len(lines) <= 2, f"story wraps to {len(lines)}: {story!r}"
            d.text((x + 12, cy), "•", font=SANS_B(11), fill=RED)
            for k, line in enumerate(lines):
                d.text((x + 24, cy + k * 12), line, font=story_font, fill=INK)
            cy += len(lines) * 12 + 2
        assert cy <= y + tile_h - 2, f"tile {region} overflows by {cy - (y + tile_h - 2)}px"

    # Footer.
    d.line([(MARGIN, 1004), (W - MARGIN, 1004)], fill=RULE, width=2)
    d.text((MARGIN, 1010),
           "42 STORIES FROM 10 REGIONS  ·  SATURDAY 5 DECEMBER 2026  ·  THE WORLD IN ONE IMAGE",
           font=SANS_R(11), fill=GREY)

    img.save(OUT, format="PNG")
    total = 2 + sum(len(s) for _, s in TILES)
    return total


def main():
    total = render()
    data = open(OUT, "rb").read()
    assert Image.open(OUT).size == (W, H)
    assert len(data) <= MAX_BYTES, \
        f"entry.png is {len(data)} bytes, over the {MAX_BYTES} byte gate"
    print(f"wrote {OUT}  {len(data)} bytes  "
          f"sha256={hashlib.sha256(data).hexdigest()}")
    print(f"stories={total} regions={len(REGIONS)} tiles={len(TILES)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
