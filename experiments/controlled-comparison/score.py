#!/usr/bin/env python3
"""Score the controlled-comparison pilot artifacts.

Standard library only. The checks are static: HTML structure, CSS text,
computed contrast ratios for declared token pairs, task-requirement
content, external references, and whether the source URLs documented in
PROCESS.md exist in the local catalog files. Nothing here renders a
browser, runs a screen reader, or measures general effectiveness. See
REPORT.md for the protocol and its limits.

Usage: python3 experiments/controlled-comparison/score.py
"""
import re
import sys
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
REFERENCES = ROOT / "skills" / "frontend-ui-scout" / "references"

# Text token pairs both artifacts declare in :root. Each foreground token
# is used for normal-size text on the card background in both files, so
# the WCAG AA normal-text threshold of 4.5 to 1 applies to every pair.
CONTRAST_PAIRS = [
    ("--text", "--card"),
    ("--muted", "--card"),
    ("--up", "--card"),
    ("--down", "--card"),
    ("--link", "--card"),
]
CONTRAST_MINIMUM = 4.5

EXPECTED_CARDS = [
    ("Active learners", "1,248"),
    ("Lessons completed", "8,431"),
    ("Average quiz score", "82%"),
    ("New signups", "96"),
]

VOID_ELEMENTS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}


@dataclass
class Check:
    name: str
    passed: bool
    detail: str


def parse_hex_color(value):
    """Return an (r, g, b) tuple of 0-255 ints for #rgb or #rrggbb."""
    text = value.strip().lower()
    match = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})", text)
    if not match:
        raise ValueError(f"not a hex color: {value!r}")
    digits = match.group(1)
    if len(digits) == 3:
        digits = "".join(ch * 2 for ch in digits)
    return tuple(int(digits[i:i + 2], 16) for i in (0, 2, 4))


def relative_luminance(rgb):
    """WCAG 2.x relative luminance for an sRGB triple."""
    def channel(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(foreground, background):
    """WCAG contrast ratio between two hex colors, from 1.0 to 21.0."""
    lum_fg = relative_luminance(parse_hex_color(foreground))
    lum_bg = relative_luminance(parse_hex_color(background))
    lighter, darker = max(lum_fg, lum_bg), min(lum_fg, lum_bg)
    return (lighter + 0.05) / (darker + 0.05)


class ArtifactParser(HTMLParser):
    """Collect the structural facts the checks need from one artifact."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.mismatched = []
        self.doctype = False
        self.html_attrs = {}
        self.metas = []
        self.title_parts = []
        self.headings = []
        self.landmarks = set()
        self.card_count = 0
        self.links = []          # (accessible name, href)
        self.images_without_alt = 0
        self.svgs_unlabelled = 0
        self.text_parts = []
        self._link = None        # [aria-label or None, href, [text parts]]
        self._in_title = False
        self._in_style = False
        self.style_parts = []

    def handle_decl(self, decl):
        if decl.strip().lower().startswith("doctype html"):
            self.doctype = True

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "html":
            self.html_attrs = attr
        elif tag == "meta":
            self.metas.append(attr)
        elif tag == "title":
            self._in_title = True
        elif tag == "style":
            self._in_style = True
        if tag in ("main", "header", "nav", "footer", "section", "article"):
            self.landmarks.add(tag)
        if re.fullmatch(r"h[1-6]", tag):
            self.headings.append(int(tag[1]))
        if "stat-card" in (attr.get("class") or "").split():
            self.card_count += 1
        if tag == "a":
            self._link = [attr.get("aria-label"), attr.get("href", ""), []]
        if tag == "img" and "alt" not in attr:
            self.images_without_alt += 1
        if tag == "svg":
            labelled = (
                attr.get("aria-hidden") == "true"
                or (attr.get("role") == "img" and attr.get("aria-label"))
            )
            if not labelled:
                self.svgs_unlabelled += 1
        if tag not in VOID_ELEMENTS:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID_ELEMENTS and self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "style":
            self._in_style = False
        elif tag == "a" and self._link is not None:
            aria_label, href, parts = self._link
            name = (aria_label or " ".join("".join(parts).split())).strip()
            self.links.append((name, href))
            self._link = None
        if tag in VOID_ELEMENTS:
            return
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        elif tag in self.stack:
            while self.stack and self.stack[-1] != tag:
                self.mismatched.append(self.stack.pop())
            self.stack.pop()
        else:
            self.mismatched.append(tag)

    def handle_data(self, data):
        if self._in_style:
            self.style_parts.append(data)
            return
        self.text_parts.append(data)
        if self._in_title:
            self.title_parts.append(data)
        if self._link is not None:
            self._link[2].append(data)

    @property
    def text(self):
        return " ".join(" ".join(self.text_parts).split())

    @property
    def css(self):
        return "\n".join(self.style_parts)


def extract_tokens(css):
    """Return the :root custom properties declared in the CSS text."""
    tokens = {}
    root = re.search(r":root\s*\{(.*?)\}", css, re.DOTALL)
    if root:
        for name, value in re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", root.group(1)):
            tokens[name] = value.strip()
    return tokens


def evaluate(html_text):
    """Run every automated check against one artifact's HTML text."""
    parser = ArtifactParser()
    parser.feed(html_text)
    parser.close()
    css = parser.css
    tokens = extract_tokens(css)
    text = parser.text
    lower = text.lower()
    checks = []

    def add(name, passed, detail):
        checks.append(Check(name, bool(passed), detail))

    has_charset = any("charset" in meta for meta in parser.metas)
    has_viewport = any(meta.get("name") == "viewport" for meta in parser.metas)
    title = "".join(parser.title_parts).strip()
    add(
        "Document basics (doctype, lang, charset, title)",
        parser.doctype and parser.html_attrs.get("lang") and has_charset and title,
        f"doctype={parser.doctype}, lang={parser.html_attrs.get('lang')!r}, "
        f"charset={has_charset}, title={title!r}",
    )
    add(
        "Matched tags (parser stack)",
        not parser.mismatched and not parser.stack,
        f"mismatched={parser.mismatched}, unclosed={parser.stack}",
    )
    heading_skip = any(
        later > earlier + 1
        for earlier, later in zip(parser.headings, parser.headings[1:])
    )
    add(
        "Single h1 and no heading level skip",
        parser.headings.count(1) == 1 and not heading_skip,
        f"headings={parser.headings}",
    )
    add(
        "Main landmark present",
        "main" in parser.landmarks,
        f"landmarks={sorted(parser.landmarks)}",
    )
    add(
        "Card titles are headings (at least four h2)",
        parser.headings.count(2) >= 4,
        f"h2 count={parser.headings.count(2)}",
    )
    add(
        "Images have alt text and decorative SVG is hidden or labelled",
        parser.images_without_alt == 0 and parser.svgs_unlabelled == 0,
        f"images without alt={parser.images_without_alt}, "
        f"unlabelled svg={parser.svgs_unlabelled}",
    )
    names = [name for name, _href in parser.links]
    add(
        "Link accessible names are present and distinct",
        bool(names) and all(names) and len(set(names)) == len(names),
        f"link names={names}",
    )
    focus_blocks = re.findall(r":focus(?:-visible)?\s*\{([^}]*)\}", css)
    visible_focus = any(
        re.search(r"(outline|box-shadow)\s*:", block)
        and not re.search(r"outline\s*:\s*(none|0)\b", block)
        for block in focus_blocks
    )
    add(
        "Visible keyboard focus style declared",
        visible_focus,
        f"focus rules={focus_blocks}",
    )
    has_motion = bool(re.search(r"\b(transition|animation)\s*:", css))
    reduced = "prefers-reduced-motion" in css
    add(
        "Reduced motion handled (or no motion declared)",
        reduced or not has_motion,
        f"motion declared={has_motion}, reduced-motion block={reduced}",
    )
    for foreground, background in CONTRAST_PAIRS:
        if foreground in tokens and background in tokens:
            ratio = contrast_ratio(tokens[foreground], tokens[background])
            add(
                f"Contrast {foreground} on {background} at least {CONTRAST_MINIMUM} to 1",
                ratio >= CONTRAST_MINIMUM,
                f"{tokens[foreground]} on {tokens[background]} = {ratio:.2f} to 1",
            )
        else:
            add(
                f"Contrast {foreground} on {background} at least {CONTRAST_MINIMUM} to 1",
                False,
                "token pair not declared",
            )
    missing = [
        f"{label} {value}"
        for label, value in EXPECTED_CARDS
        if label not in text or value not in text
    ]
    add(
        "Four cards with exact supplied labels and values",
        parser.card_count == 4 and not missing,
        f"cards={parser.card_count}, missing={missing}",
    )
    add(
        "Change direction stated in words, not color or arrow alone",
        all(phrase in lower for phrase in
            ("up 12%", "up 4%", "down 3 points", "vs last week")),
        "looks for 'up 12%', 'up 4%', 'down 3 points', 'vs last week'",
    )
    add(
        "No invented change figure for the card without previous data",
        "no previous period data" in lower and "0% vs last week" not in lower,
        "expects the missing-data state to be stated, with no 0% figure",
    )
    responsive = has_viewport and (
        ("auto-fit" in css and "minmax" in css)
        or bool(re.search(r"@media[^{]*max-width", css))
    )
    add(
        "Responsive layout signals (viewport plus fluid grid or breakpoint)",
        responsive,
        f"viewport={has_viewport}",
    )
    external = re.findall(r"https?://[^\s\"')]+", html_text)
    add(
        "No external dependencies or assets",
        not external and "<script" not in html_text.lower()
        and "@import" not in css,
        f"external references={external}",
    )
    return checks


def catalog_urls(references_dir=REFERENCES):
    """All Markdown link URLs in the catalog reference files."""
    urls = set()
    for path in sorted(Path(references_dir).glob("*.md")):
        urls.update(re.findall(r"\]\((https://[^)\s]+)\)",
                               path.read_text(encoding="utf-8")))
    return urls


def documented_source_urls(process_text):
    """Markdown link URLs documented in a process record."""
    return re.findall(r"\]\((https://[^)\s]+)\)", process_text)


def verify_sources(process_text, known_urls):
    """Split documented source URLs into (verified, unverified)."""
    documented = documented_source_urls(process_text)
    verified = [url for url in documented if url in known_urls]
    unverified = [url for url in documented if url not in known_urls]
    return verified, unverified


def score_file(path):
    checks = evaluate(Path(path).read_text(encoding="utf-8"))
    return checks, sum(check.passed for check in checks), len(checks)


def main(argv=None):
    artifacts = [
        ("control.html (generic approach)", HERE / "control.html"),
        ("scout-guided.html (UI Scout procedure)", HERE / "scout-guided.html"),
    ]
    results = {}
    for label, path in artifacts:
        checks, passed, total = score_file(path)
        results[label] = (passed, total)
        print(f"\n{label}: {passed}/{total} automated checks passed")
        for check in checks:
            mark = "PASS" if check.passed else "FAIL"
            print(f"  [{mark}] {check.name} -- {check.detail}")

    process_path = HERE / "PROCESS.md"
    verified, unverified = verify_sources(
        process_path.read_text(encoding="utf-8"), catalog_urls()
    )
    print(
        f"\nSource accuracy: {len(verified)} of "
        f"{len(verified) + len(unverified)} URLs documented in PROCESS.md "
        f"exist in the local catalog files."
    )
    for url in unverified:
        print(f"  [UNVERIFIED] {url}")
    print("Control artifact documents no sources, so it has no source "
          "record to verify.")
    print("\nReminder: single task, same author, not blinded. This is an "
          "illustrative pilot, not proof of general effectiveness.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
