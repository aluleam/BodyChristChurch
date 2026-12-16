from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
import hashlib
import re

ROOT = Path(__file__).resolve().parent.parent

files = [
    ROOT / "index.html",
    ROOT / "404.html",
    *sorted((ROOT / "pages").glob("*.html"))
]

pattern = re.compile(
    r'(href|src)=(["\'])(.*?)\2'
)

total = 0

for file in files:

    content = file.read_text(encoding="utf-8")

    def version_asset(match):

        attribute, quote, url = match.groups()

        parsed = urlsplit(url)

        if parsed.scheme or parsed.netloc:
            return match.group()

        asset = (file.parent / parsed.path).resolve()

        if asset.suffix not in (".css", ".js"):
            return match.group()

        if not asset.is_file():
            return match.group()

        version = hashlib.sha256(
            asset.read_bytes()
        ).hexdigest()[:12]

        updated_url = urlunsplit((
            "",
            "",
            parsed.path,
            f"v={version}",
            parsed.fragment
        ))

        return f"{attribute}={quote}{updated_url}{quote}"

    updated = pattern.sub(version_asset, content)

    if updated != content:

        file.write_text(updated, encoding="utf-8")

        total += 1

        print(f"UPDATED: {file.relative_to(ROOT)}")

print(f"\nAsset versioning complete: {total} pages updated.")
