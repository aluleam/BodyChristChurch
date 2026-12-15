import json
import re
import html
from pathlib import Path

root = Path(__file__).resolve().parents[1]
directory = root / "data/translations"
page = root / "pages/aboutus.html"

entries = {
    "page_title": [
        "About Us | Body of Christ Church",
        "À propos | Body of Christ Church",
        "Kuhusu Sisi | Body of Christ Church"
    ],

    "subtitle": [
        "Get to Know Us",
        "Apprenez à nous connaître",
        "Tufahamu Zaidi"
    ],

    "title": [
        "About Our Church",
        "À propos de notre église",
        "Kuhusu Kanisa Letu"
    ],

    "description": [
        "Discover our story, meet our leaders and learn what brings our church family together.",
        "Découvrez notre histoire, rencontrez nos responsables et découvrez ce qui unit notre famille ecclésiale.",
        "Fahamu historia yetu, kutana na viongozi wetu na ujifunze kinachounganisha familia yetu ya kanisa."
    ],

    "community": [
        "Body of Christ Church is a Christian community located in Sioux Falls, South Dakota.",
        "Body of Christ Church est une communauté chrétienne située à Sioux Falls, dans le Dakota du Sud.",
        "Body of Christ Church ni jumuiya ya Kikristo iliyopo Sioux Falls, South Dakota."
    ],

    "family": [
        "We are a family of believers united by our faith in Jesus Christ and our commitment to sharing His love with those around us.",
        "Nous sommes une famille de croyants unis par notre foi en Jésus-Christ et notre engagement à partager son amour avec ceux qui nous entourent.",
        "Sisi ni familia ya waumini tuliounganishwa na imani yetu katika Yesu Kristo na kujitolea kwetu kushiriki upendo wake na watu wanaotuzunguka."
    ],

    "welcome": [
        "We welcome individuals and families from all backgrounds to worship, grow spiritually and build meaningful relationships together.",
        "Nous accueillons les personnes et les familles de tous horizons pour adorer Dieu, grandir spirituellement et construire ensemble des relations profondes.",
        "Tunakaribisha watu binafsi na familia kutoka katika mazingira mbalimbali ili kumwabudu Mungu, kukua kiroho na kujenga mahusiano yenye maana pamoja."
    ],

    "discover_story": [
        "Discover Our Story",
        "Découvrez notre histoire",
        "Fahamu Historia Yetu"
    ],

    "meet_leaders": [
        "Meet Our Leaders",
        "Rencontrez nos responsables",
        "Kutana na Viongozi Wetu"
    ],

    "journey": [
        "Our Journey",
        "Notre parcours",
        "Safari Yetu"
    ],

    "humble_beginnings": [
        "From Humble Beginnings",
        "Des débuts modestes",
        "Kutoka Mwanzo Mdogo"
    ],

    "history_start": [
        "Body of Christ Church was founded in",
        "Body of Christ Church a été fondée en",
        "Body of Christ Church lilianzishwa mwaka"
    ],

    "history_pastor": [
        "by Senior Pastor",
        "par le pasteur principal",
        "na Mchungaji Mkuu"
    ],

    "history_end": [
        ", alongside other church leaders.",
        ", avec d'autres responsables de l'église.",
        ", pamoja na viongozi wengine wa kanisa."
    ],

    "history_growth": [
        "What began with just two members has grown into a congregation of more than 250 members.",
        "Ce qui a commencé avec seulement deux membres est devenu une assemblée de plus de 250 membres.",
        "Kanisa lililoanza na washiriki wawili tu limekua na kuwa kusanyiko lenye zaidi ya washiriki 250."
    ],

    "history_commitment": [
        "Throughout the years, our church has remained committed to sharing the Gospel, strengthening families and helping individuals develop a deeper relationship with Jesus Christ.",
        "Au fil des années, notre église est restée engagée à partager l'Évangile, à fortifier les familles et à aider chacun à approfondir sa relation avec Jésus-Christ.",
        "Kwa miaka mingi, kanisa letu limeendelea kujitolea kueneza Injili, kuimarisha familia na kuwasaidia watu kujenga uhusiano wa karibu zaidi na Yesu Kristo."
    ],

    "history_today": [
        "Today, we continue to welcome people from all walks of life into a community where they can find fellowship, encouragement and spiritual growth.",
        "Aujourd'hui, nous continuons à accueillir des personnes de tous horizons dans une communauté où elles peuvent trouver la communion fraternelle, l'encouragement et la croissance spirituelle.",
        "Leo, tunaendelea kuwakaribisha watu kutoka nyanja mbalimbali za maisha katika jumuiya ambako wanaweza kupata ushirika, faraja na ukuaji wa kiroho."
    ],

    "founded": [
        "Founded",
        "Année de fondation",
        "Mwaka wa Kuanzishwa"
    ],

    "original_members": [
        "Original Members",
        "Membres fondateurs",
        "Washiriki wa Kwanza"
    ],

    "church_members": [
        "Church Members",
        "Membres de l'église",
        "Washiriki wa Kanisa"
    ],

    "purpose": [
        "Our Purpose",
        "Notre raison d'être",
        "Kusudi Letu"
    ],

    "guides_us": [
        "What Guides Us",
        "Ce qui nous guide",
        "Kinachotuongoza"
    ],

    "mission_title": [
        "Our Mission",
        "Notre mission",
        "Dhamira Yetu"
    ],

    "mission_description": [
        "To spread the Gospel of Jesus Christ, encourage spiritual growth and serve our community with love, compassion and humility.",
        "Propager l'Évangile de Jésus-Christ, encourager la croissance spirituelle et servir notre communauté avec amour, compassion et humilité.",
        "Kueneza Injili ya Yesu Kristo, kuhimiza ukuaji wa kiroho na kuitumikia jamii yetu kwa upendo, huruma na unyenyekevu."
    ],

    "vision_title": [
        "Our Vision",
        "Notre vision",
        "Maono Yetu"
    ],

    "vision_description": [
        "To build a united community of believers who grow in faith, strengthen one another and reflect the love of Christ in everyday life.",
        "Construire une communauté unie de croyants qui grandissent dans la foi, se fortifient mutuellement et reflètent l'amour du Christ dans leur vie quotidienne.",
        "Kujenga jumuiya yenye umoja ya waumini wanaokua katika imani, wanaoimarishana na kuonyesha upendo wa Kristo katika maisha ya kila siku."
    ],

    "values_title": [
        "Our Values",
        "Nos valeurs",
        "Maadili Yetu"
    ],

    "faith": [
        "Faith in Jesus Christ",
        "Foi en Jésus-Christ",
        "Imani katika Yesu Kristo"
    ],

    "love": [
        "Love and compassion",
        "Amour et compassion",
        "Upendo na huruma"
    ],

    "prayer": [
        "Prayer and worship",
        "Prière et adoration",
        "Maombi na ibada"
    ],

    "unity": [
        "Unity and fellowship",
        "Unité et communion fraternelle",
        "Umoja na ushirika"
    ],

    "spiritual_growth": [
        "Spiritual growth",
        "Croissance spirituelle",
        "Ukuaji wa kiroho"
    ],

    "service": [
        "Service to others",
        "Service aux autres",
        "Kuwatumikia wengine"
    ],

    "scripture": [
        "“For as we have many members in one body, and all members have not the same office: So we, being many, are one body in Christ, and every one members one of another.”",
        "« Car, comme nous avons plusieurs membres dans un seul corps, et que tous les membres n'ont pas la même fonction, ainsi, nous qui sommes plusieurs, nous formons un seul corps en Christ, et nous sommes tous membres les uns des autres. »",
        "“Kwa maana kama vile tuna viungo vingi katika mwili mmoja, na viungo vyote havina kazi moja, vivyo hivyo sisi tulio wengi tu mwili mmoja katika Kristo, na kila mmoja ni kiungo cha mwenzake.”"
    ],

    "scripture_reference": [
        "Romans 12:4–5 (KJV)",
        "Romains 12:4–5 (traduction)",
        "Warumi 12:4–5 (tafsiri)"
    ],

    "breadcrumb": [
        "Breadcrumb",
        "Fil d'Ariane",
        "Njia ya Urambazaji"
    ]
}

# Load existing translation files.

languages = ["en", "fr", "sw"]
catalogs = {}

for index, language in enumerate(languages):
    file = directory / f"{language}.json"

    data = json.loads(
        file.read_text(encoding="utf-8")
    )

    data.setdefault("about", {})

    data["about"].update({
        key: values[index]
        for key, values in entries.items()
    })

    catalogs[language] = data


# Read the current About Us page.

content = page.read_text(encoding="utf-8")


def normalize(text):
    return " ".join(html.unescape(text).split())


# Reuse existing translations where possible.

lookup = {}

for section in ["nav", "home", "common", "footer"]:
    for key, value in catalogs["en"].get(section, {}).items():
        if isinstance(value, str):
            lookup[normalize(value)] = f"{section}.{key}"

for key, values in entries.items():
    lookup[normalize(values[0])] = f"about.{key}"


# Preserve the bold year and pastor name.

history_pattern = (
    r'Body of Christ Church was founded in\s*'
    r'<strong>2011</strong>\s*by Senior Pastor\s*'
    r'<strong>Mikumba Alimasi</strong>,\s*'
    r'alongside other church leaders\.'
)

history_replacement = (
    '<span data-i18n="about.history_start">'
    'Body of Christ Church was founded in</span> '
    '<strong>2011</strong> '
    '<span data-i18n="about.history_pastor">'
    'by Senior Pastor</span> '
    '<strong>Mikumba Alimasi</strong>'
    '<span data-i18n="about.history_end">'
    ', alongside other church leaders.</span>'
)

content = re.sub(
    history_pattern,
    history_replacement,
    content
)


# Translate leaf elements without removing nested markup.

pattern = re.compile(
    r'<(?P<tag>title|h[1-6]|p|a|li|dt|cite|span)\b'
    r'(?P<attrs>[^>]*)>'
    r'(?P<text>[^<>]+)'
    r'</(?P=tag)>',
    re.DOTALL
)

unmatched = set()
count = 0


def mark_text(match):
    global count

    attrs = match["attrs"]
    original = match["text"]
    label = normalize(original)

    if "data-i18n=" in attrs:
        return match.group()

    key = lookup.get(label)

    if not key:
        if (
            label
            and not label.replace("+", "").isdigit()
            and label not in [
                "Body of Christ Church",
                "YouTube",
                "English",
                "Français",
                "Kiswahili",
                "▾"
            ]
        ):
            unmatched.add(label)

        return match.group()

    count += 1

    return (
        f'<{match["tag"]}{attrs} '
        f'data-i18n="{key}">'
        f'{original}</{match["tag"]}>'
    )


content = pattern.sub(mark_text, content)


# Translate accessibility labels and image descriptions.

for attribute, label, key in [
    ("aria-label", "Breadcrumb", "about.breadcrumb"),
    ("aria-label", "Main navigation", "common.main_navigation"),
    ("aria-label", "Footer navigation", "common.footer_navigation"),
    ("aria-label", "Website language", "common.website_language"),
    ("alt", "Body of Christ Church Logo", "common.church_logo"),
    ("alt", "Body of Christ Church community", "home.community_image")
]:
    marker = f"data-i18n-{attribute}"

    pattern = (
        r'(<[a-zA-Z][^<>]*?\s'
        + re.escape(attribute)
        + r'="'
        + re.escape(label)
        + r'")([^<>]*>)'
    )

    def mark_attribute(match):
        if marker in match.group():
            return match.group()

        return (
            match[1]
            + f' {marker}="{key}"'
            + match[2]
        )

    content = re.sub(
        pattern,
        mark_attribute,
        content
    )


# Save the updated translations.

for language, data in catalogs.items():
    file = directory / f"{language}.json"

    file.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=4
        ) + "\n",
        encoding="utf-8"
    )

    print(f"UPDATED: {file.name}")


page.write_text(
    content,
    encoding="utf-8"
)

print(f"\nAbout Us translation attributes added: {count}")

if unmatched:
    print("\nRemaining text requiring review:")

    for text in sorted(unmatched):
        print(f"  - {text}")
else:
    print("All detected text has been mapped.")

print("\nAbout Us translation setup complete.")
