#!/usr/bin/env python3
"""Localize the church name in existing page translations and displayed HTML.
Run from the website root: python3 tests/translate_church_name.py
Use --check for a dry run. Requires the existing tests/translate_batch4.py.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

from translate_batch4 import patch_page, normalize, walk_strings, EXCLUDED

NAMES = {
    'en': 'Body of Christ Church',
    'fr': 'Église du Corps du Christ',
    'sw': 'Kanisa Mwili wa Kristo',
}
NAME = re.compile(r'\bBody\s+of\s+Christ\s+Church\b', re.IGNORECASE)


def localized(text, lang):
    if lang == 'en':
        return text
    if lang == 'fr':
        # Elision for common French constructions preceding the proper name.
        text = re.sub(r'\b(de|à|par|pour|avec|chez|dans|sur)\s+' + NAME.pattern,
                      lambda m: m.group(1) + ' l’' + NAMES[lang], text,
                      flags=re.IGNORECASE)
        text = re.sub(r'\bd[’\']\s*' + NAME.pattern,
                      'de l’' + NAMES[lang], text, flags=re.IGNORECASE)
    return NAME.sub(NAMES[lang], text)


def update_values(value, lang):
    if isinstance(value, dict):
        return {k: update_values(v, lang) for k, v in value.items()}
    if isinstance(value, list):
        return [update_values(v, lang) for v in value]
    if isinstance(value, str):
        # Keep machine identifiers and links intact.
        if value.startswith(('https://', 'http://', 'mailto:')):
            return value
        return localized(value, lang)
    return value


def update_event_data(value):
    if isinstance(value, list):
        for item in value:
            update_event_data(item)
    elif isinstance(value, dict):
        translations = value.get('translations')
        if isinstance(translations, dict):
            for lang in ('fr', 'sw'):
                if lang in translations:
                    translations[lang] = update_values(translations[lang], lang)
        for key, child in value.items():
            if key != 'translations':
                update_event_data(child)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path, default=Path.cwd())
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()
    root = args.root.resolve()
    paths = {lang: root / 'data/translations' / f'{lang}.json' for lang in NAMES}
    catalogs = {lang: json.loads(path.read_text(encoding='utf-8')) for lang, path in paths.items()}
    for lang in NAMES:
        catalogs[lang] = update_values(catalogs[lang], lang)
        catalogs[lang].setdefault('common', {})['church_name'] = NAMES[lang]

    flat = {lang: dict(walk_strings(catalogs[lang])) for lang in NAMES}
    lookup = {}
    for key, value in sorted(flat['en'].items(), key=lambda item: (not item[0].startswith('common.'), item[0])):
        if NAME.search(value) and all(flat[lang].get(key) for lang in NAMES):
            lookup.setdefault(normalize(value), key)
    lookup[NAMES['en']] = 'common.church_name'
    review = set()

    def find_key(text):
        if not NAME.search(text):
            return None
        if text in lookup:
            return lookup[text]
        key = 'name_' + hashlib.sha256(text.encode()).hexdigest()[:20]
        for lang in NAMES:
            catalogs[lang].setdefault('church_names', {})[key] = localized(text, lang)
        lookup[text] = 'church_names.' + key
        # This fallback only localizes the name, not surrounding English prose.
        review.add(text)
        return lookup[text]

    EXCLUDED.discard(NAMES['en'])
    writes = {}
    pages = sorted(root.glob('*.html')) + sorted((root / 'pages').glob('*.html'))
    if not pages:
        raise SystemExit('No website pages found. Run from the website root.')
    for path in pages:
        before = path.read_text(encoding='utf-8')
        after, missing, count, attributes = patch_page(before, find_key)
        review.update(f'{path.name}: {item}' for item in missing if NAME.search(item))
        if before != after:
            writes[path] = after
        print(f'{path.relative_to(root)}: {count} new text markers, {attributes} new attribute markers')

    for filename in ('events.json', 'announcements.json'):
        path = root / 'data' / filename
        data = json.loads(path.read_text(encoding='utf-8'))
        update_event_data(data)
        writes[path] = json.dumps(data, ensure_ascii=False, indent=4) + '\n'
        for group in ('recurringEvents', 'specialEvents', 'announcements'):
            for record in data.get(group, []):
                for field in ('title', 'description'):
                    if NAME.search(str(record.get(field, ''))):
                        for lang in ('fr', 'sw'):
                            if not record.get('translations', {}).get(lang, {}).get(field):
                                review.add(f'{filename}: missing {lang} {field} for {record.get("id", "record")}')

    # Localize the livestream share title; preserve calendar file identifiers.
    path = root / 'js/livestream.js'
    if path.exists():
        before = path.read_text(encoding='utf-8')
        after = before.replace('title: "Body of Christ Church",',
            'title: window.churchI18n?.t("common.church_name", "Body of Christ Church") ?? "Body of Christ Church",')
        if before != after:
            writes[path] = after

    for lang, path in paths.items():
        writes[path] = json.dumps(catalogs[lang], ensure_ascii=False, indent=4) + '\n'
    changes = {path: text for path, text in writes.items() if path.read_text(encoding='utf-8') != text}
    if not args.check:
        for path, text in changes.items():
            path.write_text(text, encoding='utf-8')
    print(f'{"Would update" if args.check else "Updated"} {len(changes)} files across {len(pages)} HTML pages.')
    if review:
        print('REVIEW: name localized where possible; check remaining surrounding text or data:')
        for item in sorted(review):
            print(' -', item)
    else:
        print('All detected unmarked church-name text mapped.')
    print('Run asset versioning and website tests. Review French grammar in context.')


if __name__ == '__main__':
    main()
