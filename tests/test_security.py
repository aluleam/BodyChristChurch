from pathlib import Path
from html.parser import HTMLParser
import re
import subprocess

errors = []
warnings = []

pages = [
    Path("index.html"),
    Path("404.html"),
    *sorted(Path("pages").glob("*.html"))
]

scripts = sorted(Path("js").glob("*.js"))

secret_patterns = {
    "Google API key": r"AIza[0-9A-Za-z_-]{35}",
    "GitHub token": r"gh[pousr]_[A-Za-z0-9]{30,}",
    "AWS access key": r"AKIA[0-9A-Z]{16}",
    "Private key": r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----",
}

class SecurityParser(HTMLParser):

    def __init__(self, path):
        super().__init__()
        self.path = path

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        line = self.getpos()[0]
        location = f"{self.path}:{line}"

        for attribute in ("href", "src", "action"):
            value = attrs.get(attribute) or ""

            if value.lower().startswith("http://"):
                errors.append(
                    f"{location}: Insecure HTTP {attribute}"
                )

            if value.strip().lower().startswith("javascript:"):
                warnings.append(
                    f"{location}: JavaScript URL"
                )

        if tag == "a" and attrs.get("target") == "_blank":
            rel = (attrs.get("rel") or "").split()

            if "noopener" not in rel:
                warnings.append(
                    f"{location}: Missing explicit noopener"
                )

        if tag == "form":
            action = attrs.get("action") or ""
            method = (attrs.get("method") or "get").lower()

            if action.startswith("//"):
                warnings.append(
                    f"{location}: Protocol-relative form action"
                )

            if (
                method != "post"
                and method != "dialog"
                and not (
                    attrs.get("role") == "search"
                    and method == "get"
                    and not action
                )
            ):
                warnings.append(
                    f"{location}: Form does not explicitly use POST"
                )

print("CHECKING HTML SECURITY")
print("-" * 60)

for page in pages:
    parser = SecurityParser(page)
    parser.feed(page.read_text())
    print(f"SCANNED: {page}")

print("\nCHECKING JAVASCRIPT SECURITY")
print("-" * 60)

for script in scripts:
    content = script.read_text()

    for pattern in [
        r"\beval\s*\(",
        r"\bnew\s+Function\s*\(",
        r"\bdocument\.write\s*\(",
        r"\.innerHTML\s*=",
        r"\.outerHTML\s*=",
        r"\.insertAdjacentHTML\s*\("
    ]:
        for match in re.finditer(pattern, content):
            line = content.count("\n", 0, match.start()) + 1

            warnings.append(
                f"{script}:{line}: Review {match.group()}"
            )

    print(f"SCANNED: {script}")

print("\nCHECKING EXPOSED SECRETS")
print("-" * 60)

source_files = (
    pages
    + scripts
    + list(Path("css").glob("*.css"))
    + list(Path("data").rglob("*.json"))
    + list(Path("scripts").rglob("*.py"))
    + list(Path(".github/workflows").glob("*.yml"))
    + list(Path(".github/workflows").glob("*.yaml"))
)

for path in source_files:
    content = path.read_text()

    for name, pattern in secret_patterns.items():
        for match in re.finditer(pattern, content):
            line = content.count("\n", 0, match.start()) + 1

            errors.append(
                f"{path}:{line}: Possible exposed {name}"
            )

print(f"Source files scanned: {len(source_files)}")

print("\nCHECKING TRACKED FILES")
print("-" * 60)

tracked = subprocess.check_output(
    ["git", "ls-files", "-z"],
    text=True
).split("\0")

excluded_dirs = {
    "node_modules",
    ".venv",
    "__pycache__",
    "performance-reports",
    "playwright-report",
    "test-results",
}

for filename in tracked:
    if not filename:
        continue

    path = Path(filename)

    if (
        path.name == ".env"
        or path.name.startswith(".env.")
        or path.suffix.lower() in {".pem", ".key", ".p12"}
        or excluded_dirs.intersection(path.parts)
    ):
        errors.append(
            f"Potentially sensitive or generated tracked file: {path}"
        )

print("\nSECURITY TEST RESULTS")
print("=" * 60)

for error in errors:
    print(f"ERROR: {error}")

for warning in warnings:
    print(f"REVIEW: {warning}")

print(f"\nHTML pages scanned: {len(pages)}")
print(f"JavaScript files scanned: {len(scripts)}")
print(f"Errors: {len(errors)}")
print(f"Warnings requiring review: {len(warnings)}")

if errors:
    raise SystemExit(1)

print("\nPASSED: No blocking issues detected by this scanner.")
