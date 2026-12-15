#!/usr/bin/env python3
"""Check one built Patrovex site before publishing it."""
import argparse
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.count = Counter()
        self.links, self.header, self.body = [], [], []
        self.in_header = False
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.count[tag] += 1
        if tag == 'meta':
            self.count[a.get('name')] += 1
        if tag == 'header':
            self.in_header = True
        for attr in ('href', 'src'):
            url = a.get(attr)
            if url:
                self.links.append(url)
                (self.header if self.in_header else self.body).append(url)

    def handle_endtag(self, tag):
        if tag == 'header':
            self.in_header = False


def route_list(sitemap):
    return [urlsplit(n.text).path for n in ET.parse(sitemap).findall('.//{*}loc')]


def route(root, path):
    directory = path.parent.relative_to(root).as_posix()
    return '/' if directory == '.' else '/' + directory + '/'


def run(root, baseline, expected):
    indexed = {route(root, f): f for f in root.rglob('index.html')}
    sitemap = route_list(root / 'sitemap.xml')
    errors = []
    if set(sitemap) != indexed.keys() or len(sitemap) != len(indexed):
        errors.append('Sitemap and generated route list differ, or include duplicate entries')
    if expected is not None and len(indexed) != expected:
        errors.append(f'Expected {expected} pages; built {len(indexed)}')
    if baseline:
        old = set(route_list(baseline))
        errors.extend(f'Missing baseline route: {path}' for path in sorted(old - indexed.keys()))
        print('Routes added:', len(indexed.keys() - old))
    guides = {p for p in indexed if p.startswith('/resources/')}
    industries = {p for p in indexed if p.startswith('/industries/')}
    operations = {p for p in indexed if p.startswith('/operations/') and p != '/operations/'}
    for f in root.rglob('*.html'):
        page = Page(f.read_text(encoding='utf-8'))
        for url in page.links:
            u = urlsplit(url)
            if u.scheme or u.netloc or not u.path:
                continue
            path = unquote(u.path)
            target = root / path.lstrip('/') if path.startswith('/') else f.parent / path
            if target.is_dir():
                target /= 'index.html'
            if not target.is_file():
                errors.append(f'{f}: missing {url}')
        if f.name != 'index.html':
            continue
        for name in ('title', 'description', 'h1'):
            if page.count[name] != 1:
                errors.append(f'{f}: expected one {name}, got {page.count[name]}')
        if not (industries | {'/resources/'}).issubset(page.header):
            errors.append(f'{f}: missing a guide hub or industry from the navigation')
        if route(root, f) == '/resources/' and not (guides - {'/resources/'}).issubset(page.body):
            errors.append(f'{f}: guide missing from hub content')
        if operations and '/operations/' not in page.header:
            errors.append(f'{f}: site operating guides hub missing from navigation')
        if operations and route(root, f) == '/resources/' and '/operations/' not in page.body:
            errors.append(f'{f}: site operating guides hub missing from guides hub')
        if route(root, f) == '/operations/' and not operations.issubset(page.body):
            errors.append(f'{f}: site operating guide missing from its hub')
    if errors:
        raise SystemExit('\n'.join(errors))
    print(f'{len(indexed)} pages: titles, descriptions, headings, internal links, navigation and sitemap passed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dist', type=Path, default=Path('dist'))
    parser.add_argument('--baseline-sitemap', type=Path)
    parser.add_argument('--expected', type=int)
    args = parser.parse_args()
    run(args.dist, args.baseline_sitemap, args.expected)
