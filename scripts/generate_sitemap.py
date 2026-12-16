from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent

BASE_URL = "https://aluleam.github.io/BodyChristChurch/"

EXCLUDED = {
    "404.html",
    "thank-you.html"
}

NAMESPACE = "http://www.sitemaps.org/schemas/sitemap/0.9"

ET.register_namespace("", NAMESPACE)

files = [
    ROOT / "index.html",
    *sorted((ROOT / "pages").glob("*.html"))
]

urlset = ET.Element(f"{{{NAMESPACE}}}urlset")

count = 0

for file in files:

    if file.name in EXCLUDED:
        continue

    relative_path = file.relative_to(ROOT).as_posix()

    if file.name == "index.html":
        location = BASE_URL
    else:
        location = BASE_URL + relative_path

    url = ET.SubElement(urlset, f"{{{NAMESPACE}}}url")

    ET.SubElement(
        url,
        f"{{{NAMESPACE}}}loc"
    ).text = location

    count += 1

    print(f"ADDED: {location}")

tree = ET.ElementTree(urlset)

ET.indent(tree, space="    ")

tree.write(
    ROOT / "sitemap.xml",
    encoding="utf-8",
    xml_declaration=True
)

print(f"\nSitemap generated successfully.")
print(f"Total public URLs: {count}")
