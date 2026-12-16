"""Isolated regression tests for manage.py; never modify the real website."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from io import BytesIO

spec = importlib.util.spec_from_file_location('church_manager', Path(__file__).resolve().parent.parent / 'manage.py')
manager = importlib.util.module_from_spec(spec)
spec.loader.exec_module(manager)


class ManagementTests(unittest.TestCase):
    def setUp(self):
        from unittest.mock import patch
        self.translation_mode = patch(
            "sys.stdin.isatty",
            return_value=False
        )
        self.translation_mode.start()
        self.addCleanup(self.translation_mode.stop)

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / 'website'
        self.root.mkdir()
        for name in ('ROOT', 'BACKUPS'):
            p = patch.object(manager, name, self.root if name == 'ROOT' else Path(tmp.name) / 'backups')
            p.start()
            self.addCleanup(p.stop)
        self.write('data/events.json', {'timezone': 'America/Chicago', 'recurringEvents': [], 'specialEvents': []})
        self.write('data/announcements.json', {'announcements': []})
        for lang in manager.LANGS:
            self.write(f'data/translations/{lang}.json', {'existing': {'title': 'preserve'}})
        for kind, grid in manager.GRIDS.items():
            manager.atomic(self.root / f'pages/{kind}.html', f'<div id="{grid}"><p>Original content</p></div>\n'.encode())

    def write(self, rel, obj):
        manager.atomic(self.root / rel, manager.encoded(obj))

    def test_event_creation_and_edit(self):
        values = ['English', 'Description', 'French', 'Description FR', 'Swahili', 'Description SW', 'special', '2027-01-20', '13:00', '15:00', 'Church']
        with patch('builtins.input', side_effect=values):
            event = manager.event_form()
        self.assertEqual(event['date'], '2027-01-20')
        self.assertEqual(event['translations']['sw']['title'], 'Swahili')
        with patch('builtins.input', side_effect=[''] * len(values)):
            updated = manager.event_form(event)
        self.assertEqual(event, updated)

    def test_invalid_event_time(self):
        with patch('builtins.input', side_effect=['T', 'D'] * 3 + ['special', '2027-01-20', '15:00', '13:00']):
            with self.assertRaises(ValueError):
                manager.event_form()

    def test_announcement_link_and_expiration(self):
        self.write('data/events.json', {'specialEvents': [{'id': 'event-test'}], 'recurringEvents': []})
        with patch('builtins.input', side_effect=['T', 'D'] * 3 + ['special-event', '2027-01-01', 'yes', 'event-test', '2027-01-20T16:00']):
            item = manager.announcement_form()
        self.assertEqual(item['eventId'], 'event-test')
        self.assertEqual(item['expiresAt'], '2027-01-20T16:00')
        self.assertTrue(item['important'])

    def test_cancel_leaves_files_unchanged(self):
        p = self.root / 'data/events.json'
        before = p.read_bytes()
        with patch.object(manager, 'yes', return_value=False), patch.object(manager, 'validate') as check:
            manager.apply({'data/events.json': b'new'})
        self.assertEqual(p.read_bytes(), before)
        check.assert_not_called()

    def test_save_backup_restore(self):
        p = self.root / 'data/events.json'
        before = p.read_bytes()
        with patch.object(manager, 'yes', return_value=True), patch.object(manager, 'validate'):
            manager.apply({'data/events.json': b'new', 'data/new.json': b'{}'})
        self.assertEqual(p.read_bytes(), b'new')
        backup = next(x for x in manager.BACKUPS.iterdir() if x.is_dir())
        manager.restore(backup)
        self.assertEqual(p.read_bytes(), before)
        self.assertFalse((self.root / 'data/new.json').exists())

    def test_failed_validation_rolls_back(self):
        p = self.root / 'data/events.json'
        before = p.read_bytes()
        with patch.object(manager, 'yes', return_value=True), patch.object(manager, 'validate', side_effect=subprocess.CalledProcessError(1, 'test')):
            with self.assertRaises(subprocess.CalledProcessError):
                manager.apply({'data/events.json': b'bad', 'data/new.json': b'{}'})
        self.assertEqual(p.read_bytes(), before)
        self.assertFalse((self.root / 'data/new.json').exists())

    def test_render_all_content_and_delete(self):
        records = manager.registry()
        for kind in manager.GRIDS:
            ident = kind + '-test'
            fields = dict(title='<script>alert(1)</script>', description='Description', category_label='Category', alt='Photo', body='Body', read_more='Read', format='PDF', button='Open')
            record = {'id': ident, 'category': manager.CATEGORIES[kind][0], 'text': {lang: dict(fields) for lang in manager.LANGS}, 'dimensions': [800, 400], 'href': 'https://example.org/resource'}
            records[kind].append(record)
            changes = manager.render_changes(kind, records)
            for rel, data in changes.items():
                manager.atomic(self.root / rel, data)
            html = changes[f'pages/{kind}.html'].decode()
            self.assertIn('Original content', html)
            self.assertIn('&lt;script&gt;', html)
            self.assertNotIn('<script>', html)
            self.assertIn(f'managed.{ident}.title', html)
            self.assertEqual(manager.read_json('data/translations/fr.json')['existing']['title'], 'preserve')
        self.assertEqual(len(manager.read_json('data/translations/sw.json')['managed']), 3)
        records['gallery'].clear()
        changes = manager.render_changes('gallery', records)
        self.assertNotIn('managed.gallery-test.title', changes['pages/gallery.html'].decode())
        self.assertIn('Original content', changes['pages/gallery.html'].decode())
        self.assertNotIn('gallery-test', json.loads(changes['data/translations/en.json'])['managed'])

    def test_photo_optimization(self):
        from PIL import Image
        path = self.root / 'source.png'
        Image.new('RGB', (2000, 1000), 'blue').save(path)
        files, dimensions = manager.photo_assets(path, 'test')
        self.assertEqual(dimensions, [800, 400])
        for filename, size in [('test.webp', (1600, 800)), ('test-thumb.webp', (800, 400))]:
            with Image.open(BytesIO(files['images/gallery/' + filename])) as im:
                self.assertEqual(im.format, 'WEBP')
                self.assertEqual(im.size, size)

    def test_unsafe_paths_and_urls(self):
        for path in ('../outside', '/tmp/outside'):
            with self.assertRaises(ValueError):
                manager.safe_path(path)
        for url in ('http://example.org', 'javascript:alert(1)', 'https://user:pass@example.org'):
            with self.assertRaises(ValueError):
                manager.resource_link(url)
        self.assertEqual(manager.resource_link('https://example.org'), 'https://example.org')

    def test_linked_event_deletion_blocked(self):
        self.write('data/events.json', {'specialEvents': [{'id': 'linked', 'title': 'Event'}], 'recurringEvents': []})
        self.write('data/announcements.json', {'announcements': [{'eventId': 'linked'}]})
        with patch('builtins.input', side_effect=['specialEvents', 'delete', '1']):
            with self.assertRaisesRegex(ValueError, 'links to this event'):
                manager.manage_json('event')
        self.assertEqual(len(manager.read_json('data/events.json')['specialEvents']), 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
