"""Turn an HTML page into clean text."""

import hashlib
import re
import unicodedata

from bs4 import BeautifulSoup

NOISE = ["script", "style", "noscript", "template", "nav", "header", "footer", "aside", "form"]
BLOCKS = ["h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "blockquote", "pre", "td"]


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text)).strip()


def extract(html: str) -> tuple[str, str]:
    """Return (title, text), with one line per block element."""
    soup = BeautifulSoup(html, "html.parser")
    title = normalize(soup.title.get_text()) if soup.title else ""
    for tag in soup(NOISE):
        tag.decompose()
    root = soup.find("main") or soup.find("article") or soup.body or soup
    lines = []
    for block in root.find_all(BLOCKS):
        if block.find(BLOCKS):  # its inner blocks are handled on their own
            continue
        if line := normalize(block.get_text(" ")):
            lines.append(line)
    return title, "\n".join(lines)


def fingerprint(text: str) -> str:
    """Same hash for texts that differ only in case or spacing."""
    return hashlib.sha256(normalize(text).lower().encode()).hexdigest()
