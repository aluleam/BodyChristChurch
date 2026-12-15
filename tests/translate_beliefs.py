import json
import re
import html
from pathlib import Path

root = Path(__file__).resolve().parents[1]
page = root / "pages/beliefs.html"

# English | French | Swahili

rows = """
Our Beliefs | Body of Christ Church~Nos croyances | Body of Christ Church~Imani Yetu | Body of Christ Church
Rooted in Scripture~Enracinés dans les Écritures~Tumejikita katika Maandiko
Our Beliefs and Faith~Nos croyances et notre foi~Imani na Mafundisho Yetu
Discover the biblical foundations of Christian faith and the importance of following Jesus Christ.~Découvrez les fondements bibliques de la foi chrétienne et l'importance de suivre Jésus-Christ.~Fahamu misingi ya kibiblia ya imani ya Kikristo na umuhimu wa kumfuata Yesu Kristo.
Explore Our Beliefs~Découvrez nos croyances~Fahamu Imani Yetu
Meet Our Leadership~Rencontrez nos responsables~Kutana na Viongozi Wetu
The Foundation of Our Faith~Le fondement de notre foi~Msingi wa Imani Yetu
Centered on Jesus Christ~Centrés sur Jésus-Christ~Yesu Kristo Ndiye Kitovu
Christian faith is centered on Jesus Christ, grounded in Scripture and expressed through worship, prayer, fellowship and service.~La foi chrétienne est centrée sur Jésus-Christ, fondée sur les Écritures et exprimée par l'adoration, la prière, la communion fraternelle et le service.~Imani ya Kikristo inamtegemea Yesu Kristo, imejengwa juu ya Maandiko na inaonyeshwa kupitia ibada, maombi, ushirika na huduma.
“For other foundation can no man lay than that is laid, which is Jesus Christ.”~« Car personne ne peut poser un autre fondement que celui qui a été posé, savoir Jésus-Christ. »~“Kwa maana hakuna mtu awezaye kuweka msingi mwingine isipokuwa ule uliowekwa, ambao ni Yesu Kristo.”
1 Corinthians 3:11 (KJV)~1 Corinthiens 3:11 (traduction)~1 Wakorintho 3:11 (tafsiri)
Biblical Truth~Vérité biblique~Ukweli wa Biblia
Foundations of Christian Faith~Fondements de la foi chrétienne~Misingi ya Imani ya Kikristo
The Holy Bible~La Sainte Bible~Biblia Takatifu
Scripture is foundational to Christian teaching, spiritual growth and faithful living.~Les Écritures constituent le fondement de l'enseignement chrétien, de la croissance spirituelle et d'une vie fidèle.~Maandiko ni msingi wa mafundisho ya Kikristo, ukuaji wa kiroho na maisha ya uaminifu.
2 Timothy 3:16-17~2 Timothée 3:16-17~2 Timotheo 3:16-17
God~Dieu~Mungu
We acknowledge God as the Creator and sustainer of all things, worthy of worship, honor and praise.~Nous reconnaissons Dieu comme le Créateur qui soutient toutes choses, digne d'adoration, d'honneur et de louange.~Tunamtambua Mungu kama Muumba na Mtunzaji wa vitu vyote, anayestahili ibada, heshima na sifa.
Genesis 1:1~Genèse 1:1~Mwanzo 1:1
Jesus Christ~Jésus-Christ~Yesu Kristo
Jesus Christ is the Son of God, who died for our sins and rose from the dead.~Jésus-Christ est le Fils de Dieu, qui est mort pour nos péchés et est ressuscité des morts.~Yesu Kristo ni Mwana wa Mungu, aliyekufa kwa ajili ya dhambi zetu na kufufuka kutoka kwa wafu.
John 3:16; 1 Corinthians 15:3-4~Jean 3:16 ; 1 Corinthiens 15:3-4~Yohana 3:16; 1 Wakorintho 15:3-4
The Holy Spirit~Le Saint-Esprit~Roho Mtakatifu
The Holy Spirit guides, comforts and strengthens believers in their spiritual journey.~Le Saint-Esprit guide, console et fortifie les croyants dans leur parcours spirituel.~Roho Mtakatifu huwaongoza, huwafariji na kuwaimarisha waumini katika safari yao ya kiroho.
John 14:26~Jean 14:26~Yohana 14:26
Salvation~Le salut~Wokovu
Salvation is God's gift of grace through faith in Jesus Christ.~Le salut est un don de la grâce de Dieu par la foi en Jésus-Christ.~Wokovu ni zawadi ya neema ya Mungu kupitia imani katika Yesu Kristo.
Ephesians 2:8-9~Éphésiens 2:8-9~Waefeso 2:8-9
Prayer~La prière~Maombi
Prayer is an essential part of Christian life and an opportunity to seek God's wisdom and guidance.~La prière est une partie essentielle de la vie chrétienne et une occasion de rechercher la sagesse et la direction de Dieu.~Maombi ni sehemu muhimu ya maisha ya Kikristo na nafasi ya kutafuta hekima na mwongozo wa Mungu.
Philippians 4:6-7~Philippiens 4:6-7~Wafilipi 4:6-7
Christian Fellowship~La communion fraternelle~Ushirika wa Kikristo
Believers are encouraged to gather, worship, support one another and grow together in faith.~Les croyants sont encouragés à se réunir, à adorer Dieu, à se soutenir mutuellement et à grandir ensemble dans la foi.~Waumini wanahimizwa kukusanyika, kuabudu, kusaidiana na kukua pamoja katika imani.
Hebrews 10:24-25~Hébreux 10:24-25~Waebrania 10:24-25
Love and Service~Amour et service~Upendo na Huduma
Followers of Jesus Christ are called to love God, love others and serve with compassion.~Les disciples de Jésus-Christ sont appelés à aimer Dieu, à aimer les autres et à servir avec compassion.~Wafuasi wa Yesu Kristo wameitwa kumpenda Mungu, kuwapenda wengine na kutumikia kwa huruma.
Matthew 22:37-39~Matthieu 22:37-39~Mathayo 22:37-39
The Great Commission~La Grande Mission~Agizo Kuu
Christians are called to share the Gospel and encourage others to follow Jesus Christ.~Les chrétiens sont appelés à partager l'Évangile et à encourager les autres à suivre Jésus-Christ.~Wakristo wameitwa kushiriki Injili na kuwahimiza wengine kumfuata Yesu Kristo.
Matthew 28:19-20~Matthieu 28:19-20~Mathayo 28:19-20
The Hope of Eternal Life~L'espérance de la vie éternelle~Tumaini la Uzima wa Milele
Christian faith offers hope through Jesus Christ and the promise of eternal life.~La foi chrétienne offre l'espérance par Jésus-Christ et la promesse de la vie éternelle.~Imani ya Kikristo inatoa tumaini kupitia Yesu Kristo na ahadi ya uzima wa milele.
John 11:25-26~Jean 11:25-26~Yohana 11:25-26
Faith in Action~La foi en action~Imani kwa Matendo
Living Out Our Faith~Vivre notre foi~Kuishi kwa Imani Yetu
Worship~L'adoration~Ibada
Honoring God through praise and thanksgiving.~Honorer Dieu par la louange et l'action de grâce.~Kumheshimu Mungu kupitia sifa na shukrani.
Discipleship~La formation de disciples~Uanafunzi
Growing spiritually through Scripture and prayer.~Grandir spirituellement par les Écritures et la prière.~Kukua kiroho kupitia Maandiko na maombi.
Fellowship~La communion fraternelle~Ushirika
Building relationships rooted in Christian love.~Construire des relations fondées sur l'amour chrétien.~Kujenga mahusiano yenye msingi wa upendo wa Kikristo.
Generosity~La générosité~Ukarimu
Sharing our resources and serving others.~Partager nos ressources et servir les autres.~Kushiriki rasilimali zetu na kuwatumikia wengine.
Integrity~L'intégrité~Uadilifu
Living with honesty, humility and responsibility.~Vivre avec honnêteté, humilité et responsabilité.~Kuishi kwa uaminifu, unyenyekevu na uwajibikaji.
Evangelism~L'évangélisation~Uinjilisti
Sharing the message of Jesus Christ.~Partager le message de Jésus-Christ.~Kushiriki ujumbe wa Yesu Kristo.
Growing Together~Grandir ensemble~Kukua Pamoja
Strengthen Your Relationship With God~Fortifiez votre relation avec Dieu~Imarisha Uhusiano Wako na Mungu
Study Scripture~Étudier les Écritures~Jifunze Maandiko
Explore Bible study materials and spiritual resources.~Découvrez les supports d'étude biblique et les ressources spirituelles.~Chunguza nyenzo za kujifunza Biblia na rasilimali za kiroho.
Explore Resources~Explorer les ressources~Chunguza Nyenzo
Attend Worship~Participer au culte~Hudhuria Ibada
Join us for Sunday worship and Christian fellowship.~Rejoignez-nous pour le culte du dimanche et la communion fraternelle.~Jiunge nasi kwa ibada ya Jumapili na ushirika wa Kikristo.
Connect With Leadership~Échanger avec les responsables~Wasiliana na Viongozi
Speak with our church team about spiritual questions.~Discutez de vos questions spirituelles avec notre équipe d'église.~Zungumza na viongozi wetu kuhusu maswali ya kiroho.
Church Leadership~Responsables de l'église~Uongozi wa Kanisa
Frequently Asked Questions~Questions fréquemment posées~Maswali Yanayoulizwa Mara kwa Mara
Can I attend if I am new to Christianity?~Puis-je participer si je découvre le christianisme ?~Je, ninaweza kuhudhuria ikiwa mimi ni mpya katika Ukristo?
Visitors are welcome to attend worship services and learn more about the Christian faith.~Les visiteurs sont les bienvenus aux cultes pour en apprendre davantage sur la foi chrétienne.~Wageni wanakaribishwa kuhudhuria ibada na kujifunza zaidi kuhusu imani ya Kikristo.
How can I learn more about baptism?~Comment en savoir plus sur le baptême ?~Ninawezaje kujifunza zaidi kuhusu ubatizo?
Contact our church leadership for information about baptism and the church's teachings.~Contactez les responsables de notre église pour obtenir des informations sur le baptême et les enseignements de l'église.~Wasiliana na viongozi wa kanisa letu kupata habari kuhusu ubatizo na mafundisho ya kanisa.
How can I learn about Communion?~Comment en savoir plus sur la Sainte Cène ?~Ninawezaje kujifunza kuhusu Meza ya Bwana?
Our church leadership can provide information about Communion and participation requirements.~Les responsables de notre église peuvent vous renseigner sur la Sainte Cène et les conditions de participation.~Viongozi wa kanisa letu wanaweza kutoa taarifa kuhusu Meza ya Bwana na masharti ya kushiriki.
Can I ask questions about Scripture?~Puis-je poser des questions sur les Écritures ?~Je, ninaweza kuuliza maswali kuhusu Maandiko?
Contact our church team to inquire about Bible study opportunities and pastoral guidance.~Contactez notre équipe pour connaître les possibilités d'étude biblique et d'accompagnement pastoral.~Wasiliana na viongozi wetu kuhusu nafasi za kujifunza Biblia na kupata mwongozo wa kichungaji.
How can I become a church member?~Comment devenir membre de l'église ?~Ninawezaje kuwa mshiriki wa kanisa?
Visit our membership page to learn about the process.~Consultez notre page d'adhésion pour connaître les démarches.~Tembelea ukurasa wetu wa uanachama ili kufahamu utaratibu.
Membership Information~Informations sur l'adhésion~Taarifa za Uanachama
You Are Welcome Here~Vous êtes les bienvenus ici~Unakaribishwa Hapa
Begin Your Journey of Faith~Commencez votre cheminement de foi~Anza Safari Yako ya Imani
Whether you are exploring Christianity or seeking to deepen your faith, we invite you to connect with us.~Que vous découvriez le christianisme ou cherchiez à approfondir votre foi, nous vous invitons à prendre contact avec nous.~Iwe unajifunza kuhusu Ukristo au unataka kuimarisha imani yako, tunakualika kuwasiliana nasi.
Ask a Question~Poser une question~Uliza Swali
Become a Member~Devenir membre~Kuwa Mshiriki
"""

entries = [
    line.split("~")
    for line in rows.strip().splitlines()
    if line.strip()
]

languages = ["en", "fr", "sw"]
catalogs = {}

for index, lang in enumerate(languages):

    file = root / f"data/translations/{lang}.json"
    data = json.loads(file.read_text(encoding="utf-8"))

    data["beliefs"] = {
        f"text_{number:03d}": values[index]
        for number, values in enumerate(entries, 1)
    }

    catalogs[lang] = data


def normalize(text):
    return " ".join(html.unescape(text).split())


lookup = {}

for section, values in catalogs["en"].items():

    if isinstance(values, dict):

        for key, value in values.items():

            if isinstance(value, str):
                lookup[normalize(value)] = f"{section}.{key}"


content = page.read_text(encoding="utf-8")

pattern = re.compile(
    r'<(?P<tag>title|h[1-6]|p|a|li|span|cite|summary)\b'
    r'(?P<attrs>[^>]*)>'
    r'(?P<text>[^<>]+)'
    r'</(?P=tag)>',
    re.DOTALL
)

count = 0
unmatched = set()

excluded = {
    "Body of Christ Church",
    "YouTube",
    "▾",
    "English",
    "Français",
    "Kiswahili"
}


def replace(match):

    global count

    attrs = match["attrs"]
    label = normalize(match["text"])

    if "data-i18n=" in attrs:
        return match.group()

    key = lookup.get(label)

    if not key:

        if label and label not in excluded and not label.isdigit():
            unmatched.add(label)

        return match.group()

    count += 1

    return (
        f'<{match["tag"]}{attrs} data-i18n="{key}">'
        f'{match["text"]}</{match["tag"]}>'
    )


content = pattern.sub(replace, content)

# Translate breadcrumb accessibility label.

content = content.replace(
    'aria-label="Breadcrumb">',
    'aria-label="Breadcrumb" data-i18n-aria-label="about.breadcrumb">'
)

for lang, data in catalogs.items():

    file = root / f"data/translations/{lang}.json"

    file.write_text(
        json.dumps(data, ensure_ascii=False, indent=4) + "\n",
        encoding="utf-8"
    )

    print(f"UPDATED: {file.name}")

page.write_text(content, encoding="utf-8")

print(f"\nTranslation entries: {len(entries)}")
print(f"HTML attributes added: {count}")

if unmatched:

    print("\nRemaining text requiring review:")

    for text in sorted(unmatched):
        print(f" - {text}")

else:
    print("All detected text has been mapped.")

print("\nBeliefs translation setup complete.")
