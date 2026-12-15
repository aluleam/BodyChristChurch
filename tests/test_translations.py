import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]

languages = ["en", "fr", "sw"]
catalogs = {}

for lang in languages:
    file = root / f"data/translations/{lang}.json"
    catalogs[lang] = json.loads(
        file.read_text(encoding="utf-8")
    )

pages = [
    root / "index.html",
    root / "404.html",
    *sorted((root / "pages").glob("*.html"))
]

errors = 0
checked = 0

for page in pages:
    content = page.read_text(encoding="utf-8")

    keys = set(re.findall(
        r'data-i18n(?:-[\w-]+)?="([^"]+)"',
        content
    ))

    for key in sorted(keys):
        for lang, catalog in catalogs.items():
            value = catalog

            for part in key.split("."):
                if not isinstance(value, dict):
                    value = None
                    break

                value = value.get(part)

            checked += 1

            if not isinstance(value, str) or not value.strip():
                print(
                    f"ERROR: {page.name} | "
                    f"{lang} | Missing: {key}"
                )
                errors += 1

    print(f"SCANNED: {page.name} ({len(keys)} keys)")

print("\nTRANSLATION TEST RESULTS")
print("-" * 50)
print(f"Translation references checked: {checked}")
print(f"Errors: {errors}")

if errors:
    raise SystemExit(1)

print("PASSED: All referenced translations are valid.")
