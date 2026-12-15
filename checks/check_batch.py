#!/usr/bin/env python3
"""Gate new content files before they are integrated into the site.

Usage:
  python3 checks/check_batch.py content/new-page.json [more.json ...]
  python3 checks/check_batch.py --dir /path/to/package

Prints PASS or REJECT with reasons for every file, then a summary.
Exit code is 1 if anything was rejected, so a writer can run it themselves.
"""
import argparse
import json
import re
import sys
from difflib import SequenceMatcher
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROUTE = re.compile(r'/(resources|industries|operations)/[a-z0-9]+(?:-[a-z0-9]+)*/\Z')
GROUPS = {'scheduling', 'payroll', 'reporting-ops', 'site-operations', 'templates', 'comparisons'}
MIN_WORDS, MAX_WORDS = 500, 1300
TITLE_MAX = 70
DESC_MIN, DESC_MAX = 110, 180
MIN_SECTIONS = 4
ALLOWED_TAGS = {'a', 'b', 'strong', 'i', 'em', 'code', 'br', 'span', 'ul', 'ol', 'li', 'p',
                'table', 'thead', 'tbody', 'tr', 'th', 'td'}

# Words and constructions the site does not publish.
BANNED_WORDS = {
    'delve', 'leverage', 'seamless', 'robust', 'comprehensive', 'holistic', 'streamline',
    'elevate', 'foster', 'empower', 'craft', 'underscore', 'showcase', 'groundbreaking',
    'renowned', 'boasts', 'pivotal', 'vibrant', 'crucial', 'intricate', 'garner',
    'profound', 'revolutionary', 'cutting-edge', 'state-of-the-art', 'best-in-class',
    'world-class', 'industry-leading', 'game-changing', 'unparalleled', 'synergy',
    'paradigm', 'ecosystem', 'empowering', 'utilize', 'utilise',
}
BANNED_PATTERNS = [
    (r'\bstudies (show|suggest|prove)\b', 'cites an unnamed study'),
    (r'\bresearch (shows|suggests|proves)\b', 'cites unnamed research'),
    (r'\b\d+(\.\d+)?\s?%', 'quotes a statistic'),
    (r'[$₹£€]\s?\d', 'quotes a price or amount'),
    (r'\bper (user|guard|seat|month|site)\b', 'quotes pricing terms'),
    (r'\bour team of\b', 'claims team size'),
    (r'\b\d+\+?\s+(customers|clients|companies|guards|sites)\b', 'claims a customer or team count'),
    (r'\b(guarantee[sd]?|warrant(y|ies))\b', 'promises an outcome'),
    (r'\b(we|our) (have|has) (helped|served|worked with)\b', 'claims client history'),
    (r'\b(industry[- ]standard|proven track record)\b', 'unsupported authority claim'),
    (r'\bnot just\b.{0,40}\bbut also\b', 'AI-style contrast construction'),
    (r'\b(it|this) is (important|worth) (to note|noting)\b', 'filler phrase'),
    (r'\bin today.s (fast|rapidly)[- ]changing\b', 'cliche opening'),
]


class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.bad = []

    def handle_starttag(self, tag, attrs):
        if tag not in ALLOWED_TAGS:
            self.bad.append('tag <%s>' % tag)
        for k, v in attrs:
            if k not in {'href', 'rel', 'target', 'style', 'class', 'scope', 'colspan', 'rowspan'}:
                self.bad.append('attribute %s' % k)
            if k == 'href' and v and not (v.startswith('https://') or v.startswith('/')):
                self.bad.append('link %r is not https or an internal path' % v[:40])


def text_of(value):
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return ' '.join(text_of(v) for v in value)
    if isinstance(value, dict):
        return ' '.join(text_of(v) for v in value.values())
    return ''


def prose(doc):
    parts = [doc.get('lede', '')]
    for block in doc.get('blocks', []):
        for key in ('p', 'bullets', 'note'):
            parts.append(text_of(block.get(key)))
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', ' '.join(parts))).strip()


def words(text):
    return re.findall(r"\b\w[\w'’-]*\b", text)


def links(doc):
    return re.findall(r"href=['\"]([^'\"]+)['\"]", text_of([doc.get('lede', ''), doc.get('blocks', [])]))


def shingles(text, n=8):
    w = [x.lower() for x in words(text)]
    return {' '.join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def load_existing():
    docs = []
    for path in sorted((ROOT / 'content').glob('*.json')):
        try:
            docs.append((path.name, json.loads(path.read_text(encoding='utf-8'))))
        except Exception:
            pass
    return docs


def check(doc, name, existing, targets):
    problems = []
    for field in ('path', 'title', 'description', 'h1', 'lede', 'blocks', 'group'):
        if field not in doc:
            problems.append('missing field: %s' % field)
    if problems:
        return problems

    path, title, desc, h1 = doc['path'], doc['title'], doc['description'], doc['h1']
    if not ROUTE.match(path):
        problems.append('path must look like /resources/your-slug/ (lowercase, hyphens, trailing slash)')
    if path.strip('/').split('/')[-1] + '.json' != name and not name.endswith('.json'):
        problems.append('file name does not match the slug')
    if doc['group'] not in GROUPS:
        problems.append('group must be one of: %s' % ', '.join(sorted(GROUPS)))
    for field, value in (('title', title), ('description', desc), ('h1', h1), ('lede', doc['lede'])):
        if not isinstance(value, str) or not value.strip():
            problems.append('%s is empty' % field)
        elif any(c in value for c in '<>"'):
            problems.append('%s contains raw HTML or quotes' % field)
    if len(title) > TITLE_MAX:
        problems.append('title is %d characters, limit %d' % (len(title), TITLE_MAX))
    if not (DESC_MIN <= len(desc) <= DESC_MAX):
        problems.append('description is %d characters, needs %d to %d' % (len(desc), DESC_MIN, DESC_MAX))

    blocks = doc['blocks']
    if not isinstance(blocks, list) or len(blocks) < MIN_SECTIONS:
        problems.append('needs at least %d sections' % MIN_SECTIONS)
    sections_with_prose = 0
    for i, block in enumerate(blocks if isinstance(blocks, list) else []):
        if not isinstance(block, dict):
            problems.append('section %d is not an object' % (i + 1))
            continue
        if block.get('h2'):
            sections_with_prose += 1
        elif not block.get('cards'):
            problems.append('section %d has no h2' % (i + 1))

    body = prose(doc)
    count = len(words(body))
    if count < MIN_WORDS:
        problems.append('only %d words of prose, needs %d' % (count, MIN_WORDS))
    if count > MAX_WORDS:
        problems.append('%d words of prose, over the %d limit' % (count, MAX_WORDS))

    parser = Markup()
    parser.feed(text_of([doc['lede'], blocks]))
    problems.extend(parser.bad)

    for target in links(doc):
        if target.startswith('/') and not target.startswith('//'):
            if target not in targets:
                problems.append('internal link %s does not exist' % target)

    lowered = body.lower()
    for word in BANNED_WORDS:
        if re.search(r'\b%s\b' % re.escape(word), lowered):
            problems.append('uses the word %r' % word)
    for pattern, why in BANNED_PATTERNS:
        m = re.search(pattern, lowered)
        if m:
            problems.append('%s (%r)' % (why, m.group(0)[:40]))
    if '—' in body or '–' in body:
        problems.append('contains a dash character; use a comma or a full stop')
    if '’' in body or '“' in body or '”' in body:
        problems.append('contains curly quotes; use straight quotes')

    mine = shingles(body)
    for other_name, other in existing:
        if other.get('path') == path:
            problems.append('route already exists in content/%s' % other_name)
        for field in ('title', 'description', 'h1'):
            if other.get(field, '').strip().lower() == doc.get(field, '').strip().lower():
                problems.append('%s duplicates content/%s' % (field, other_name))
        if mine and other.get('blocks'):
            overlap = len(mine & shingles(prose(other))) / max(1, len(mine))
            if overlap > 0.25:
                problems.append('%d%% of its wording already appears in content/%s' % (round(overlap * 100), other_name))
            ratio = SequenceMatcher(None, doc['h1'].lower(), (other.get('h1') or '').lower()).ratio()
            if ratio >= 0.80:
                problems.append('h1 is very close to content/%s' % other_name)

    for field in ('claims', 'sources', 'excluded'):
        if field in doc and not isinstance(doc[field], list):
            problems.append('%s must be a list' % field)
    for source in doc.get('sources', []) or []:
        url = source if isinstance(source, str) else (source or {}).get('url', '')
        if url and not str(url).startswith('https://'):
            problems.append('source is not https: %s' % str(url)[:40])
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('files', nargs='*')
    ap.add_argument('--dir', type=Path)
    args = ap.parse_args()
    files = [Path(f) for f in args.files]
    if args.dir:
        files.extend(sorted(args.dir.glob('*.json')))
    if not files:
        raise SystemExit('give one or more JSON files, or --dir')
    targets = set()
    target_file = ROOT / 'checks' / 'link-targets.txt'
    if target_file.exists():
        targets = {line.strip() for line in target_file.read_text().splitlines() if line.strip()}
    existing = load_existing()
    seen_this_run = []
    rejected = 0
    for path in files:
        try:
            doc = json.loads(path.read_text(encoding='utf-8'))
        except Exception as e:
            print('REJECT  %s  unreadable JSON: %s' % (path.name, e))
            rejected += 1
            continue
        problems = check(doc, path.name, existing + seen_this_run, targets)
        if problems:
            rejected += 1
            print('REJECT  %s' % path.name)
            for p in problems:
                print('        - %s' % p)
        else:
            seen_this_run.append((path.name, doc))
            print('PASS    %s  %s' % (path.name, doc['path']))
    print('\n%d file(s): %d pass, %d reject' % (len(files), len(files) - rejected, rejected))
    return 1 if rejected else 0


if __name__ == '__main__':
    sys.exit(main())
