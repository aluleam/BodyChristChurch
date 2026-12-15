import json
import re
import html
from pathlib import Path

root = Path(__file__).resolve().parents[1]
page = root / "pages/leadership.html"

# English ~ French ~ Swahili

rows = """
Leadership | Body of Christ Church~Responsables | Body of Christ Church~Uongozi | Body of Christ Church
Faithful Service and Spiritual Guidance~Service fidèle et accompagnement spirituel~Huduma ya Uaminifu na Mwongozo wa Kiroho
Our Church Leadership~Les responsables de notre église~Uongozi wa Kanisa Letu
Serving God, guiding believers and strengthening our church community through faith, humility and love.~Servir Dieu, guider les croyants et fortifier notre communauté par la foi, l'humilité et l'amour.~Kumtumikia Mungu, kuwaongoza waumini na kuimarisha jumuiya ya kanisa letu kupitia imani, unyenyekevu na upendo.
Meet Our Leadership~Rencontrez nos responsables~Kutana na Viongozi Wetu
Connect With Us~Prenez contact avec nous~Wasiliana Nasi
Called to Serve~Appelés à servir~Tumeitwa Kutumikia
Leading With Faith and Humility~Diriger avec foi et humilité~Kuongoza kwa Imani na Unyenyekevu
Christian leadership is a calling to serve others, demonstrate the love of Jesus Christ and encourage spiritual growth.~La responsabilité chrétienne est un appel à servir les autres, à manifester l'amour de Jésus-Christ et à encourager la croissance spirituelle.~Uongozi wa Kikristo ni wito wa kuwatumikia wengine, kuonyesha upendo wa Yesu Kristo na kuhimiza ukuaji wa kiroho.
At Body of Christ Church, we recognize the importance of biblical teaching, prayer, fellowship and responsible spiritual guidance.~À Body of Christ Church, nous reconnaissons l'importance de l'enseignement biblique, de la prière, de la communion fraternelle et d'un accompagnement spirituel responsable.~Katika Body of Christ Church, tunatambua umuhimu wa mafundisho ya Biblia, maombi, ushirika na mwongozo wa kiroho wenye uwajibikaji.
“And whosoever of you will be the chiefest, shall be servant of all.”~« Et quiconque veut être le premier parmi vous sera le serviteur de tous. »~“Na mtu yeyote anayetaka kuwa wa kwanza miongoni mwenu atakuwa mtumishi wa wote.”
Mark 10:44 (KJV)~Marc 10:44 (traduction)~Marko 10:44 (tafsiri)
Serving the Body of Christ~Servir le corps du Christ~Kuutumikia Mwili wa Kristo
Meet Our Leadership Team~Rencontrez notre équipe de responsables~Kutana na Timu Yetu ya Uongozi
Learn about the individuals who provide spiritual guidance and serve our church community.~Découvrez les personnes qui assurent l'accompagnement spirituel et servent notre communauté.~Fahamu watu wanaotoa mwongozo wa kiroho na kuitumikia jumuiya ya kanisa letu.
Leadership Information~Informations sur les responsables~Taarifa za Uongozi
Please contact our church team for information about our pastors and ministry leadership.~Veuillez contacter notre équipe pour obtenir des informations sur nos pasteurs et les responsables des ministères.~Tafadhali wasiliana na timu ya kanisa letu kupata taarifa kuhusu wachungaji wetu na viongozi wa huduma.
Contact Our Church~Contactez notre église~Wasiliana na Kanisa Letu
Biblical Foundations~Fondements bibliques~Misingi ya Kibiblia
Principles of Christian Leadership~Principes de la responsabilité chrétienne~Kanuni za Uongozi wa Kikristo
Christian leadership is rooted in Scripture and demonstrated through faithful service.~La responsabilité chrétienne est enracinée dans les Écritures et se manifeste par un service fidèle.~Uongozi wa Kikristo umejengwa juu ya Maandiko na unaonyeshwa kupitia huduma ya uaminifu.
Biblical Teaching~Enseignement biblique~Mafundisho ya Biblia
Encouraging believers to grow in their understanding of Scripture and apply God's Word in daily life.~Encourager les croyants à approfondir leur compréhension des Écritures et à appliquer la Parole de Dieu dans leur vie quotidienne.~Kuwahimiza waumini kuongeza ufahamu wao wa Maandiko na kutumia Neno la Mungu katika maisha ya kila siku.
Servant Leadership~Diriger en servant~Uongozi wa Kitumishi
Following the example of Jesus Christ by serving others with humility, compassion and love.~Suivre l'exemple de Jésus-Christ en servant les autres avec humilité, compassion et amour.~Kufuata mfano wa Yesu Kristo kwa kuwatumikia wengine kwa unyenyekevu, huruma na upendo.
Prayer and Spiritual Guidance~Prière et accompagnement spirituel~Maombi na Mwongozo wa Kiroho
Encouraging prayer, spiritual development and dependence on God's wisdom.~Encourager la prière, le développement spirituel et la confiance dans la sagesse de Dieu.~Kuhimiza maombi, maendeleo ya kiroho na kutegemea hekima ya Mungu.
Integrity and Accountability~Intégrité et responsabilité~Uadilifu na Uwajibikaji
Recognizing the importance of honesty, responsibility and accountability in leadership.~Reconnaître l'importance de l'honnêteté, de la responsabilité et de la transparence dans la conduite de l'église.~Kutambua umuhimu wa uaminifu, wajibu na uwajibikaji katika uongozi.
Unity and Fellowship~Unité et communion fraternelle~Umoja na Ushirika
Encouraging believers to work together in peace, mutual respect and Christian fellowship.~Encourager les croyants à travailler ensemble dans la paix, le respect mutuel et la communion fraternelle.~Kuwahimiza waumini kufanya kazi pamoja kwa amani, kuheshimiana na kuwa na ushirika wa Kikristo.
Compassion and Care~Compassion et bienveillance~Huruma na Kujali
Demonstrating kindness and supporting individuals and families through life's challenges.~Faire preuve de bienveillance et soutenir les personnes et les familles face aux difficultés de la vie.~Kuonyesha wema na kuwasaidia watu binafsi na familia kupitia changamoto za maisha.
Working Together in Faith~Travailler ensemble dans la foi~Kufanya Kazi Pamoja kwa Imani
Areas of Leadership and Service~Domaines de responsabilité et de service~Maeneo ya Uongozi na Huduma
Church leadership can involve different areas of responsibility, spiritual care and ministry service.~La responsabilité dans l'église peut comprendre différents domaines de service, d'accompagnement spirituel et de ministère.~Uongozi wa kanisa unaweza kuhusisha maeneo mbalimbali ya uwajibikaji, malezi ya kiroho na huduma.
Pastoral Leadership~Responsabilité pastorale~Uongozi wa Kichungaji
Providing biblical teaching, spiritual encouragement and pastoral guidance to believers.~Offrir aux croyants un enseignement biblique, un encouragement spirituel et un accompagnement pastoral.~Kutoa mafundisho ya Biblia, faraja ya kiroho na mwongozo wa kichungaji kwa waumini.
Ministry Leadership~Responsabilité des ministères~Uongozi wa Huduma
Helping coordinate ministry activities and encouraging participation in church life.~Aider à coordonner les activités des ministères et encourager la participation à la vie de l'église.~Kusaidia kuratibu shughuli za huduma na kuhimiza ushiriki katika maisha ya kanisa.
Worship Leadership~Responsabilité de la louange et du culte~Uongozi wa Ibada
Encouraging congregational worship through music, prayer and praise.~Encourager le culte communautaire par la musique, la prière et la louange.~Kuhimiza ibada ya kusanyiko kupitia muziki, maombi na sifa.
Church Administration~Administration de l'église~Usimamizi wa Kanisa
Supporting the organization and coordination of church activities and communications.~Soutenir l'organisation et la coordination des activités et des communications de l'église.~Kusaidia kupanga na kuratibu shughuli na mawasiliano ya kanisa.
Youth and Family Support~Soutien aux jeunes et aux familles~Msaada kwa Vijana na Familia
Encouraging spiritual growth among children, young people and families.~Encourager la croissance spirituelle des enfants, des jeunes et des familles.~Kuhimiza ukuaji wa kiroho miongoni mwa watoto, vijana na familia.
Community Service~Service communautaire~Huduma kwa Jamii
Encouraging believers to share God's love through compassion and service to others.~Encourager les croyants à partager l'amour de Dieu par la compassion et le service aux autres.~Kuwahimiza waumini kushiriki upendo wa Mungu kupitia huruma na kuwatumikia wengine.
Contact our church team for information about current leadership positions and ministry responsibilities.~Contactez notre équipe pour obtenir des informations sur les fonctions actuelles et les responsabilités des ministères.~Wasiliana na timu ya kanisa letu kupata taarifa kuhusu nafasi za sasa za uongozi na majukumu ya huduma.
We Are Here to Help~Nous sommes là pour vous aider~Tupo Hapa Kukusaidia
Pastoral Guidance and Support~Accompagnement et soutien pastoral~Mwongozo na Msaada wa Kichungaji
Whether you are seeking spiritual encouragement, prayer or guidance, we invite you to connect with our church team.~Que vous recherchiez un encouragement spirituel, la prière ou des conseils, nous vous invitons à contacter notre équipe.~Iwe unatafuta faraja ya kiroho, maombi au mwongozo, tunakualika kuwasiliana na timu ya kanisa letu.
Speak With a Pastor~Parler avec un pasteur~Zungumza na Mchungaji
Request an appointment to discuss spiritual questions or personal concerns.~Demandez un rendez-vous pour discuter de questions spirituelles ou de préoccupations personnelles.~Omba miadi ya kujadili maswali ya kiroho au mambo yanayokuhusu binafsi.
Request an Appointment~Demander un rendez-vous~Omba Miadi
Prayer Requests~Demandes de prière~Maombi ya Maombezi
Connect with our church team to request prayer and spiritual encouragement.~Contactez notre équipe pour demander la prière et un encouragement spirituel.~Wasiliana na timu ya kanisa letu kuomba maombezi na faraja ya kiroho.
Request Prayer~Demander une prière~Omba Maombezi
Membership Guidance~Accompagnement pour l'adhésion~Mwongozo wa Uanachama
Learn about becoming a member and participating in the life of our church.~Découvrez comment devenir membre et participer à la vie de notre église.~Fahamu jinsi ya kuwa mshiriki na kushiriki katika maisha ya kanisa letu.
Learn About Membership~En savoir plus sur l'adhésion~Fahamu Kuhusu Uanachama
Appointment requests are subject to confirmation. Please avoid sharing sensitive personal information through online contact forms.~Les demandes de rendez-vous sont soumises à confirmation. Veuillez éviter de communiquer des informations personnelles sensibles dans les formulaires de contact en ligne.~Maombi ya miadi yanahitaji kuthibitishwa. Tafadhali epuka kutoa taarifa binafsi nyeti kupitia fomu za mawasiliano mtandaoni.
Discover Your Calling~Découvrez votre vocation~Tambua Wito Wako
Interested in Serving?~Souhaitez-vous servir ?~Je, Ungependa Kutumikia?
Every believer has opportunities to use their gifts, talents and abilities to serve God and others.~Chaque croyant a la possibilité d'utiliser ses dons, ses talents et ses capacités pour servir Dieu et les autres.~Kila muumini ana nafasi ya kutumia karama, vipaji na uwezo wake kumtumikia Mungu na wengine.
If you are interested in ministry, volunteering or developing your leadership abilities, contact our church team to learn more.~Si vous souhaitez participer à un ministère, faire du bénévolat ou développer vos capacités de responsable, contactez notre équipe pour en savoir plus.~Ikiwa una nia ya kushiriki katika huduma, kujitolea au kukuza uwezo wako wa uongozi, wasiliana na timu ya kanisa letu kujifunza zaidi.
“As every man hath received the gift, even so minister the same one to another, as good stewards of the manifold grace of God.”~« Que chacun mette au service des autres le don qu'il a reçu, comme un bon intendant des diverses grâces de Dieu. »~“Kila mmoja na aitumie karama aliyopokea kuwahudumia wengine, kama msimamizi mwema wa neema mbalimbali za Mungu.”
1 Peter 4:10 (KJV)~1 Pierre 4:10 (traduction)~1 Petro 4:10 (tafsiri)
Volunteer Opportunities~Possibilités de bénévolat~Nafasi za Kujitolea
Explore Ministries~Découvrez les ministères~Fahamu Huduma Zetu
Helpful Information~Informations utiles~Taarifa Muhimu
Frequently Asked Questions~Questions fréquemment posées~Maswali Yanayoulizwa Mara kwa Mara
How can I contact church leadership?~Comment contacter les responsables de l'église ?~Ninawezaje kuwasiliana na viongozi wa kanisa?
Visit our contact page or email our church team to request assistance.~Consultez notre page de contact ou envoyez un courriel à notre équipe pour demander de l'aide.~Tembelea ukurasa wetu wa mawasiliano au tuma barua pepe kwa timu ya kanisa letu kuomba msaada.
Can I schedule a meeting with a pastor?~Puis-je prendre rendez-vous avec un pasteur ?~Je, ninaweza kupanga miadi na mchungaji?
You may submit a pastoral appointment request through our contact form. Our church team can provide additional information about availability.~Vous pouvez demander un rendez-vous pastoral à l'aide de notre formulaire de contact. Notre équipe pourra vous renseigner sur les disponibilités.~Unaweza kuomba miadi na mchungaji kupitia fomu yetu ya mawasiliano. Timu ya kanisa letu inaweza kutoa taarifa zaidi kuhusu upatikanaji.
Do I need to be a church member to speak with a pastor?~Dois-je être membre de l'église pour parler avec un pasteur ?~Je, lazima niwe mshiriki wa kanisa ili kuzungumza na mchungaji?
Visitors are welcome to contact our church team to inquire about pastoral guidance.~Les visiteurs sont invités à contacter notre équipe pour obtenir un accompagnement pastoral.~Wageni wanakaribishwa kuwasiliana na timu ya kanisa letu kuuliza kuhusu mwongozo wa kichungaji.
How can I become involved in ministry?~Comment puis-je participer à un ministère ?~Ninawezaje kushiriki katika huduma?
Contact our church team to discuss your interests and learn about available opportunities to serve.~Contactez notre équipe pour discuter de vos intérêts et découvrir les possibilités de service.~Wasiliana na timu ya kanisa letu kujadili mambo unayopenda na kufahamu nafasi zilizopo za kutumikia.
How can I learn about the church's beliefs?~Comment en savoir plus sur les croyances de l'église ?~Ninawezaje kujifunza kuhusu imani ya kanisa?
Visit our beliefs page or speak with our church leadership for additional information.~Consultez notre page consacrée aux croyances ou parlez avec nos responsables pour obtenir plus d'informations.~Tembelea ukurasa wetu wa imani au zungumza na viongozi wa kanisa letu kupata taarifa zaidi.
When can I visit the church?~Quand puis-je visiter l'église ?~Ninaweza kutembelea kanisa lini?
Our regular Sunday worship service takes place from 1:00 PM to 4:00 PM Central Time.~Notre culte habituel du dimanche a lieu de 13 h à 16 h, heure du Centre des États-Unis.~Ibada yetu ya kawaida ya Jumapili hufanyika kuanzia 13:00 hadi 16:00 kwa saa za eneo la Kati la Marekani.
Check Service Updates~Consultez les annonces concernant les cultes~Angalia Taarifa za Ibada
Growing Together in Christ~Grandir ensemble en Christ~Kukua Pamoja katika Kristo
Connect With Our Church Family~Rejoignez notre famille ecclésiale~Ungana na Familia ya Kanisa Letu
We look forward to welcoming you and helping you learn more about Body of Christ Church.~Nous serons heureux de vous accueillir et de vous aider à mieux connaître Body of Christ Church.~Tunatarajia kukukaribisha na kukusaidia kufahamu zaidi kuhusu Body of Christ Church.
"""

entries = [
    line.split("~")
    for line in rows.strip().splitlines()
    if line.strip()
]

assert all(len(row) == 3 for row in entries)

catalogs = {}

for index, lang in enumerate(["en", "fr", "sw"]):

    file = root / f"data/translations/{lang}.json"
    data = json.loads(file.read_text(encoding="utf-8"))

    data["leadership"] = {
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
    r'<!--.*?-->|'
    r'<(?P<tag>title|h[1-6]|p|a|li|span|cite|summary)\b'
    r'(?P<attrs>[^>]*)>'
    r'(?P<text>[^<>]+)'
    r'</(?P=tag)>',
    re.DOTALL
)

excluded = {
    "Body of Christ Church",
    "YouTube",
    "English",
    "Français",
    "Kiswahili",
    "▾",
    "2011",
    "2026"
}

unmatched = set()
count = 0


def replace(match):

    global count

    # Preserve HTML comments and profile templates.
    if match["tag"] is None:
        return match.group()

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

print("\nLeadership translation setup complete.")
