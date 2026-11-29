"""Place a static buyer-guide link next to BOOTH item buttons."""

import re

GUIDE_LINK = '<a class="booth-guide-link" href="/guide/booth/" style="display:inline-flex;align-items:center;justify-content:center;box-sizing:border-box;max-width:100%;padding:8px 12px;border:1px solid #64748b;border-radius:8px;background:#fff;color:#17345a;font-size:.85rem;font-weight:700;line-height:1.5;text-align:center;text-decoration:underline;white-space:normal;align-self:center">BOOTHが初めての方へ（登録・支払い方法）</a>'
_ITEM_ANCHOR = re.compile(
    r'<a\b[^>]*\bhref="https://(?:[A-Za-z0-9-]+\.)?booth\.pm/(?:ja/)?items/\d+[^"]*"[^>]*>[\s\S]*?</a>',
    re.I,
)
_BUTTON = re.compile(r'\bclass="([^"]*)"')
_GUIDE_NEXT = re.compile(r'\s*<a\b[^>]*\bhref="/(?:guide/booth/|contact/#booth-guide)"')
_BUTTON_CLASSES = {"btn", "btn-buy", "btn-download-large", "ed-btn", "catalog-btn", "prod-btn"}


def add_booth_guide_links(html: str) -> str:
    """Preserve the original CTA and append an accessible, no-JS help link."""
    def add(match: re.Match) -> str:
        anchor = match.group()
        classes = _BUTTON.search(anchor.split(">", 1)[0])
        if not classes or not (_BUTTON_CLASSES & set(classes.group(1).split())):
            return anchor
        if _GUIDE_NEXT.match(html, match.end()):
            return anchor
        return anchor + " " + GUIDE_LINK

    return _ITEM_ANCHOR.sub(add, html)
