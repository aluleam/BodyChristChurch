import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from manage import language_fields


def main():
    result = language_fields(("title", "description"))

    print("\nFINAL APPROVED CONTENT")
    print("=" * 55)

    for lang, fields in result.items():
        print(f"\n{lang.upper()}")

        for field, value in fields.items():
            print(f"{field}: {value}")

    print("\nSUCCESS: Translation workflow completed.")


if __name__ == "__main__":
    main()
