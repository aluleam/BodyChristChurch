import os

os.environ["ARGOS_CHUNK_TYPE"] = "MINISBD"

from argostranslate import translate

LANGUAGES = {
    "en": "English",
    "fr": "French",
    "sw": "Swahili"
}



CHURCH_NAMES = {
    "en": "Body of Christ Church",
    "fr": "Église du Corps du Christ",
    "sw": "Kanisa Mwili wa Kristo"
}



APPROVED_PHRASES = [
    {
        "en": "Welcome to Body of Christ Church.",
        "fr": "Bienvenue à l'Église du Corps du Christ.",
        "sw": "Karibu katika Kanisa Mwili wa Kristo."
    },
    {
        "en": "God bless you.",
        "fr": "Que Dieu vous bénisse.",
        "sw": "Mungu akubariki."
    },
    {
        "en": "Join us every Sunday.",
        "fr": "Rejoignez-nous chaque dimanche.",
        "sw": "Jiunge nasi kila Jumapili."
    },
    {
        "en": "Worship, prayer and fellowship.",
        "fr": "Culte, prière et communion fraternelle.",
        "sw": "Ibada, maombi na ushirika."
    }
]

def translate_text(text, source, target):
    for phrase in APPROVED_PHRASES:
        if text.strip().casefold() == phrase[source].casefold():
            return phrase[target]

    if source == target:
        return text

    source_name = CHURCH_NAMES[source]
    target_name = CHURCH_NAMES[target]

    if source_name not in text:
        return translate.translate(text, source, target)

    parts = text.split(source_name)
    translated_parts = []

    for part in parts:
        if part.strip():
            leading = part[:len(part) - len(part.lstrip())]
            trailing = part[len(part.rstrip()):]

            result = translate.translate(
                part.strip(), source, target
            )

            translated_parts.append(
                leading + result + trailing
            )
        else:
            translated_parts.append(part)

    return target_name.join(translated_parts)


def main():
    while True:
        print("\n" + "=" * 55)
        print("BODY OF CHRIST CHURCH | Local Translator")
        print("=" * 55)

        for code, name in LANGUAGES.items():
            print(f"{code} - {name}")

        print("0  - Exit")

        source = input("\nSource language: ").strip().lower()

        if source == "0":
            break

        if source not in LANGUAGES:
            print("Invalid language.")
            continue

        text = input("Enter text: ").strip()

        if not text:
            print("Please enter some text.")
            continue

        print("\nTRANSLATION RESULTS")
        print("-" * 55)

        for target, name in LANGUAGES.items():
            try:
                result = translate_text(text, source, target)

                print(f"\n{name}:")
                print(result)

            except Exception as error:
                print(f"\n{name}: Translation failed: {error}")


if __name__ == "__main__":
    main()
