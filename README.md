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
├── backend/
├── css/
├── data/
│   ├── announcements.json
│   └── events.json
├── documents/
├── images/
├── js/
├── pages/
├── tests/
│   ├── test_website.py
│   ├── generate_sitemap.py
│   └── update_seo.py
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
python3 tests/update_seo.py
```

Regenerate the sitemap:

```bash
python3 tests/generate_sitemap.py
```

## Deployment

The public website is hosted using GitHub Pages.

Changes pushed to the main branch trigger deployment.

Test all changes locally before merging into main.

The Python backend is reserved for future development.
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
