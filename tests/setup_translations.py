import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]

translations = json.loads(
    (root / "data/translations/en.json").read_text(
        encoding="utf-8"
    )
)

pages = [
    root / "index.html",
    root / "404.html",
    *sorted((root / "pages").glob("*.html"))
]

selector = """
<select id="language-selector"
        class="language-selector"
        aria-label="Website language">
    <option value="en" lang="en">English</option>
    <option value="fr" lang="fr">Français</option>
    <option value="sw" lang="sw">Kiswahili</option>
</select>
"""

for page in pages:
    content = page.read_text(encoding="utf-8")

    if 'id="language-selector"' in content:
        print(f"SKIPPED: {page.name}")
        continue

    prefix = "../" if page.parent.name == "pages" else ""

    nav_pattern = (
        r'<nav\b[^>]*class="[^"]*main-navigation[^"]*"'
        r'[^>]*>.*?</nav>'
    )

    def translate_navigation(match):
        nav = match.group()

        for key, label in translations["nav"].items():
            pattern = (
                r'(>)(\s*)'
                + re.escape(label)
                + r'(\s*)(?=<)'
            )

            nav = re.sub(
                pattern,
                lambda m: (
                    m[1] + m[2]
                    + f'<span data-i18n="nav.{key}">'
                    + label + '</span>' + m[3]
                ),
                nav
            )

        return nav.replace(
            '</ul>\n</nav>',
            f'<li>{selector}</li>\n</ul>\n</nav>'
        )

    content, count = re.subn(
        nav_pattern,
        translate_navigation,
        content,
        flags=re.DOTALL
    )

    if count != 1 or 'id="language-selector"' not in content:
        print(f"REVIEW REQUIRED: {page.name}")
        continue

    content = re.sub(
        r'(<a\b[^>]*class="[^"]*btn-give[^"]*"[^>]*>)'
        r'(\s*)Give(\s*)(</a>)',
        r'\1\2<span data-i18n="nav.give">Give</span>\3\4',
        content
    )

    script = (
        f'<script src="{prefix}js/language.js" defer></script>'
    )

    content = content.replace(
        "</head>",
        f"    {script}\n</head>",
        1
    )

    page.write_text(content, encoding="utf-8")

    print(f"UPDATED: {page.relative_to(root)}")

print("\nNavigation translation integration complete.")
