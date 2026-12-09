"""Green Belt Practice Exam Pack card in the Lean Six Sigma shop.

Run from the repo root: python3 -m unittest tests/test_green_belt_practice_exam_pack.py
"""

import re
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "index.html").read_text(encoding="utf-8")
COVER = ROOT / "images" / "green-belt-practice-exam-pack-cover.jpg"

BMAC = "https://buymeacoffee.com/robinwolfson/e/604909"
ETSY = "https://www.etsy.com/listing/4629863402"
AMAZON = "https://www.amazon.com/dp/B0HVC8F6K4"
TITLE = "Green Belt Practice Exam Pack"
COPY = (
    "Two full-length timed Green Belt mock exams, 200 original questions with "
    "worked answers, plus a fillable score sheet and Excel scorer that shows "
    "your weak DMAIC areas."
)


def articles(html):
    return re.findall(r"<article\b([^>]*)>(.*?)</article>", html, flags=re.S)


def attr(attrs, name):
    match = re.search(rf'{name}="([^"]*)"', attrs)
    return match.group(1) if match else ""


def plain(raw):
    text = re.sub(r"<[^>]+>", "", raw)
    text = text.replace("&amp;", "&").replace("&middot;", "·")
    return re.sub(r"\s+", " ", text).strip()


def text_of(fragment, tag):
    match = re.search(rf"<{tag}\b[^>]*>(.*?)</{tag}>", fragment, flags=re.S)
    return plain(match.group(1)) if match else ""


def hrefs(fragment, class_name):
    return re.findall(rf'<a class="{class_name}" href="([^"]+)"([^>]*)>', fragment)


def jpeg_size(path):
    data = path.read_bytes()
    if data[:2] != b"\xff\xd8":
        raise AssertionError(f"{path.name} is not a JPEG")
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            raise AssertionError("broken JPEG marker")
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        if marker in (0xD8, 0xD9):
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + length
    raise AssertionError("JPEG size not found")


class GreenBeltPracticeExamPackTest(unittest.TestCase):
    def setUp(self):
        found = [
            body
            for attrs, body in articles(HTML)
            if attr(attrs, "id") == "green-belt-practice-exam-pack"
        ]
        self.assertEqual(len(found), 1)
        self.card = found[0]
        self.lean = HTML.split('id="lean-six-sigma"', 1)[1].split('id="cad"', 1)[0]

    def test_card_sits_after_the_study_guide(self):
        self.assertIn(self.card, self.lean)
        self.assertLess(
            self.lean.index('id="green-belt-study-guide"'),
            self.lean.index('id="green-belt-practice-exam-pack"'),
        )
        titles = [text_of(body, "h3") for _, body in articles(self.lean)]
        self.assertEqual(
            titles,
            [
                "Lean Six Sigma Green Belt Study Guide + 75-Question Practice Exam",
                TITLE,
                "The Lean Six Sigma Toolkit",
            ],
        )
        self.assertEqual(self.lean.index(self.card), self.lean.find(self.card))

    def test_copy_price_and_cover(self):
        self.assertEqual(text_of(self.card, "h3"), TITLE)
        self.assertIn(COPY, plain(self.card))
        self.assertIn("$12", self.card)
        self.assertIn(">Buy for $12<", self.card)
        self.assertIn(">Also on Etsy<", self.card)
        self.assertIn('src="images/green-belt-practice-exam-pack-cover.jpg"', self.card)
        self.assertIn('width="800"', self.card)
        self.assertIn('height="800"', self.card)
        self.assertIn('class="card-image"', self.card)
        self.assertIn('aria-controls="product-lightbox"', self.card)
        self.assertNotIn("try the videos", HTML.lower())
        self.assertNotIn("$", re.search(r"<img\b[^>]*>", self.card).group(0))

    def test_store_buttons(self):
        primary = hrefs(self.card, "btn btn-primary")
        secondary = hrefs(self.card, "btn btn-secondary")
        title = hrefs(self.card, "card-title-link")
        self.assertEqual([href for href, _ in primary], [BMAC])
        self.assertEqual([href for href, _ in secondary], [ETSY, AMAZON])
        self.assertEqual([href for href, _ in title], [BMAC])
        self.assertIn("Paperback on Amazon — $16.99", self.card)
        for _, extra in primary + secondary + title:
            self.assertIn('target="_blank"', extra)
            self.assertIn('rel="noopener"', extra)
        self.assertIn('class="purchase-actions"', self.card)

    def test_exam_scorer_links_the_paperback(self):
        page = (ROOT / "exam-scorer" / "index.html").read_text(encoding="utf-8")
        form = page.split('<form id="scorer-form"', 1)[1].split("</form>", 1)[0]
        self.assertIn(AMAZON, page)
        self.assertIn(">Get the paperback<", page)
        self.assertIn('target="_blank"', page)
        self.assertIn('rel="noopener"', page)
        self.assertNotIn(AMAZON, form)
        self.assertIn(
            'action="https://assets.mailerlite.com/jsonp/2771828/forms/206314470627083980/subscribe"',
            page,
        )

    def test_cover_file(self):
        self.assertTrue(COVER.is_file())
        self.assertEqual(jpeg_size(COVER), (800, 800))
        self.assertLess(COVER.stat().st_size, 180_000)
        self.assertNotIn("user", COVER.name.lower())


if __name__ == "__main__":
    unittest.main()
