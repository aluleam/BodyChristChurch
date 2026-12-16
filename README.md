# Body of Christ Church

Official website of Body of Christ Church in Sioux Falls,
South Dakota.

## Live Website

https://aluleam.github.io/BodyChristChurch/

## Technologies

- HTML5
- CSS3
- JavaScript
- Python
- JSON
- GitHub Pages
- Formspree

## Project Structure

```text
BODY_OF_CHRIST_CHURCH/
├── assets/
├── css/
├── data/
│   ├── announcements.json
│   └── events.json
├── documents/
├── images/
├── js/
├── pages/
├── scripts/
│   ├── audit_images.py
│   ├── generate_sitemap.py
│   ├── optimize_gallery.py
│   ├── optimize_images.py
│   ├── setup_translation_models.py
│   ├── sync_youtube.py
│   ├── update_seo.py
│   └── version_assets.py
├── tests/
├── translation/
├── manage.py
├── image_manager.py
├── MANAGEMENT.md
├── index.html
├── 404.html
├── robots.txt
├── sitemap.xml
└── README.md
```

## Run Locally

From the project directory:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Open http://localhost:8000 in your browser.

## Updating Church Events

Edit:

```text
data/events.json
```

Recurring events and special events are managed separately.

The homepage automatically displays the next special event
that has not ended.

All church event times use America/Chicago.

## Updating Announcements

Edit:

```text
data/announcements.json
```

Important announcements can be marked with:

```json
"important": true
```

Review and remove outdated announcements when necessary.

## Website Testing

Validate HTML pages, internal references, assets and JSON:

```bash
python3 tests/test_website.py
```

Validate JavaScript syntax using Node.js:

```bash
for file in js/*.js; do
    node --check "$file" || exit 1
done
```

Check Git formatting:

```bash
git diff --check
```

## SEO Maintenance

Regenerate page metadata:

```bash
python3 scripts/update_seo.py
```

Regenerate the sitemap:

```bash
python3 scripts/generate_sitemap.py
```

## Website Management

Launch the local management application:

    source .venv/bin/activate
    python manage.py

The management application supports:

- Events and announcements.
- Gallery photographs, blog articles and resources.
- Automatic English, French and Swahili translation.
- Image auditing and WebP optimization.
- Image archiving and restoration.
- Website validation, backups and publishing.

See MANAGEMENT.md for management instructions.
See translation/README.md for translation engine setup.

## Deployment

The public website is hosted using GitHub Pages.

Changes pushed to the main branch trigger deployment.

Test all changes locally before merging into main.

The previous experimental backend has been archived.
GitHub Pages hosts the static website only.

## Development Guidelines

- Keep pages focused on their primary purpose.
- Avoid duplicated church information.
- Maintain mobile and desktop compatibility.
- Preserve accessibility.
- Validate changes before deployment.
- Never commit passwords or private credentials.

## Contact

Body of Christ Church
Sioux Falls, South Dakota

Email: bodyofchristchurch7@yahoo.com
