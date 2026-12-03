"""A look inside previews enlarge in the vanilla lightbox.

Run from the repo root: python3 -m unittest discover -s tests
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "index.html").read_text(encoding="utf-8")
CSS = (ROOT / "styles.css").read_text(encoding="utf-8")
JS = (ROOT / "lightbox.js").read_text(encoding="utf-8")

CAPTIONS = (
    "Green Belt Study Guide: a worked example",
    "Lean Six Sigma Toolkit: SIPOC example",
    "Freelance CAD Guide: Rate Calculator",
)
SOURCES = (
    "images/preview-green-belt-worked-example.jpg",
    "images/preview-toolkit-sipoc-example.jpg",
    "images/preview-cad-rate-calculator.jpg",
)
BANNED = ("/e/593903", "/e/593901", "/e/593132")


def plain(raw):
    text = re.sub(r"<[^>]+>", "", raw)
    return re.sub(r"\s+", " ", text).strip()


def look_inside_sections(html):
    """Each section whose heading is exactly 'A look inside'."""
    found = []
    for match in re.finditer(r"<section\b[^>]*>(.*?)</section>", html, flags=re.S):
        body = match.group(1)
        heading = re.search(r"<h[1-6]\b[^>]*>(.*?)</h[1-6]>", body, flags=re.S)
        if heading and plain(heading.group(1)) == "A look inside":
            found.append(body)
    return found


class LookInsideLightboxTest(unittest.TestCase):
    def test_every_look_inside_image_is_a_keyboard_control(self):
        sections = look_inside_sections(HTML)
        self.assertGreaterEqual(len(sections), 1)
        self.assertEqual(len(re.findall(r"A look inside", HTML)), len(sections))
        for section in sections:
            images = re.findall(r"<img\b[^>]*>", section)
            self.assertGreaterEqual(len(images), 1)
            controls = re.findall(r"<(button|a)\b([^>]*)>(.*?)</\1>", section, flags=re.S)
            wrapped = []
            for tag, attrs, inner in controls:
                if "<img" not in inner:
                    continue
                wrapped.append((tag, attrs, inner))
                if tag == "button":
                    self.assertIn('type="button"', attrs)
                else:
                    self.assertIn("href=", attrs)
                self.assertIn('aria-haspopup="dialog"', attrs)
                self.assertIn('aria-controls="product-lightbox"', attrs)
                self.assertTrue(
                    "preview-zoom" in attrs or "card-image" in attrs,
                    attrs,
                )
                self.assertIn("View larger image", attrs)
            self.assertEqual(len(wrapped), len(images), "every preview image needs a button or link")
            for image in images:
                self.assertTrue(
                    any(image in inner for _, _, inner in wrapped),
                    image,
                )
            if len(images) > 1:
                groups = re.findall(r'data-lightbox-group="([^"]+)"', section)
                self.assertEqual(groups, ["look-inside"] * len(images))

    def test_preview_copy_and_files_stay_put(self):
        section = look_inside_sections(HTML)[0]
        for caption in CAPTIONS:
            self.assertIn(f"<figcaption>{caption}</figcaption>", section)
        for src in SOURCES:
            self.assertIn(f'src="{src}"', section)
            self.assertTrue((ROOT / src).is_file(), src)
        self.assertIn('id="preview-title">A look inside</h2>', HTML)
        self.assertNotIn("card-image", section)

    def test_lightbox_is_vanilla_and_dismissible(self):
        self.assertIn('id="product-lightbox"', HTML)
        markup = HTML.split('id="product-lightbox"', 1)[1].split("<script", 1)[0]
        self.assertIn('role="dialog"', markup)
        self.assertIn('aria-modal="true"', markup)
        self.assertIn("lightbox-backdrop", markup)
        self.assertIn("data-lightbox-close", markup)
        self.assertIn('aria-label="Close expanded image"', markup)
        self.assertIn('aria-label="Previous image"', markup)
        self.assertIn('aria-label="Next image"', markup)
        self.assertIn('data-lightbox-nav="prev"', markup)
        self.assertIn('data-lightbox-nav="next"', markup)
        for label in ("Previous image", "Next image"):
            button = re.search(
                rf'<button\b[^>]*aria-label="{label}"[^>]*>',
                markup,
            )
            self.assertIsNotNone(button, label)
            self.assertIn(" hidden", button.group(0))
        self.assertIn("<script src=\"lightbox.js\" defer></script>", HTML)
        for needle in (
            "Escape",
            "ArrowLeft",
            "ArrowRight",
            "data-lightbox-close",
            "data-lightbox-nav",
            "preview-zoom",
            "card-image",
            "data-lightbox-group",
            "article.card",
            "data-full-src",
        ):
            self.assertIn(needle, JS)
        self.assertNotIn("cdn.", JS)
        self.assertNotIn("unpkg.com", JS)
        self.assertNotIn("http://", JS)
        self.assertNotIn("https://", JS)
        self.assertIn(".preview-zoom", CSS)
        self.assertIn("cursor: zoom-in", CSS)
        self.assertIn(".lightbox-nav[hidden]", CSS)
        self.assertIn(".lightbox-prev", CSS)
        self.assertIn(".lightbox-next", CSS)
        self.assertIn("object-fit: contain", CSS)
        self.assertIn("max-height: calc(100vh - 6.5rem)", CSS)

    def test_no_banned_copy_or_checkouts(self):
        blob = "\n".join((HTML, CSS, JS))
        self.assertNotIn("try the videos", blob.lower())
        for url in BANNED:
            self.assertNotIn(url, blob)

    def test_faq_details_still_expand(self):
        faq = HTML.split('id="faq"', 1)[1].split("</section>", 1)[0]
        blocks = re.findall(r"<details>(.*?)</details>", faq, flags=re.S)
        self.assertGreaterEqual(len(blocks), 6)
        for block in blocks:
            self.assertIn("<summary>", block)
            self.assertIn("<p>", block)
        self.assertNotIn("pointer-events: none", CSS)
