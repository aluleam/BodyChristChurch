#!/usr/bin/env python3
"""Local Body of Christ Church content manager. Python 3.10+; Pillow for photos."""
from pathlib import Path
from datetime import datetime, date, time
from html import escape
from io import BytesIO
from urllib.parse import urlsplit
import json
import re
import shutil
import subprocess
import sys
import tempfile
import uuid

ROOT = Path(__file__).resolve().parent
LANGS = ('en', 'fr', 'sw')
BACKUPS = ROOT.parent / (ROOT.name + '-management-backups')
LOCATION = 'Oak Hills Baptist Church, 6201 S Lyncrest Ave, Sioux Falls, SD 57108'
CATEGORIES = {
    'event': ('worship', 'prayer', 'bible-study', 'youth', 'outreach', 'special'),
    'announcement': ('special-event', 'worship', 'prayer', 'bible-study', 'youth', 'outreach', 'general'),
    'gallery': ('worship', 'bible-study', 'fellowship', 'youth', 'outreach', 'special-events'),
    'blog': ('faith', 'family', 'youth', 'community', 'events', 'prayer'),
    'resources': ('bible-study', 'sermons', 'documents', 'events', 'membership', 'outreach'),
}
GRIDS = {'gallery': 'gallery-grid', 'blog': 'blog-posts', 'resources': 'resource-grid'}
REGISTRY = 'data/managed-content.json'


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def encoded(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=4) + '\n').encode('utf-8')


def run(*args, capture=False):
    return subprocess.run(args, cwd=ROOT, check=True, text=True, capture_output=capture)


def ask(label, default=None):
    while True:
        value = input(f'{label}' + (f' [{default}]' if default is not None else '') + ': ').strip()
        if value == '/cancel':
            raise ValueError('Cancelled')
        if value:
            return value
        if default is not None:
            return default
        print('Required. Type /cancel to return.')


def optional(label, default=''):
    value = ask(label + ' (type - to clear)', default)
    return '' if value == '-' else value


def yes(label):
    return input(label + ' [y/N]: ').strip().lower() == 'y'


def choose(label, options, default=None):
    print(label + ': ' + ', '.join(options))
    while True:
        answer = ask('Choice', default)
        if answer in options:
            return answer
        print('Choose a listed value.')


def iso_date(label, default=None):
    value = ask(label + ' (YYYY-MM-DD)', default)
    if date.fromisoformat(value).isoformat() != value:
        raise ValueError('Use YYYY-MM-DD')
    return value


def clock(label, default=None):
    value = ask(label + ' (HH:MM Central)', default)
    if not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d', value):
        raise ValueError('Use 24-hour HH:MM')
    return value


def slug(prefix):
    return prefix + '-' + uuid.uuid4().hex[:12]


def manual_language_fields(fields, old=None):
    old = old or {}
    result = {}

    for lang in LANGS:
        result[lang] = {
            field: ask(
                f'{lang.upper()} {field}',
                old.get(lang, {}).get(field)
            )
            for field in fields
        }

    return result


def language_fields(fields, old=None):
    old = old or {}

    # Preserve manual behavior in automated tests
    # and non-interactive environments.
    if not sys.stdin.isatty():
        return manual_language_fields(fields, old)

    print("\nTRANSLATION OPTIONS")
    print("1. Enter all languages manually")
    print("2. Automatically translate from English")
    print("3. Automatically translate from French")
    print("4. Automatically translate from Swahili")

    options = {
        "2": "en",
        "3": "fr",
        "4": "sw"
    }

    while True:
        choice = ask("Select an option", "1")

        if choice == "1":
            return manual_language_fields(fields, old)

        if choice in options:
            break

        print("Invalid option.")

    source = options[choice]

    source_fields = {
        field: ask(
            f'{source.upper()} {field}',
            old.get(source, {}).get(field)
        )
        for field in fields
    }

    result = {
        lang: dict(old.get(lang, {}))
        for lang in LANGS
    }

    result[source].update(source_fields)

    try:
        from translation import translate_all

        for field, text in source_fields.items():
            print(f"Translating {field}...")

            translations = translate_all(text, source)

            for lang in LANGS:
                value = translations[lang]

                if not isinstance(value, str) or not value.strip():
                    raise ValueError("Empty or invalid translation")

                result[lang][field] = (
                    text if lang == source else value
                )

    except Exception as error:
        print(f"Automatic translation failed: {error}")
        print("Switching to manual translation.")

        return manual_language_fields(fields, result)

    print("\nREVIEW GENERATED TRANSLATIONS")
    print("Press Enter to accept or type a correction.")

    reviewed = manual_language_fields(fields, result)

    if not yes("Approve these translations?"):
        raise ValueError("Translation approval cancelled.")

    return reviewed


def localized_old(record):
    return {'en': record, **record.get('translations', {})}


def pick(items):
    for i, item in enumerate(items, 1):
        label = item.get('title') or item.get('text', {}).get('en', {}).get('title') or item['id']
        print(f'{i}. {label} ({item["id"]})')
    if not items:
        print('No records.')
        return None
    value = input('Record number (Enter cancels): ').strip()
    if not value:
        return None
    if not value.isdigit() or not 1 <= int(value) <= len(items):
        raise ValueError('Invalid record number')
    return items[int(value)-1]


def safe_path(rel):
    root = ROOT.resolve()
    relative = Path(rel)
    path = root / relative
    resolved = path.resolve()

    if (
        relative.is_absolute()
        or '..' in relative.parts
        or resolved == root
        or not resolved.is_relative_to(root)
        or path.is_symlink()
    ):
        raise ValueError('Unsafe path: ' + str(rel))

    return path


def atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        f.write(data)
    try:
        if path.exists():
            shutil.copymode(path, temp)
        else:
            temp.chmod(0o644)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def snapshot(changes):
    folder = BACKUPS / (datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:8])
    folder.mkdir(parents=True)
    manifest = {}
    for rel in changes:
        path = safe_path(rel)
        manifest[rel] = path.exists()
        if path.exists():
            dest = folder / 'files' / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)
    (folder / 'manifest.json').write_bytes(encoded(manifest))
    return folder


def restore(folder):
    manifest = json.loads((folder / 'manifest.json').read_text())
    for rel, existed in manifest.items():
        target = safe_path(rel)
        if existed:
            atomic(target, (folder / 'files' / rel).read_bytes())
        else:
            target.unlink(missing_ok=True)


def validate(audit=False):
    for name in ('test_website.py', 'test_translations.py', 'test_security.py'):
        run(sys.executable, 'tests/' + name)
    for js in sorted((ROOT / 'js').glob('*.js')):
        run('node', '--check', str(js))
    run('git', 'diff', '--check')
    if audit:
        run('npm', 'audit')


def apply(changes):
    if not changes:
        return
    print('\nFiles to update:')
    for rel in changes:
        print('  ' + rel)
    if not yes('Save these changes locally?'):
        return
    folder = snapshot(changes)
    try:
        for rel, content in changes.items():
            target = safe_path(rel)
            if content is None:
                target.unlink(missing_ok=True)
            else:
                atomic(target, content)
        validate()
    except (Exception, KeyboardInterrupt):
        restore(folder)
        print('Changes rolled back. Backup:', folder)
        raise
    print('Saved locally. Backup:', folder)
    with (BACKUPS / 'activity.log').open('a', encoding='utf-8') as log:
        log.write(f'{datetime.now().isoformat()} saved {", ".join(changes)}\n')


def event_form(old=None, recurring=False):
    old = old or {}
    record = dict(old)
    texts = language_fields(('title', 'description'), localized_old(old))
    record.update(texts['en'], translations={k: texts[k] for k in ('fr', 'sw')})
    record.setdefault('id', slug('event'))
    record['category'] = choose('Category', CATEGORIES['event'], old.get('category', 'special'))
    if recurring:
        day = ask('Weekday 0=Sunday ... 6=Saturday', str(old.get('dayOfWeek', 0)))
        if day not in tuple(map(str, range(7))):
            raise ValueError('Invalid weekday')
        record['dayOfWeek'] = int(day)
    else:
        record['date'] = iso_date('Event date', old.get('date'))
    record['startTime'] = clock('Start', old.get('startTime', '13:00'))
    record['endTime'] = clock('End', old.get('endTime', '16:00'))
    if record['endTime'] <= record['startTime']:
        raise ValueError('End must follow start on the same day')
    record['location'] = ask('Location', old.get('location', LOCATION))
    if not recurring and 'expiresAt' in old:
        print('Existing custom expiration retained:', old['expiresAt'])
    return record


def announcement_form(old=None):
    old = old or {}
    record = dict(old)
    texts = language_fields(('title', 'description'), localized_old(old))
    record.update(texts['en'], translations={k: texts[k] for k in ('fr', 'sw')})
    record.setdefault('id', slug('announcement'))
    choices = tuple(dict.fromkeys((*CATEGORIES['announcement'], old.get('category', 'general'))))
    record['category'] = choose('Category', choices, old.get('category', 'general'))
    record['date'] = iso_date('Announcement date', old.get('date', date.today().isoformat()))
    record['important'] = choose('Important', ('yes', 'no'), 'yes' if old.get('important') else 'no') == 'yes'
    events = read_json('data/events.json')['specialEvents']
    print('Linkable special events:', ', '.join(e['id'] for e in events) or 'none')
    link = optional('Linked event ID', old.get('eventId', ''))
    if link and link not in {e['id'] for e in events}:
        raise ValueError('Unknown special event ID')
    if link:
        record['eventId'] = link
    else:
        record.pop('eventId', None)
    deadline = optional('Expiration YYYY-MM-DDTHH:MM Central (optional)', old.get('expiresAt', ''))
    if deadline:
        if datetime.fromisoformat(deadline).isoformat(timespec='minutes') != deadline or len(deadline) != 16:
            raise ValueError('Invalid expiration format')
        record['expiresAt'] = deadline
    else:
        record.pop('expiresAt', None)
    return record


def manage_json(kind):
    path = 'data/events.json' if kind == 'event' else 'data/announcements.json'
    obj = read_json(path)
    key = 'announcements'
    if kind == 'event':
        key = choose('Event type', ('specialEvents', 'recurringEvents'), 'specialEvents')
    items = obj[key]
    action = choose('Action', ('list', 'add', 'edit', 'delete', 'back'), 'list')
    if action == 'back':
        return
    if action == 'list':
        for item in items:
            print(f"{item['id']} | {item['title']} | {item.get('date', 'weekly')} | {item.get('startTime', '')}")
        return
    old = pick(items) if action != 'add' else None
    if action != 'add' and old is None:
        return
    if action == 'delete':
        if kind == 'event' and any(a.get('eventId') == old['id'] for a in read_json('data/announcements.json')['announcements']):
            raise ValueError('An announcement links to this event. Unlink it first.')
        if not yes('Delete ' + old['title'] + '?'):
            return
        items.remove(old)
    else:
        new = event_form(old, key == 'recurringEvents') if kind == 'event' else announcement_form(old)
        if old is None:
            items.append(new)
        else:
            items[items.index(old)] = new
    apply({path: encoded(obj)})


def registry():
    return read_json(REGISTRY) if (ROOT / REGISTRY).exists() else {k: [] for k in GRIDS}


def photo_assets(source, ident):
    from PIL import Image, ImageOps
    files = {}
    with Image.open(source) as raw:
        image = ImageOps.exif_transpose(raw).convert('RGB')
        image.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
        for suffix, limit, quality in (('', 1600, 85), ('-thumb', 800, 80)):
            copy = image.copy()
            copy.thumbnail((limit, limit), Image.Resampling.LANCZOS)
            buf = BytesIO()
            copy.save(buf, 'WEBP', quality=quality, method=6)
            files[f'images/gallery/{ident}{suffix}.webp'] = buf.getvalue()
            if suffix:
                dimensions = list(copy.size)
    return files, dimensions


def resource_link(value):
    url = urlsplit(value)
    if url.scheme == 'https' and url.hostname and not url.username and not url.password:
        return value
    raise ValueError('Use an HTTPS link, or choose a local PDF import.')


def card_form(kind, old=None):
    old = old or {}
    record = dict(old)
    record.setdefault('id', slug(kind))
    record['category'] = choose('Category', CATEGORIES[kind], old.get('category', CATEGORIES[kind][0]))
    fields = ['title', 'description', 'category_label']
    if kind == 'gallery':
        fields += ['alt']
    elif kind == 'blog':
        fields += ['body', 'read_more']
    else:
        fields += ['format', 'button']
    record['text'] = language_fields(fields, old.get('text'))
    files = {}
    if kind == 'gallery' and (not old or yes('Replace photograph?')):
        if not yes('Confirm permission to publish this photograph?'):
            raise ValueError('Photo not approved')
        source = Path(ask('Photo file path')).expanduser()
        files, record['dimensions'] = photo_assets(source, record['id'])
    if kind == 'resources' and (not old or yes('Replace resource link or file?')):
        mode = choose('Resource type', ('link', 'pdf'), 'link')
        if mode == 'pdf':
            if not yes('Confirm permission to publish this document?'):
                raise ValueError('Document not approved')
            source = Path(ask('PDF file path')).expanduser()
            content = source.read_bytes()
            if not content.startswith(b'%PDF-'):
                raise ValueError('Not a PDF file')
            if len(content) > 25 * 1024 * 1024:
                raise ValueError('PDF exceeds the 25 MiB manager limit')
            rel = f'documents/{record["id"]}.pdf'
            files[rel] = content
            record['href'] = '../' + rel
        else:
            record['href'] = resource_link(ask('HTTPS URL', old.get('href') if old.get('href', '').startswith('https://') else None))
    return record, files


def markup(kind, record):
    ident = record['id']
    cat = escape(record['category'], quote=True)
    en = record['text']['en']
    prefix = f'managed.{ident}.'
    def element(tag, field, cls=''):
        attr = f' class="{cls}"' if cls else ''
        return f'<{tag}{attr} data-i18n="{prefix}{field}">{escape(en[field])}</{tag}>'
    if kind == 'gallery':
        w, h = record['dimensions']
        return f'''<figure class="gallery-item" id="{ident}" data-category="{cat}">
    <a href="../images/gallery/{ident}.webp" class="gallery-image-link" data-lightbox="church-gallery">
        <img src="../images/gallery/{ident}-thumb.webp" alt="{escape(en['alt'], quote=True)}" data-i18n-alt="{prefix}alt" class="gallery-image" width="{w}" height="{h}" loading="lazy" decoding="async">
    </a>
    <figcaption class="gallery-caption">{element('span', 'category_label', 'gallery-category')}{element('h3', 'title')}{element('p', 'description')}</figcaption>
</figure>'''
    if kind == 'blog':
        return f'''<article class="blog-post post-card" id="{ident}" data-category="{cat}" data-tags="{cat}">
    <div class="post-content">
        {element('span', 'category_label', 'post-category')}
        {element('h3', 'title', 'post-title')}
        {element('p', 'description', 'post-excerpt')}
        <details class="article-details">{element('summary', 'read_more', 'read-more')}<div class="article-body">{element('p', 'body')}</div></details>
    </div>
</article>'''
    return f'''<article class="resource-card" id="{ident}" data-category="{cat}" data-keywords="{cat}">
    <div class="resource-meta">{element('span', 'category_label', 'resource-category')}{element('span', 'format', 'resource-format')}</div>
    {element('h3', 'title')}{element('p', 'description')}
    <a href="{escape(record['href'], quote=True)}" class="btn btn-primary" data-i18n="{prefix}button">{escape(en['button'])}</a>
</article>'''


def render_changes(kind, records):
    path = f'pages/{kind}.html'
    html = (ROOT / path).read_text(encoding='utf-8')
    start, end = '<!-- MANAGER START -->', '<!-- MANAGER END -->'
    block = start + '\n' + '\n'.join(markup(kind, r) for r in records[kind]) + '\n' + end
    if start in html or end in html:
        if html.count(start) != 1 or html.count(end) != 1 or html.index(start) >= html.index(end):
            raise ValueError('Unexpected managed content markers')
        html = html[:html.index(start)] + block + html[html.index(end)+len(end):]
    else:
        pattern = r'<div\b[^>]*\bid="' + GRIDS[kind] + r'"[^>]*>'
        matches = list(re.finditer(pattern, html))
        if len(matches) != 1:
            raise ValueError('Expected grid not found exactly once')
        pos = matches[0].end()
        html = html[:pos] + '\n' + block + '\n' + html[pos:]
    changes = {path: html.encode('utf-8'), REGISTRY: encoded(records)}
    for lang in LANGS:
        path = f'data/translations/{lang}.json'
        translations = read_json(path)
        translations['managed'] = {r['id']: r['text'][lang] for group in records.values() for r in group}
        changes[path] = encoded(translations)
    return changes


def manage_cards(kind):
    records = registry()
    items = records[kind]
    print('This module manages new entries created by this application. Original website cards are preserved.')
    action = choose('Action', ('list', 'add', 'edit', 'delete', 'back'), 'list')
    if action == 'back':
        return
    if action == 'list':
        for item in items:
            print(item['id'], '|', item['text']['en']['title'])
        if not items:
            print('No manager-created entries yet.')
        return
    old = pick(items) if action != 'add' else None
    if action != 'add' and old is None:
        return
    assets = {}
    if action == 'delete':
        if not yes('Remove ' + old['text']['en']['title'] + '?'):
            return
        items.remove(old)
        # Retain media files: other pages may reference them.
    else:
        new, assets = card_form(kind, old)
        if old is None:
            items.append(new)
        else:
            items[items.index(old)] = new
    apply({**render_changes(kind, records), **assets})


def restore_backup():
    folders = sorted((p for p in BACKUPS.glob('*') if p.is_dir() and (p / 'manifest.json').is_file()), reverse=True)
    if not folders:
        print('No backups found.')
        return
    for i, folder in enumerate(folders, 1):
        print(f'{i}. {folder.name}')
    selection = ask('Backup number')
    if not selection.isdigit() or not 1 <= int(selection) <= len(folders):
        raise ValueError('Invalid backup number')
    folder = folders[int(selection)-1]
    manifest = json.loads((folder / 'manifest.json').read_text())
    if not isinstance(manifest, dict) or not all(isinstance(k, str) and isinstance(v, bool) for k, v in manifest.items()):
        raise ValueError('Invalid backup manifest')
    print(f'Restore {len(manifest)} file(s) to the local project. Other files are not removed.')
    changes = {}
    for rel, existed in manifest.items():
        safe_path(rel)
        source = (folder / 'files' / rel).resolve()
        if not source.is_relative_to(folder.resolve() / 'files'):
            raise ValueError('Unsafe backup path')
        changes[rel] = source.read_bytes() if existed else None
    apply(changes)


def backup_all():
    files = ['index.html', '404.html', 'manage.py', 'package.json', 'package-lock.json', '.gitignore', 'robots.txt', 'sitemap.xml']
    for folder in ('data', 'pages', 'css', 'js', 'images', 'documents', 'assets', 'tests', 'scripts', '.github/workflows'):
        files.extend(str(p.relative_to(ROOT)) for p in (ROOT / folder).rglob('*') if p.is_file() and not p.is_symlink() and '__pycache__' not in p.parts)
    files = [f for f in files if (ROOT / f).is_file()]
    print('Backup created:', snapshot(files))


def publish():
    if run('git', 'branch', '--show-current', capture=True).stdout.strip() != 'main':
        raise ValueError('Switch to main before publishing')
    run('git', 'status', '--short')
    print('Stage only files you intend to publish in a separate terminal, then return here.')
    if not yes('Review and publish currently staged changes?'):
        return
    if not run('git', 'diff', '--cached', '--name-only', capture=True).stdout.strip():
        raise ValueError('No staged changes. Use git add with specific paths first.')
    # Require staged tree to match working tree for tracked files; no hidden unstaged edits.
    run('git', 'diff', '--exit-code')
    untracked = run('git', 'ls-files', '--others', '--exclude-standard', capture=True).stdout.strip()
    if untracked:
        raise ValueError('Untracked files remain. Review and stage or ignore them before publishing.')
    run('git', '--no-pager', 'diff', '--cached', '--stat')
    run('git', '--no-pager', 'diff', '--cached', '--check')
    print('Review the full staged diff separately with git diff --cached before approving.')
    validate(audit=True)
    if not yes('Commit the reviewed staged files?'):
        return
    run('git', 'commit', '-m', ask('Commit message', 'Update church website content'))
    if yes('Push main to GitHub and trigger deployment?'):
        run('git', 'push', 'origin', 'main')
        print('Push completed. Check https://github.com/aluleam/BodyChristChurch/actions for deployment result.')


def preview():
    print('Open http://127.0.0.1:8000/ — Ctrl+C stops preview.')
    run(sys.executable, '-m', 'http.server', '8000', '--bind', '127.0.0.1')



def image_management():
    from image_manager import main as image_menu
    image_menu()


def main():
    if not (ROOT / 'data/events.json').is_file() or not (ROOT / 'pages/gallery.html').is_file():
        raise SystemExit('Place manage.py in the church website project root.')
    actions = [
        ('Manage events', lambda: manage_json('event')),
        ('Manage announcements', lambda: manage_json('announcement')),
        ('Manage gallery photographs', lambda: manage_cards('gallery')),
        ('Manage blog articles', lambda: manage_cards('blog')),
        ('Manage resources', lambda: manage_cards('resources')),
        ('Run website validation and npm audit', lambda: validate(audit=True)),
        ('Preview website locally', preview),
        ('Check Git status', lambda: run('git', 'status', '--short')),
        ('Publish staged website changes', publish),
        ('Create website backup', backup_all),
        ('Restore files from a backup', restore_backup),
        ('Manage website images', image_management),
    ]
    while True:
        print('\n' + '=' * 55 + '\nBODY OF CHRIST CHURCH | Website Manager v1.0\n' + '=' * 55)
        for i, (label, _) in enumerate(actions, 1):
            print(f'{i}. {label}')
        print('0. Exit')
        try:
            choice = input('Select an option: ').strip()
            if choice == '0':
                return
            if not choice.isdigit() or not 1 <= int(choice) <= len(actions):
                print('Invalid option')
                continue
            actions[int(choice)-1][1]()
        except EOFError:
            return
        except KeyboardInterrupt:
            print('\nCancelled')
        except Exception as exc:
            print('ERROR:', exc)


if __name__ == '__main__':
    main()
