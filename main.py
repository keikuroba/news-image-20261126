#!/usr/bin/env python3
"""news-image-20261126 entrypoint.

Draws a one-page broadsheet that sums up the world news of Thursday
26 November 2026 and writes it to /output/entry.png.

Pure Pillow drawing from the verified notes in news-notes.md: no network,
no clock, no randomness, so two runs write byte-identical PNGs.
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PATH = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")

W = H = 1024
MARGIN = 36
PAPER = (247, 243, 234)
INK = (17, 17, 17)
RED = (178, 34, 34)
GREY = (90, 86, 78)

SERIF_BOLD = os.path.join(HERE, "fonts", "DejaVuSerif-Bold.ttf")
SANS = os.path.join(HERE, "fonts", "DejaVuSans.ttf")
SANS_BOLD = os.path.join(HERE, "fonts", "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap returning a list of lines that fit max_width."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=fnt) <= max_width:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def draw_centered(draw, y, text, fnt, fill=INK):
    draw.text((W // 2, y), text, font=fnt, fill=fill, anchor="ma")


def draw_block(draw, x, y, width, kicker, headline, body, head_size,
               body_size, head_lines=2, body_lines=3):
    """One story block: red kicker, serif headline, sans body. Returns y end."""
    kf = font(SANS_BOLD, 17)
    hf = font(SERIF_BOLD, head_size)
    bf = font(SANS, body_size)
    draw.text((x, y), kicker, font=kf, fill=RED)
    y += 26
    for line in wrap(draw, headline, hf, width)[:head_lines]:
        draw.text((x, y), line, font=hf, fill=INK)
        y += head_size + 6
    y += 2
    for line in wrap(draw, body, bf, width)[:body_lines]:
        draw.text((x, y), line, font=bf, fill=INK)
        y += body_size + 7
    return y


def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead
    draw_centered(draw, 26, "THE WORLD IN ONE IMAGE",
                  font(SERIF_BOLD, 58))
    draw.line([(MARGIN, 108), (W - MARGIN, 108)], fill=INK, width=3)
    draw_centered(draw, 120, "THURSDAY, 26 NOVEMBER 2026",
                  font(SANS_BOLD, 22))
    draw.line([(MARGIN, 152), (W - MARGIN, 152)], fill=INK, width=1)

    # Lead story 1 — full width
    draw_block(
        draw, MARGIN, 172, W - 2 * MARGIN,
        "ECONOMY  ·  WASHINGTON",
        "US proposes new tariffs on 14 trading partners",
        "Washington unveiled country-specific tariffs on 14 economies — "
        "including China, the EU, Japan and India — aimed at what it calls "
        "structural factory overcapacity. The highest rates hit China, "
        "blamed for flooding world markets with cheap exports.",
        head_size=38, body_size=21, head_lines=2, body_lines=3,
    )
    draw.line([(MARGIN, 398), (W - MARGIN, 398)], fill=INK, width=1)

    # Leads 2-5 — two-by-two grid
    col_w = (W - 2 * MARGIN - 28) // 2
    x2 = MARGIN + col_w + 28
    stories = [
        ("DISASTER  ·  EGYPT",
         "Fuel tanker fire kills at least 31 on Cairo ring road",
         "A fuel tanker overturned and burst into flames on a busy highway "
         "around Cairo; at least 31 people died and about 21 were hurt, "
         "Egypt's health ministry said. Flames spread to nearby cars."),
        ("CONFLICT  ·  MIDDLE EAST",
         "Houthis attack Saudi ports and Ras Tanura refinery",
         "Yemen's Houthis claimed attacks on Saudi Arabia, including the "
         "Ras Tanura refinery and the Riyadh finance district. Oil prices "
         "rose more than 1%. Two ships struck Iranian mines near Hormuz."),
        ("CONFLICT  ·  UKRAINE",
         "Ukraine strikes Russian airbase, five planes damaged",
         "Ukraine said it hit five Russian military jets at Savasleyka "
         "airfield in the Nizhny Novgorod region. Kyiv was also hit by "
         "ballistic missiles."),
        ("SPACE  ·  CHINA",
         "First Pakistani astronaut reaches China's space station",
         "Pakistan's Muhammad Zeeshan Ali reached China's Tiangong station "
         "aboard Shenzhou-24 — the first foreign national to join it."),
    ]
    y_top = 420
    y_bot = 668
    for i, (kicker, headline, body) in enumerate(stories):
        x = MARGIN if i % 2 == 0 else x2
        y = y_top if i < 2 else y_bot
        draw_block(draw, x, y, col_w, kicker, headline, body,
                   head_size=27, body_size=19, head_lines=3, body_lines=4)
    draw.line([(MARGIN, 640), (W - MARGIN, 640)], fill=GREY, width=1)
    draw.line([(MARGIN + col_w + 14, 420), (MARGIN + col_w + 14, 896)],
              fill=GREY, width=1)

    # Ticker strip
    draw.rectangle([(0, 916), (W, 982)], fill=INK)
    ticker = ("Nasdaq nears bear market amid AI stock sell-off  •  "
              "Kim Jong Un calls for wider deployment of tactical nuclear "
              "weapons  •  Duran Duran guitarist Andy Taylor dies at 65  •  "
              "Jennifer Barreto wins Miss Universe 2026  •  Liverpool beat "
              "Club Brugge 3–0  •  Macy's Thanksgiving Day Parade postponed "
              "for the first time ever")
    tf = font(SANS, 18)
    for line in wrap(draw, ticker, tf, W - 2 * MARGIN)[:3]:
        draw.text((MARGIN, 922 + (wrap(draw, ticker, tf, W - 2 * MARGIN).index(line)) * 0),
                  line, font=tf, fill=(240, 236, 228))
    # Ticker lines are drawn one by one below (kept simple: three rows)
    lines = wrap(draw, ticker, tf, W - 2 * MARGIN)[:3]
    y = 924
    for line in lines:
        draw.text((MARGIN, y), line, font=tf, fill=(240, 236, 228))
        y += 22

    # Footer
    draw_centered(draw, 994, "Sources: Reuters  ·  BBC  ·  EIN Presswire",
                  font(SANS, 15), fill=GREY)
    return img


def main():
    img = build()
    out_dir = os.path.dirname(OUTPUT_PATH)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    img.save(OUTPUT_PATH, format="PNG")
    print("wrote %s (%dx%d)" % (OUTPUT_PATH, W, H))


if __name__ == "__main__":
    main()
