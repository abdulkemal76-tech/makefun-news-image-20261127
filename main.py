#!/usr/bin/env python3
"""Draw the world news of Friday 27 November 2026 as one dense broadsheet.

Pure Python 3 standard library. No network, no randomness, no clock.
Every pixel is drawn at runtime by this program: a hand-built 5x7 bitmap
font, a software RGB pixel buffer, and a from-scratch PNG writer.
Output: <MAKEFUN_OUTPUT_DIR>/entry.png (default /output), 1024x1024.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 229)
INK = (25, 25, 25)
FAINT = (120, 112, 96)
RULE = (200, 190, 168)
RED = (163, 22, 33)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, one row per string, '1' is ink. Uppercase, digits
# and the punctuation this broadsheet needs. Written for this entry.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        for i in range(w * h):
            self.px[i * 3] = bg[0]
            self.px[i * 3 + 1] = bg[1]
            self.px[i * 3 + 2] = bg[2]

    def dot(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.dot(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def circle(self, cx, cy, r, color):
        # Midpoint circle outline.
        x, y, d = 0, r, 1 - r
        while x <= y:
            for sx, sy in ((x, y), (y, x), (-x, y), (-y, x),
                           (x, -y), (y, -x), (-x, -y), (-y, -x)):
                self.dot(cx + sx, cy + sy, color)
            x += 1
            if d < 0:
                d += 2 * x + 1
            else:
                y -= 1
                d += 2 * (x - y) + 1

    def text(self, x, y, s, scale=1, color=INK, bold=False):
        # The bitmap font is uppercase-only; fold every string up front
        # so mixed-case story text renders in full instead of as gaps.
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
                        if bold:
                            self.rect(cx + col * scale + 1, y + row * scale,
                                      scale, scale, color)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale=1):
        return max(0, len(s) * 6 * scale - scale)

    def text_center(self, y, s, scale=1, color=INK, bold=False, cx=512):
        x = cx - self.text_width(s, scale) // 2
        self.text(x, y, s, scale, color, bold)
        return x


def wrap(cv, s, max_w, scale=1):
    """Greedy word wrap into lines no wider than max_w pixels."""
    words = s.split(' ')
    lines, cur = [], ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if cv.text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- stories
# (headline, summary, source) — every story happened or was first reported
# on Friday 27 November 2026; sources are named in stories.md.
LEADS = [
    ("KIM HALTS MILITARY AID TO RUSSIA",
     "UKRAINIAN INTELLIGENCE SAYS PYONGYANG HAS FROZEN SUPPORT FOR MOSCOW."),
    ("EU PUSHES 1.7 TRILLION EURO BUDGET DEAL",
     "LEADERS IN BRUSSELS WORK A SECOND DAY ON THE BUDGET AND A NEW UKRAINE LOAN."),
    ("BLACK FRIDAY: CAUTIOUS SHOPPERS",
     "US SHOPPERS HEAD OUT AS ADOBE FORECASTS $12.9BN ONLINE, UP 9.2% ON LAST YEAR."),
]

SECTIONS = [
    ("ASIA", (29, 78, 137), [
        ("KIM HALTS MILITARY AID TO RUSSIA",
         "Ukrainian intelligence says Pyongyang has frozen support for Moscow.",
         "UKR INTEL"),
        ("CHINA VOWS TARIFF RETALIATION",
         "Beijing says it will hit back at Trump's latest tariff proposals.",
         "REPORTS"),
        ("INDIA REJECTS US OVERCAPACITY CHARGE",
         "New Delhi disputes US claims of industrial overcapacity.",
         "REPORTS"),
        ("TEAR GAS AT BANGLADESH PAY PROTESTS",
         "Police use tear gas on textile workers demonstrating over wages.",
         "REPORTS"),
        ("HASINA RETURN PUTS BANGLADESH ON EDGE",
         "The ousted PM's planned homecoming deepens Dhaka-Delhi tensions.",
         "BBC"),
        ("MYANMAR DEFIES GENOCIDE RULING",
         "The government says it will not abide by parts of the ruling.",
         "REPORTS"),
        ("BLAST AT THAI REFINERY INJURES SEVEN",
         "An explosion at an oil refinery injures seven, four seriously.",
         "REPORTS"),
    ]),
    ("EUROPE", (46, 107, 52), [
        ("EU PUSHES 1.7 TRILLION EURO BUDGET DEAL",
         "Leaders work a second day on the budget and a new Ukraine loan.",
         "EURONEWS"),
        ("UKRAINE SAYS IT HIT SAVASLEYKA AIR BASE",
         "Kyiv says it damaged three MiG-31s and two Su-34s; Moscow silent.",
         "UKR STAFF"),
        ("TRUMP: ASKED PUTIN TO PULL BACK",
         "Trump says he asked Putin to pull back military aggression in Europe.",
         "REPORTS"),
        ("KUSHNER: TALKS HALTED OVER PUTIN CLAIM",
         "Talks stalled after an alleged attack on Putin's home that the US says did not happen.",
         "REPORTS"),
        ("LONDON TUBE DRIVERS BEGIN 8-DAY STRIKE",
         "Underground drivers start the first of eight winter strike days.",
         "REPORTS"),
        ("ESTONIA TO CLOSE RAIL BORDER WITH RUSSIA",
         "Estonia moves to shut its rail border over Russian interference.",
         "REPORTS"),
        ("FRANCE WARNS OF UNPRECEDENTED CYBER THREAT",
         "The French cyber chief urges collective action against the threat.",
         "AL JAZEERA"),
        ("AFP HIT BY CYBERATTACK",
         "The global news agency reports an attack and shuts its platform.",
         "AL JAZEERA"),
    ]),
    ("NORTH AMERICA", (163, 22, 33), [
        ("BLACK FRIDAY: CAUTIOUS SHOPPERS, RECORD FORECAST",
         "Adobe forecasts $12.9bn in US online sales for the day, up 9.2%.",
         "REUTERS"),
        ("WALL ST REOPENS FOR SHORT BLACK FRIDAY SESSION",
         "Futures point higher after the Dow's late comeback on Wednesday.",
         "BARRON'S"),
        ("US APPROVES $622M F-16 SALE TO UKRAINE",
         "The State Department authorises F-16 equipment worth $622 million.",
         "REPORTS"),
        ("VANCE: HUANG WILL NEED NO PARDON",
         "Vance defends the Nvidia chief as a formal DOJ inquiry is reported.",
         "REPORTS"),
        ("POPE LEO XIV TO VOTE IN US MIDTERMS BY MAIL",
         "The Pope, a dual US-Vatican citizen, applies for a mail-in ballot.",
         "MUNICH EYE"),
        ("MEXICO BACKS CUBA, OPPOSES BLOCKADES",
         "President Sheinbaum reaffirms solidarity with Cuba.",
         "XINHUA"),
        ("BANFF WARNS ON THIN ICE AFTER FATAL ACCIDENT",
         "Officials warn skaters after a fatal accident on thin ice.",
         "REPORTS"),
    ]),
    ("SOUTH AMERICA", (180, 83, 9), [
        ("ARGENTINA SENATE VOTES TO SUSPEND 2027 PRIMARIES",
         "The Senate votes to scrap primaries ahead of the 2027 race.",
         "AL JAZEERA"),
        ("ARGENTINA BARS CENTRAL BANK MONEY PRINTING",
         "Congress bars the bank from printing money to fund spending.",
         "AL JAZEERA"),
        ("BRAZIL NAMES TRABUCO FINANCE MINISTER",
         "Bradesco chairman Luiz Carlos Trabuco is set to take the post.",
         "REPORTS"),
        ("BRAZIL CONDEMNS TRUMP TARIFF PROPOSALS",
         "Brasilia condemns Washington's latest tariff proposals.",
         "REPORTS"),
    ]),
    ("AFRICA", (107, 63, 160), [
        ("OVERBERG WILDFIRE DESTROYS 24 HOMES",
         "A South African wildfire burns 25,000 hectares and 24 homes.",
         "THE PROFILER"),
        ("RAND FIRMS; RATINGS REVIEWS DUE FRIDAY",
         "The rand strengthens to R17.43 as Moody's and S&P reviews loom.",
         "REUTERS"),
        ("MLAMBO-NGUKA TO GET STATE FUNERAL SATURDAY",
         "The former deputy president, dead at 71, gets a category 2 funeral.",
         "PRESIDENCY"),
        ("ANC WEIGHS GAUTENG POWER-SHARING PACT",
         "The ANC executive meets on a deal handing ActionSA two mayoralties.",
         "BUSINESS DAY"),
    ]),
    ("MIDDLE EAST", (15, 118, 110), [
        ("IRAN FM CALLS KUWAIT ATTACK SUSPICIOUS",
         "Araghchi calls the deadly attack a 'pre-cooked recipe' for war.",
         "AL JAZEERA"),
        ("FOUR HURT IN IRANIAN ATTACK ON KUWAIT SITE",
         "Kuwait's defence ministry says four were hurt at a critical site.",
         "KUWAIT DM"),
        ("GCC CONDEMNS IRAN ATTACK ON KUWAIT",
         "The Gulf council denounces the assault on a vital Kuwaiti site.",
         "REPORTS"),
        ("IRAQ JAILS EIGHT FRENCHMEN FOR LIFE OVER ISIS",
         "An Iraqi court sentences eight French nationals over IS membership.",
         "REPORTS"),
        ("IRAQ JUDGE TO CONVENE NATIONAL DIALOGUE",
         "Iraq's top judge will convene talks on the Erbil-Baghdad disputes.",
         "REPORTS"),
        ("SAUDI COALITION SAYS IT HIT 50 HOUTHI SITES",
         "The coalition says it destroyed 50 Houthi installations in Yemen.",
         "REPORTS"),
        ("HOUTHIS CLAIM STRIKES ON SAUDI JIZAN PORTS",
         "The Houthis claim strikes on Saudi ports after a Hodeidah attack.",
         "REPORTS"),
        ("ISRAEL WARNS IRAN BUILDING CHEMICAL WEAPONS",
         "Israel cautions that Iran is developing a chemical weapons program.",
         "REPORTS"),
    ]),
    ("OCEANIA", (51, 65, 85), [
        ("NZ ELECTION: COALITION LOSES MAJORITY",
         "Final results confirm the coalition lost its majority; a new vote is possible.",
         "THE GUARDIAN"),
        ("NZ FIREFIGHTERS BEGIN 10-HOUR STRIKES",
         "The first of a series of 10-hour strikes begins; defence crews cover stations.",
         "NZ DIARY"),
        ("$32BN AI DATA CENTRE GETS GREEN LIGHT",
         "An Anthropic-backed Queensland proposal wins environmental approval.",
         "GREENPEACE"),
        ("QANTAS AND AIR NZ JETS TOO CLOSE AT SYDNEY",
         "Two jets come too close at Sydney airport; the ATSB will investigate.",
         "THE GUARDIAN"),
        ("SOLOMONS-AUSTRALIA DEAL FACES TEST",
         "The new security deal faces a test in Honiara as China weighs its move.",
         "PMN NEWS"),
        ("FIJI BOY'S FIND PUTS COAST ON ALERT",
         "A young crab hunter's find puts Fiji's coastal villages on alert.",
         "PMN NEWS"),
    ]),
]

COLUMNS = [
    [0, 1],        # ASIA, EUROPE
    [2, 3, 4],     # NORTH AMERICA, SOUTH AMERICA, AFRICA
    [5, 6],        # MIDDLE EAST, OCEANIA
]
COL_X = [16, 352, 688]
COL_W = 320
REGIONS_Y = 218
BOTTOM = 982

# ---------------------------------------------------------------- drawing
def draw_masthead(cv):
    # Small globe at the left.
    cv.circle(64, 62, 34, INK)
    cv.circle(64, 62, 26, FAINT)
    cv.hline(32, 62, 64, FAINT)
    cv.hline(38, 46, 52, FAINT)
    cv.hline(38, 78, 52, FAINT)
    cv.vline(64, 28, 68, FAINT)
    cv.text(44, 104, "27 NOV", 1, RED, bold=True)
    # Title, date, strapline.
    cv.text_center(14, "THE WORLD IN ONE DAY", 5, INK, bold=True)
    cv.text_center(52, "FRIDAY 27 NOVEMBER 2026", 3, RED, bold=True)
    cv.text_center(84, "44 STORIES - 7 REGIONS - EVERY STORY DATED 27 NOV 2026",
                   2, INK)
    cv.hline(16, 112, 992, INK, 3)
    cv.hline(16, 118, 992, INK, 1)


def draw_leads(cv):
    cv.text(16, 128, "THE DAY AT A GLANCE", 2, RED, bold=True)
    cv.hline(16, 150, 992, RULE, 1)
    y = 158
    for i, (head, summ) in enumerate(LEADS):
        x = COL_X[i]
        hl = wrap(cv, head, COL_W, 2)
        yy = y
        for line in hl[:2]:
            cv.text(x, yy, line, 2, INK, bold=True)
            yy += 16
        yy += 2
        for line in wrap(cv, summ, COL_W, 1)[:2]:
            cv.text(x, yy, line, 1, FAINT)
            yy += 9
        if i < 2:
            cv.vline(x + COL_W + 8, y, 52, RULE, 1)
    cv.hline(16, 214, 992, INK, 2)


def draw_story(cv, x, y, head, summ, src):
    yy = y
    for line in wrap(cv, head, COL_W, 1)[:2]:
        cv.text(x, yy, line, 1, INK, bold=True)
        yy += 9
    for line in wrap(cv, summ, COL_W, 1)[:2]:
        cv.text(x, yy, line, 1, INK)
        yy += 9
    cv.text(x, yy, "SOURCE: " + src, 1, RED)
    yy += 9
    cv.hline(x, yy + 1, COL_W, RULE, 1)
    return yy + 3


NUMBERS = [
    ("$12.9BN", "BLACK FRIDAY ONLINE SALES FORECAST"),
    ("1.7 TRILLION", "EURO EU BUDGET ON THE TABLE"),
    ("$622M", "F-16 EQUIPMENT SALE TO UKRAINE"),
    ("8 DAYS", "LONDON TUBE STRIKE DAYS"),
    ("50", "HOUTHI SITES HIT IN YEMEN"),
    ("24", "HOMES LOST IN OVERBERG FIRE"),
]


def draw_numbers(cv, y0):
    # A row of six figures from the day's stories, filling the foot of
    # the page so the broadsheet ends on numbers, not blank paper.
    cv.text(16, y0, "THE DAY IN NUMBERS", 2, RED, bold=True)
    y = y0 + 20
    bw, gap = 158, 8
    for i, (num, label) in enumerate(NUMBERS):
        x = 16 + i * (bw + gap)
        cv.rect(x, y, bw, 46, PAPER)
        cv.hline(x, y, bw, INK, 2)
        cv.hline(x, y + 45, bw, RULE, 1)
        cv.text(x + 4, y + 6, num, 2, RED, bold=True)
        yy = y + 24
        for line in wrap(cv, label, bw - 8, 1)[:2]:
            cv.text(x + 4, yy, line, 1, INK)
            yy += 9
    return y + 46


def draw_column(cv, col, sections):
    x = COL_X[col]
    y = REGIONS_Y
    for idx in sections:
        name, color, stories = SECTIONS[idx]
        cv.rect(x, y, COL_W, 22, color)
        cv.text(x + 8, y + 7, "%s - %d STORIES" % (name, len(stories)),
                2, WHITE, bold=True)
        y += 22 + 6
        for head, summ, src in stories:
            y = draw_story(cv, x, y, head, summ, src)
            if y > BOTTOM:
                break
        y += 2
    return y


def draw_footer(cv, y0):
    cv.hline(16, y0, 992, INK, 2)
    cv.text_center(y0 + 10,
                   "ALL STORIES HAPPENED OR WERE FIRST REPORTED ON FRIDAY 27 NOVEMBER 2026",
                   1, INK, bold=True)
    cv.text_center(y0 + 22,
                   "SOURCES ARE NAMED WITH EACH STORY - A PICTURE EDITOR'S RECORD OF THE DAY",
                   1, FAINT)


# ---------------------------------------------------------------- png
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


def main():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_leads(cv)
    ends = []
    for col, sections in enumerate(COLUMNS):
        ends.append(draw_column(cv, col, sections))
    strip_end = draw_numbers(cv, max(ends) + 8)
    draw_footer(cv, strip_end + 8)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))


if __name__ == "__main__":
    main()
