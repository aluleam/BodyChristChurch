from pathlib import Path
from PIL import Image, ImageOps

images = {
    "images/IMG_E1543.JPG": 1600,
    "images/gallery/IMG_3661.png": 1600,
    "images/gallery/IMG_3662.png": 1600,
    "images/pexels-pixabay-372326.jpg": 1600,
    "images/IMG_E1541.JPG": 1600,
    "images/bodyofchristlogo.JPG": 256,
}

replacements = {}

total_before = 0
total_after = 0

for filename, max_size in images.items():
    original = Path(filename)
    source = original

    if not source.exists():
        archive = Path.cwd().parent / (
            Path.cwd().name + "-image-archive"
        )
        source = archive / original

    if not source.exists():
        print(f"SKIP: {source} not found")
        continue

    destination = original.with_suffix(".webp")

    with Image.open(source) as image:
        image = ImageOps.exif_transpose(image)

        image.thumbnail(
            (max_size, max_size),
            Image.Resampling.LANCZOS
        )

        image.save(
            destination,
            "WEBP",
            quality=85,
            method=6
        )

    before = source.stat().st_size
    after = destination.stat().st_size

    if after >= before:
        print(f"SKIP: No savings for {source.name}")
        continue

    total_before += before
    total_after += after

    replacements[original.as_posix()] = destination.as_posix()

    savings = (1 - after / before) * 100

    print(f"\nOPTIMIZED: {source.name}")
    print(f"  Before: {before / 1024:.1f} KB")
    print(f"  After:  {after / 1024:.1f} KB")
    print(f"  Saved:  {savings:.1f}%")

pages = [
    Path("index.html"),
    Path("404.html"),
    *Path("pages").glob("*.html")
]

for page in pages:
    original = page.read_text()
    updated = original

    for old, new in replacements.items():
        updated = updated.replace(old, new)

    if updated != original:
        page.write_text(updated)
        print(f"UPDATED: {page}")

print("\nIMAGE OPTIMIZATION RESULTS")
print("--------------------------")
print(f"Before: {total_before / 1024:.1f} KB")
print(f"After:  {total_after / 1024:.1f} KB")
print(f"Saved:  {(total_before-total_after) / 1024:.1f} KB")

if total_before:
    print(f"Reduction: {(1-total_after/total_before)*100:.1f}%")

print("\nOriginal photographs preserved.")
