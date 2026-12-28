"""Render the supplied PNG exactly, using SVG viewports for its clear space."""
from pathlib import Path
import base64

ROOT = Path(__file__).resolve().parents[1]
WORDMARK = '/assets/linkus-wordmark-20261229.svg'
MARK = '/assets/linkus-mark-20261229.svg'
SHARE = '/assets/linkus-share-20261229.png'


def write_brand_assets():
    # The original transparent PNG remains byte-for-byte unchanged.
    data = base64.b64encode((ROOT / 'dist/assets/logo.png').read_bytes()).decode()
    image = f'<image width="7808" height="2090" href="data:image/png;base64,{data}"/>'
    wordmark = '<svg xmlns="http://www.w3.org/2000/svg" width="6087" height="1333" viewBox="861 379 6087 1333"><title>LinkUs</title>' + image + '</svg>'
    icon = '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><title>LinkUs</title><rect width="256" height="256" rx="48" fill="white"/><svg x="38" y="20" width="180" height="216" viewBox="4340 630 722 863">' + image + '</svg></svg>'
    (ROOT / 'dist' / WORDMARK.lstrip('/')).write_text(wordmark)
    (ROOT / 'dist' / MARK.lstrip('/')).write_text(icon)


def logo(inverse=False, width=154):
    cls = 'brand-logo' + (' brand-logo--inverse' if inverse else '')
    return f'<img class="{cls}" src="{WORDMARK}" alt="LinkUs · 링커스" width="{width}" height="{round(width * 1333 / 6087)}" decoding="async">'
