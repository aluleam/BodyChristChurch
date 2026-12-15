
import json
from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
from urllib.parse import urlsplit, unquote


ROOT = Path(__file__).resolve().parent.parent

HTML_FILES = [
    ROOT / "index.html",
    ROOT / "404.html",
    *sorted((ROOT / "pages").glob("*.html"))
]

errors = []
warnings = []
parsed_files = {}


class WebsiteParser(HTMLParser):

    def __init__(self):
        super().__init__()

        self.ids = []
        self.references = []
        self.issues = []
        self.has_title = False
        self.title_text = ""
        self.inside_title = False

    def handle_starttag(self, tag, attrs):

        attrs = dict(attrs)
        line = self.getpos()[0]

        if "id" in attrs:
            self.ids.append(attrs["id"])

        if tag == "title":
            self.has_title = True
            self.inside_title = True

        if tag == "img" and "alt" not in attrs:
            self.issues.append(
                (line, "Image missing alt attribute")
            )

        for attribute in ("href", "src"):

            value = attrs.get(attribute)

            if value:
                self.references.append(
                    (line, tag, attribute, value)
                )

    def handle_endtag(self, tag):

        if tag == "title":
            self.inside_title = False

    def handle_data(self, data):

        if self.inside_title:
            self.title_text += data


def parse_html(file):

    parser = WebsiteParser()

    parser.feed(
        file.read_text(encoding="utf-8")
    )

    parser.close()

    return parser


def add_error(file, message):

    errors.append(
        f"{file.relative_to(ROOT)}: {message}"
    )


def add_warning(file, message):

    warnings.append(
        f"{file.relative_to(ROOT)}: {message}"
    )


def check_html():

    print("\nCHECKING HTML FILES")
    print("-" * 60)

    for file in HTML_FILES:

        if not file.is_file():
            add_error(file, "HTML file missing")
            continue

        parser = parse_html(file)

        parsed_files[file.resolve()] = parser

        if not parser.has_title or not parser.title_text.strip():
            add_error(file, "Missing page title")

        duplicates = Counter(parser.ids)

        for element_id, count in duplicates.items():

            if count > 1:
                add_error(
                    file,
                    f"Duplicate ID '{element_id}' ({count} times)"
                )

        for line, message in parser.issues:

            add_warning(
                file,
                f"Line {line}: {message}"
            )

        print(f"SCANNED: {file.relative_to(ROOT)}")


def check_links():

    print("\nCHECKING INTERNAL LINKS")
    print("-" * 60)

    checked = 0

    for file, parser in list(parsed_files.items()):

        for line, tag, attribute, value in parser.references:

            url = urlsplit(value)

            # Skip external URLs, emails and telephone links.
            if url.scheme or url.netloc:
                continue

            path = unquote(url.path)

            if path.startswith("/"):

                prefix = "/BodyChristChurch/"

                if path.startswith(prefix):
                    path = path[len(prefix):]
                else:
                    path = path.lstrip("/")

                target = ROOT / path

            elif path:
                target = file.parent / path

            else:
                target = file

            target = target.resolve()

            if target.is_dir():
                target = target / "index.html"

            checked += 1

            if not target.exists():

                add_error(
                    file,
                    f"Line {line}: Missing target '{value}'"
                )

                continue

            # Check section references such as aboutus.html#history.
            if url.fragment and target.suffix.lower() == ".html":

                fragment = unquote(url.fragment)

                if fragment.startswith(":~:text="):
                    continue

                if target not in parsed_files:
                    parsed_files[target] = parse_html(target)

                target_parser = parsed_files[target]

                if fragment not in target_parser.ids:

                    add_error(
                        file,
                        f"Line {line}: Missing section '{value}'"
                    )

    print(f"Internal references checked: {checked}")


def check_json():

    print("\nCHECKING JSON FILES")
    print("-" * 60)

    for file in sorted((ROOT / "data").glob("*.json")):

        try:

            with file.open(encoding="utf-8") as f:
                json.load(f)

            print(f"VALID: {file.relative_to(ROOT)}")

        except (json.JSONDecodeError, UnicodeError) as e:

            add_error(
                file,
                f"Invalid JSON: {e}"
            )


def display_results():

    print("\n" + "=" * 60)
    print("WEBSITE TEST RESULTS")
    print("=" * 60)

    print(f"HTML pages scanned: {len(HTML_FILES)}")
    print(f"Errors: {len(errors)}")
    print(f"Warnings: {len(warnings)}")

    if errors:

        print("\nERRORS")
        print("-" * 60)

        for number, error in enumerate(errors, 1):
            print(f"{number}. {error}")

    if warnings:

        print("\nWARNINGS")
        print("-" * 60)

        for number, warning in enumerate(warnings, 1):
            print(f"{number}. {warning}")

    print("\n" + "=" * 60)

    if errors:
        print("FAILED: Website requires corrections.")
    elif warnings:
        print("PASSED WITH WARNINGS.")
    else:
        print("PASSED: No issues detected.")

    print("=" * 60)


def main():

    check_html()
    check_links()
    check_json()
    display_results()

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())