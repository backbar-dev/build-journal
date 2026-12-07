"""Writes test-sans.woff2: a font with one glyph, made for the tests only.

It is the smallest valid WOFF2 file the contract tests and the templates'
self-tests need, so no real font's licence is involved. Run it with
fontTools and brotli installed:

    python3 testdata/fonts/make-test-font.py (copied from vps-site-brands contract/testdata)
"""
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

fb = FontBuilder(1000, isTTF=True)
fb.setupGlyphOrder([".notdef", "A"])
fb.setupCharacterMap({0x41: "A"})
pen = TTGlyphPen(None)
pen.moveTo((100, 0)); pen.lineTo((500, 700)); pen.lineTo((900, 0)); pen.closePath()
glyph = pen.glyph()
empty = TTGlyphPen(None).glyph()
fb.setupGlyf({".notdef": empty, "A": glyph})
fb.setupHorizontalMetrics({".notdef": (500, 0), "A": (1000, 100)})
fb.setupHorizontalHeader(ascent=800, descent=-200)
fb.setupNameTable({"familyName": "Test Sans", "styleName": "Regular"})
fb.setupOS2()
fb.setupPost()
fb.font.flavor = "woff2"
out = Path(__file__).with_name("test-sans.woff2")
fb.save(str(out))
print(out, out.stat().st_size, "bytes")
