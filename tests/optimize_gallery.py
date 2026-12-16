from pathlib import Path
from PIL import Image
import re

page = Path("pages/gallery.html")
content = page.read_text()

def optimize(match):
    tag = match.group(0)

    if 'class="gallery-image"' not in tag:
        return tag

    src = re.search(r'src="([^"]+)"', tag)

    if not src:
        return tag

    url = src.group(1)

    if "-thumb.webp" in url:
        return tag

    source = (page.parent / url).resolve()

    if not source.is_file():
        return tag

    destination = source.with_name(
        source.stem + "-thumb.webp"
    )

    with Image.open(source) as image:
        image.thumbnail(
            (800, 800),
            Image.Resampling.LANCZOS
        )

        image.save(
            destination,
            "WEBP",
            quality=80,
            method=6
        )

    before = source.stat().st_size
    after = destination.stat().st_size

    if after >= before:
        print(f"SKIP: {source.name}")
        return tag

    print(f"OPTIMIZED: {source.name}")
    print(f"  Before: {before / 1024:.1f} KB")
    print(f"  After:  {after / 1024:.1f} KB")
    print(f"  Saved:  {(1-after/before)*100:.1f}%")

    new_url = str(
        Path(url).with_name(destination.name)
    )

    return tag.replace(
        f'src="{url}"',
        f'src="{new_url}"',
        1
    )

updated = re.sub(r'<img\b[^>]*>', optimize, content)

page.write_text(updated)

print("\nGallery thumbnails optimized.")
print("Larger photo viewer links preserved.")
