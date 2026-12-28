"""Copy a reviewed build to the URL reported by GitHub Pages.

The source dist stays at linkus.ai.kr; the copied artifact works both at
USERNAME.github.io/REPOSITORY/ and at the final custom domain.
"""
import argparse
from html import escape
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'dist'
PRODUCTION = 'https://linkus.ai.kr'


def site_settings(value):
    value = value.rstrip('/')
    parsed = urlsplit(value)
    if (parsed.scheme != 'https' or not parsed.hostname or parsed.username
            or parsed.password or parsed.port or parsed.query or parsed.fragment
            or not re.fullmatch(r'[A-Za-z0-9.-]+', parsed.netloc)
            or not re.fullmatch(r'(?:/[A-Za-z0-9_.-]+)*', parsed.path)
            or any(part in ('.', '..') for part in parsed.path.split('/'))):
        raise ValueError('base-url must be an HTTPS site URL without credentials, query or fragment')
    return value, parsed.path, parsed.hostname


def prepare(base_url, output):
    base_url, base_path, hostname = site_settings(base_url)
    output = output.resolve()
    if (output == ROOT or output in ROOT.parents or output == SOURCE
            or SOURCE in output.parents or output in SOURCE.parents):
        raise ValueError('Output must be separate from the source build')
    if output.exists():
        raise FileExistsError('Use a fresh output directory: ' + str(output))
    shutil.copytree(SOURCE, output)

    def local_url(value):
        if value.startswith('/') and not value.startswith('//'):
            return base_path + value
        if value == PRODUCTION or value.startswith(PRODUCTION + '/'):
            return base_url + value[len(PRODUCTION):]
        return value

    def css_urls(text):
        return re.sub(r'url\(\s*([\"\']?)([^)\"\']+)\1\s*\)',
                      lambda m: 'url(' + m[1] + local_url(m[2]) + m[1] + ')', text)

    attrs = re.compile(r'(?P<head>\b(?:href|src|poster|content)=)(?P<quote>[\"\'])(?P<value>.*?)(?P=quote)', re.I)
    for path in output.rglob('*.html'):
        text = path.read_text(encoding='utf-8')
        text = attrs.sub(lambda m: m['head'] + m['quote'] + local_url(m['value']) + m['quote'], text)
        text = css_urls(text)
        path.write_text(text, encoding='utf-8')
    for path in output.rglob('*.css'):
        path.write_text(css_urls(path.read_text(encoding='utf-8')), encoding='utf-8')
    for name in ('robots.txt', 'sitemap.xml'):
        path = output / name
        path.write_text(path.read_text(encoding='utf-8').replace(PRODUCTION, escape(base_url)), encoding='utf-8')
    if hostname.endswith('.github.io'):
        (output / 'CNAME').unlink(missing_ok=True)
    else:
        (output / 'CNAME').write_text(hostname + '\n', encoding='utf-8')
    print(f'Prepared GitHub Pages artifact: {base_url}/')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    prepare(args.base_url, args.output)
