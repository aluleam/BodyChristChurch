from pathlib import Path
from urllib.parse import unquote
import html

ROOT = Path(__file__).resolve().parent.parent

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp",
    ".gif", ".svg", ".ico", ".avif",
    ".bmp", ".tiff"
}

SOURCE_EXTENSIONS = {
    ".html", ".css", ".js", ".json",
    ".xml", ".md", ".py", ".cjs",
    ".mjs", ".yml", ".yaml", ".txt"
}

EXCLUDED = {
    ".git", ".venv", ".venv-translate",
    "node_modules", "__pycache__",
    "test-results", "playwright-report",
    "performance-reports", "_site"
}


def excluded(path):
    return any(
        part in EXCLUDED
        for part in path.relative_to(ROOT).parts
    )


def format_size(size):
    if size >= 1024 * 1024:
        return f"{size / (1024 * 1024):.2f} MB"

    return f"{size / 1024:.2f} KB"


images = sorted(
    path for path in (ROOT / "images").rglob("*")
    if path.is_file()
    and path.suffix.lower() in IMAGE_EXTENSIONS
)

sources = []

for path in ROOT.rglob("*"):
    if excluded(path):
        continue

    if not path.is_file():
        continue

    if path.suffix.lower() not in SOURCE_EXTENSIONS:
        continue

    if path.resolve() == Path(__file__).resolve():
        continue

    try:
        content = path.read_text(encoding="utf-8")
        content = html.unescape(unquote(content))
        sources.append((path, content.casefold()))

    except (UnicodeError, OSError):
        print(f"WARNING: Could not read {path}")


referenced = []
unused = []

for image in images:
    references = []

    for source, content in sources:
        if image.name.casefold() in content:
            references.append(source.relative_to(ROOT))

    if references:
        referenced.append((image, references))
    else:
        unused.append(image)


print("\n" + "=" * 65)
print("BODY OF CHRIST CHURCH | IMAGE AUDIT")
print("=" * 65)

print("\nREFERENCED IMAGES")
print("-" * 65)

for image, references in referenced:
    print(
        f"KEEP: {image.relative_to(ROOT)} "
        f"| {format_size(image.stat().st_size)}"
    )


print("\nPOTENTIALLY UNUSED IMAGES")
print("-" * 65)

for image in unused:
    print(
        f"REVIEW: {image.relative_to(ROOT)} "
        f"| {format_size(image.stat().st_size)}"
    )


total_size = sum(p.stat().st_size for p in images)

used_size = sum(
    p.stat().st_size for p, _ in referenced
)

unused_size = sum(
    p.stat().st_size for p in unused
)

print("\n" + "=" * 65)
print("IMAGE AUDIT SUMMARY")
print("=" * 65)

print(f"Source files scanned:    {len(sources)}")
print(f"Total images:            {len(images)}")
print(f"Referenced images:       {len(referenced)}")
print(f"Potentially unused:      {len(unused)}")
print(f"Total image size:        {format_size(total_size)}")
print(f"Referenced image size:   {format_size(used_size)}")
print(f"Potential space savings: {format_size(unused_size)}")

if total_size:
    print(
        f"Potential reduction:     "
        f"{unused_size / total_size * 100:.2f}%"
    )

print("\nAUDIT ONLY: No files changed or deleted.")
