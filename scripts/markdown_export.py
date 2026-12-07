"""Remove decorative icons so card labels survive Markdown conversion."""
import re

ICON = re.compile(r'<span\b[^>]*\bclass="twemoji"[^>]*>\s*<svg\b.*?</svg>\s*</span>', re.S)

def preprocess(html, output):
    return ICON.sub("", html)
