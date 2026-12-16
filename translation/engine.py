import os
import sys
import json
import re
from pathlib import Path
from contextlib import redirect_stdout

os.environ["ARGOS_CHUNK_TYPE"] = "MINISBD"

ROOT = Path(__file__).resolve().parent

with (ROOT / "terminology.json").open(
    encoding="utf-8"
) as file:
    CONFIG = json.load(file)

LANGUAGES = CONFIG["languages"]


def machine_translate(text, source, target):
    from argostranslate import translate

    return translate.translate(text, source, target)


def translate_text(text, source, target):

    if source not in LANGUAGES:
        raise ValueError(f"Unsupported source: {source}")

    if target not in LANGUAGES:
        raise ValueError(f"Unsupported target: {target}")

    if source == target or not text.strip():
        return text

    # Check approved phrases first
    for phrase in CONFIG["phrases"]:
        if text.strip().casefold() == phrase[source].casefold():
            return phrase[target]

    # Protect configured terminology
    terms = {
        term[source]: term[target]
        for term in CONFIG["terms"]
    }

    pattern = re.compile(
        "|".join(
            re.escape(term)
            for term in sorted(
                terms, key=len, reverse=True
            )
        )
    )

    if not pattern.search(text):
        return machine_translate(text, source, target)

    parts = []
    position = 0

    def translate_part(part):
        if not any(char.isalnum() for char in part):
            return part

        leading = part[:len(part) - len(part.lstrip())]
        trailing = part[len(part.rstrip()):]

        result = machine_translate(
            part.strip(), source, target
        )

        return leading + result + trailing

    for match in pattern.finditer(text):
        parts.append(
            translate_part(text[position:match.start()])
        )

        parts.append(terms[match.group()])
        position = match.end()

    parts.append(translate_part(text[position:]))

    return "".join(parts)


def translate_all(text, source):
    return {
        target: translate_text(text, source, target)
        for target in LANGUAGES
    }


def main():
    try:
        request = json.load(sys.stdin)

        # Keep diagnostic output separate from JSON.
        with redirect_stdout(sys.stderr):
            results = translate_all(
                request["text"],
                request["source"]
            )

        print(json.dumps(
            {"success": True, "translations": results},
            ensure_ascii=False
        ))

    except Exception as error:
        print(json.dumps(
            {"success": False, "error": str(error)},
            ensure_ascii=False
        ))

        sys.exit(1)


if __name__ == "__main__":
    main()
