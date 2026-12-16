from pathlib import Path
from html.parser import HTMLParser
from html import escape
import json
import re

ROOT = Path(__file__).resolve().parent.parent

BASE_URL = "https://aluleam.github.io/BodyChristChurch/"

LOGO_URL = BASE_URL + "images/bodyofchristlogo.webp"
IMAGE_URL = BASE_URL + "images/IMG_E1543.webp"

CHURCH_NAME = "Body of Christ Church"

files = [
    ROOT / "index.html",
    *sorted((ROOT / "pages").glob("*.html"))
]


class MetadataParser(HTMLParser):

    def __init__(self):
        super().__init__()

        self.title = ""
        self.description = ""
        self.inside_title = False

    def handle_starttag(self, tag, attrs):

        attrs = dict(attrs)

        if tag == "title":
            self.inside_title = True

        if tag == "meta":

            if attrs.get("name") == "description":
                self.description = attrs.get("content", "")

    def handle_endtag(self, tag):

        if tag == "title":
            self.inside_title = False

    def handle_data(self, data):

        if self.inside_title:
            self.title += data


updates = {}

for file in files:

    if file.name == "thank-you.html":
        continue

    content = file.read_text(encoding="utf-8")

    parser = MetadataParser()
    parser.feed(content)
    parser.close()

    title = escape(" ".join(parser.title.split()), quote=True)

    description = escape(
        " ".join(parser.description.split()),
        quote=True
    )

    if not title or not description:
        raise SystemExit(
            f"Missing metadata: {file.name}"
        )

    if file.name == "index.html":

        canonical = BASE_URL

    else:

        canonical = (
            BASE_URL +
            file.relative_to(ROOT).as_posix()
        )

    metadata = f'''
    <!-- SEO METADATA START -->

    <link rel="canonical" href="{canonical}">

    <meta property="og:type" content="website">
    <meta property="og:site_name" content="{CHURCH_NAME}">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{description}">
    <meta property="og:url" content="{canonical}">
    <meta property="og:image" content="{IMAGE_URL}">
    <meta property="og:locale" content="en_US">

    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{title}">
    <meta name="twitter:description" content="{description}">
    <meta name="twitter:image" content="{IMAGE_URL}">
'''

    if file.name == "index.html":

        structured_data = {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": CHURCH_NAME,
            "url": BASE_URL,
            "logo": LOGO_URL,
            "image": IMAGE_URL,
            "sameAs": [
                "https://www.youtube.com/@bodyofchristchurchkanisala8089"
            ]
        }

        metadata += (
            '\n    <script type="application/ld+json">\n'
            + json.dumps(structured_data, indent=4)
            + '\n    </script>\n'
        )

    metadata += "\n    <!-- SEO METADATA END -->\n"

    # Remove previously generated metadata.
    content = re.sub(
        r'<!-- SEO METADATA START -->.*?'
        r'<!-- SEO METADATA END -->',
        "",
        content,
        flags=re.DOTALL
    )

    if content.count("</head>") != 1:
        raise SystemExit(
            f"Unexpected head structure: {file.name}"
        )

    updated = content.replace(
        "</head>",
        metadata + "\n</head>",
        1
    )

    updates[file] = updated

for file, content in updates.items():

    file.write_text(content, encoding="utf-8")

    print(f"UPDATED SEO: {file.relative_to(ROOT)}")

print(f"\nSEO updated on {len(updates)} pages.")
