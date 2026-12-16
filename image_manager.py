from pathlib import Path
from urllib.parse import unquote
from io import BytesIO
from PIL import Image, ImageOps
import hashlib
import html

ROOT = Path(__file__).resolve().parent

ARCHIVE = ROOT.parent / (
    ROOT.name + "-image-archive"
)

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp",
    ".gif", ".svg", ".ico", ".avif",
    ".bmp", ".tiff", ".tif"
}

SOURCE_EXTENSIONS = {
    ".html", ".css", ".js", ".json",
    ".xml", ".svg", ".webmanifest",
    ".txt", ".mjs"
}


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def size_mb(size):
    return f"{size / 1024**2:.2f} MB"


def get_images(folder):
    return sorted(
        p for p in folder.rglob("*")
        if p.is_file()
        and not p.is_symlink()
        and p.suffix.lower() in IMAGE_EXTENSIONS
    )


def audit():
    sources = [
        p for p in ROOT.iterdir()
        if p.is_file()
        and p.suffix.lower() in SOURCE_EXTENSIONS
    ]

    for folder in (
        "pages", "css", "js", "data",
        "assets", "documents"
    ):
        sources.extend(
            p for p in (ROOT / folder).rglob("*")
            if p.is_file()
            and p.suffix.lower() in SOURCE_EXTENSIONS
        )

    contents = [
        html.unescape(
            unquote(p.read_text(encoding="utf-8"))
        ).casefold()
        for p in sources
    ]

    used = []
    unused = []

    for image in get_images(ROOT / "images"):
        if any(
            image.name.casefold() in content
            for content in contents
        ):
            used.append(image)
        else:
            unused.append(image)

    return used, unused


def storage_report(show_images=False):
    used, unused = audit()

    print("\nIMAGE STORAGE REPORT")
    print("=" * 55)

    if show_images:
        for image in used:
            print(f"KEEP: {image.relative_to(ROOT)}")

        for image in unused:
            print(f"REVIEW: {image.relative_to(ROOT)}")

    total = sum(
        p.stat().st_size for p in used + unused
    )

    savings = sum(
        p.stat().st_size for p in unused
    )

    archived = get_images(ARCHIVE)

    print(f"\nTotal images: {len(used) + len(unused)}")
    print(f"Referenced: {len(used)}")
    print(f"Potentially unused: {len(unused)}")
    print(f"Website image size: {size_mb(total)}")
    print(f"Potential savings: {size_mb(savings)}")
    print(f"Archived images: {len(archived)}")
    print(f"Archive location: {ARCHIVE}")

    if total:
        print(f"Potential reduction: {savings / total * 100:.2f}%")


def select_image(images, base):
    if not images:
        print("No images available.")
        return None

    for number, image in enumerate(images, 1):
        print(f"{number}. {image.relative_to(base)}")

    choice = input("Image number (0 cancels): ").strip()

    if choice == "0" or not choice:
        return None

    if not choice.isdigit() or not 1 <= int(choice) <= len(images):
        raise ValueError("Invalid image number.")

    return images[int(choice) - 1]


def confirm(message):
    return input(f"{message} [y/N]: ").strip().lower() == "y"


def apply_changes(changes):
    from manage import apply
    apply(changes)


def optimize_image():
    source = Path(
        input("Original image path: ").strip()
    ).expanduser()

    if not source.is_file():
        raise ValueError("Image file not found.")

    name = input(
        f"Output filename [{source.stem}.webp]: "
    ).strip() or f"{source.stem}.webp"

    if Path(name).name != name or not name.lower().endswith(".webp"):
        raise ValueError("Enter a WebP filename without folders.")

    relative = Path("images") / name
    destination = ROOT / relative

    if destination.exists() or destination.is_symlink():
        raise ValueError("Output image already exists.")

    with Image.open(source) as image:

        if getattr(image, "is_animated", False):
            raise ValueError("Animated images are not supported.")

        image = ImageOps.exif_transpose(image)

        mode = "RGBA" if (
            "A" in image.getbands()
            or "transparency" in image.info
        ) else "RGB"

        image = image.convert(mode)

        image.thumbnail(
            (1600, 1600),
            Image.Resampling.LANCZOS
        )

        output = BytesIO()

        image.save(
            output,
            format="WEBP",
            quality=85,
            method=6
        )

    data = output.getvalue()

    print(f"Original: {size_mb(source.stat().st_size)}")
    print(f"Optimized: {size_mb(len(data))}")
    print(f"Destination: {relative}")

    apply_changes({relative.as_posix(): data})


def archive_unused():
    _, unused = audit()

    print("\nPOTENTIALLY UNUSED IMAGES")
    print("Review carefully before archiving.")

    source = select_image(unused, ROOT)

    if source is None:
        return

    relative = source.relative_to(ROOT)
    destination = ARCHIVE / relative

    if not confirm(f"Archive {relative}?"):
        return

    if not destination.resolve().is_relative_to(ARCHIVE.resolve()):
        raise ValueError("Unsafe archive destination.")

    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    data = source.read_bytes()

    if destination.is_symlink():
        raise ValueError("Unsafe archive file.")

    if destination.exists():
        if destination.read_bytes() != data:
            raise ValueError("Different archive file already exists.")
    else:
        with destination.open("xb") as file:
            file.write(data)

    if checksum(source) != checksum(destination):
        raise RuntimeError("Archive verification failed.")

    print(f"Verified archive copy: {destination}")

    apply_changes({
        relative.as_posix(): None
    })


def list_archive():
    images = get_images(ARCHIVE)

    print("\nARCHIVED IMAGES")
    print("=" * 55)

    for number, image in enumerate(images, 1):
        print(
            f"{number}. {image.relative_to(ARCHIVE)}"
            f" | {size_mb(image.stat().st_size)}"
        )

    print(f"\nTotal archived images: {len(images)}")


def restore_image():
    source = select_image(
        get_images(ARCHIVE),
        ARCHIVE
    )

    if source is None:
        return

    relative = source.relative_to(ARCHIVE)

    if relative.parts[0] != "images":
        raise ValueError("Invalid archive path.")

    destination = ROOT / relative

    if destination.exists() or destination.is_symlink():
        raise ValueError("Destination already exists.")

    apply_changes({
        relative.as_posix(): source.read_bytes()
    })


def main():
    actions = {
        "1": lambda: storage_report(True),
        "2": storage_report,
        "3": optimize_image,
        "4": archive_unused,
        "5": list_archive,
        "6": restore_image
    }

    while True:
        print("\n" + "=" * 55)
        print("BODY OF CHRIST CHURCH | Image Manager")
        print("=" * 55)
        print("1. Audit website images")
        print("2. View image storage statistics")
        print("3. Optimize new images")
        print("4. Archive unused images")
        print("5. List archived images")
        print("6. Restore archived images")
        print("0. Return to main menu")

        try:
            choice = input("Select an option: ").strip()

            if choice == "0":
                return

            if choice not in actions:
                print("Invalid option.")
                continue

            actions[choice]()

        except EOFError:
            return

        except KeyboardInterrupt:
            print("\nCancelled.")

        except Exception as error:
            print(f"ERROR: {error}")


if __name__ == "__main__":
    main()
