import json
import re
import html
from pathlib import Path

root = Path(__file__).resolve().parents[1]

entries = {
    "page_title": [
        "Body of Christ Church | Sioux Falls, SD",
        "Body of Christ Church | Sioux Falls, Dakota du Sud",
        "Body of Christ Church | Sioux Falls, South Dakota"
    ],
    "welcome": [
        "Welcome to Body of Christ Church",
        "Bienvenue à Body of Christ Church",
        "Karibu katika Body of Christ Church"
    ],
    "description": [
        "A place to worship, a family to belong to, and a community growing together in Christ.",
        "Un lieu de culte, une famille qui vous accueille et une communauté qui grandit ensemble en Christ.",
        "Mahali pa kuabudu, familia inayokukaribisha, na jumuiya inayokua pamoja katika Kristo."
    ],
    "sunday_title": [
        "Join Us This Sunday",
        "Rejoignez-nous ce dimanche",
        "Jiunge Nasi Jumapili Hii"
    ],
    "service_time": [
        "Every Sunday | 1:00 PM – 4:00 PM Central Time",
        "Chaque dimanche | 13 h – 16 h, heure du Centre",
        "Kila Jumapili | Saa 7–10 mchana, kwa saa za eneo la Kati la Marekani"
    ],
    "everyone_welcome": [
        "Everyone is welcome.",
        "Tout le monde est le bienvenu.",
        "Wote mnakaribishwa."
    ],
    "who_we_are": [
        "Who We Are",
        "Qui sommes-nous",
        "Sisi ni Nani"
    ],
    "about_title": [
        "One Body. One Faith. One Family.",
        "Un seul corps. Une seule foi. Une seule famille.",
        "Mwili Mmoja. Imani Moja. Familia Moja."
    ],
    "history": [
        "Body of Christ Church was founded in 2011 by Senior Pastor Mikumba Alimasi and other church leaders.",
        "Body of Christ Church a été fondée en 2011 par le pasteur principal Mikumba Alimasi et d'autres responsables de l'église.",
        "Body of Christ Church lilianzishwa mwaka 2011 na Mchungaji Mkuu Mikumba Alimasi pamoja na viongozi wengine wa kanisa."
    ],
    "growth": [
        "What began with just two members has grown into a community of believers committed to sharing the Gospel of Jesus Christ.",
        "Ce qui a commencé avec seulement deux membres est devenu une communauté de croyants engagés à partager l'Évangile de Jésus-Christ.",
        "Kanisa lililoanza na washiriki wawili tu limekua na kuwa jumuiya ya waumini waliojitolea kueneza Injili ya Yesu Kristo."
    ],
    "mission": [
        "Our mission is to help people develop a deeper relationship with God, grow in faith and serve others with love and compassion.",
        "Notre mission est d'aider chacun à approfondir sa relation avec Dieu, à grandir dans la foi et à servir les autres avec amour et compassion.",
        "Dhamira yetu ni kuwasaidia watu kujenga uhusiano wa karibu zaidi na Mungu, kukua katika imani na kuwatumikia wengine kwa upendo na huruma."
    ],
    "learn_more": [
        "Learn More About Us",
        "En savoir plus sur nous",
        "Fahamu Zaidi Kutuhusu"
    ],
    "special_event": [
        "Upcoming Special Event",
        "Prochain événement spécial",
        "Tukio Maalum Lijalo"
    ],
    "view_calendar": [
        "View Events Calendar",
        "Voir le calendrier des événements",
        "Tazama Kalenda ya Matukio"
    ],
    "fellowship_image": [
        "Church fellowship",
        "Communion fraternelle de l'église",
        "Ushirika wa kanisa"
    ],
    "congregation_image": [
        "Body of Christ Church congregation",
        "Assemblée de Body of Christ Church",
        "Kusanyiko la Body of Christ Church"
    ]
}

catalogs = {}

for index, lang in enumerate(["en", "fr", "sw"]):

    file = root / f"data/translations/{lang}.json"

    data = json.loads(
        file.read_text(encoding="utf-8")
    )

    data.setdefault("home", {})

    data["home"].update({
        key: values[index]
        for key, values in entries.items()
    })

    catalogs[lang] = data

    file.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=4
        ) + "\n",
        encoding="utf-8"
    )

    print(f"UPDATED: {file.name}")


def normalize(text):
    return " ".join(html.unescape(text).split())


def build_lookup(sections):

    lookup = {}

    for section in sections:

        for key, value in catalogs["en"].get(section, {}).items():

            if isinstance(value, str):
                lookup[normalize(value)] = f"{section}.{key}"

    return lookup


def mark_text(content, lookup):

    pattern = re.compile(
        r'<(?P<tag>title|h[1-6]|p|a|li|span)\b'
        r'(?P<attrs>[^>]*)>'
        r'(?P<text>[^<>]+)'
        r'</(?P=tag)>',
        re.DOTALL
    )

    def replace(match):

        attrs = match["attrs"]

        if "data-i18n=" in attrs:
            return match.group()

        key = lookup.get(normalize(match["text"]))

        if not key:
            return match.group()

        return (
            f'<{match["tag"]}{attrs} '
            f'data-i18n="{key}">'
            f'{match["text"]}</{match["tag"]}>'
        )

    return pattern.sub(replace, content)


def mark_attribute(content, attribute, label, key):

    pattern = (
        r'(<[a-zA-Z][^<>]*?\s'
        + re.escape(attribute)
        + r'="'
        + re.escape(label)
        + r'")([^<>]*>)'
    )

    def replace(match):

        marker = f"data-i18n-{attribute}"

        if marker in match.group():
            return match.group()

        return (
            match[1]
            + f' {marker}="{key}"'
            + match[2]
        )

    return re.sub(pattern, replace, content)


pages = [
    root / "index.html",
    root / "404.html",
    *sorted((root / "pages").glob("*.html"))
]

for page in pages:

    content = page.read_text(encoding="utf-8")
    original = content

    # Shared accessibility text.
    content = mark_text(
        content,
        {
            "Skip to main content": "common.skip_content"
        }
    )

    # Shared footer translations.
    content = re.sub(
        r'<footer\b[^>]*>.*?</footer>',
        lambda match: mark_text(
            match.group(),
            build_lookup(["footer"])
        ),
        content,
        flags=re.DOTALL
    )

    # Shared accessibility attributes.
    for attribute, label, key in [
        ("alt", "Body of Christ Church Logo",
         "common.church_logo"),
        ("aria-label", "Main navigation",
         "common.main_navigation"),
        ("aria-label", "Footer navigation",
         "common.footer_navigation"),
        ("aria-label", "Website language",
         "common.website_language")
    ]:

        content = mark_attribute(
            content, attribute, label, key
        )

    # Homepage-specific translations.
    if page.name == "index.html":

        content = mark_text(
            content,
            build_lookup(["nav", "home"])
        )

        for key in [
            "community_image",
            "fellowship_image",
            "congregation_image"
        ]:

            label = catalogs["en"]["home"][key]

            content = mark_attribute(
                content,
                "alt",
                label,
                f"home.{key}"
            )

    if content != original:

        page.write_text(
            content,
            encoding="utf-8"
        )

        print(f"UPDATED: {page.relative_to(root)}")

print("\nHomepage and shared footer translations installed.")
