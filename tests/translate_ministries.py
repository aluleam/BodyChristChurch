import json
import re
import html
from pathlib import Path

root = Path(__file__).resolve().parents[1]
page = root / "pages/ministries.html"

# English ~ French ~ Swahili

rows = """
Ministries | Body of Christ Church~Ministères | Body of Christ Church~Huduma | Body of Christ Church
Discover Your Gifts and Purpose~Découvrez vos dons et votre vocation~Tambua Karama na Kusudi Lako
Our Church Ministries~Les ministères de notre église~Huduma za Kanisa Letu
Grow in faith, build meaningful relationships and discover opportunities to serve God and our community.~Grandissez dans la foi, créez des relations profondes et découvrez des occasions de servir Dieu et notre communauté.~Kua katika imani, jenga mahusiano yenye maana na tambua nafasi za kumtumikia Mungu na jamii yetu.
Many Gifts, One Body~Plusieurs dons, un seul corps~Karama Nyingi, Mwili Mmoja
Serving Together in Christ~Servir ensemble en Christ~Kutumikia Pamoja katika Kristo
Every believer has unique gifts and opportunities to contribute to the body of Christ.~Chaque croyant possède des dons uniques et des occasions de contribuer au corps du Christ.~Kila muumini ana karama za kipekee na nafasi za kuchangia katika mwili wa Kristo.
Through worship, fellowship, biblical teaching and service, we encourage individuals and families to grow together spiritually.~Par le culte, la communion fraternelle, l'enseignement biblique et le service, nous encourageons les personnes et les familles à grandir ensemble spirituellement.~Kupitia ibada, ushirika, mafundisho ya Biblia na huduma, tunahimiza watu na familia kukua pamoja kiroho.
“Now ye are the body of Christ, and members in particular.”~« Vous êtes le corps du Christ, et chacun de vous est l'un de ses membres. »~“Basi ninyi ni mwili wa Kristo, na viungo vyake kila mmoja peke yake.”
1 Corinthians 12:27 (KJV)~1 Corinthiens 12:27 (traduction)~1 Wakorintho 12:27 (tafsiri)
Find Your Place~Trouvez votre place~Pata Nafasi Yako
Explore Ministry Opportunities~Découvrez les possibilités de service~Fahamu Nafasi za Huduma
Contact our church team to learn which ministry programs are currently available.~Contactez notre équipe pour connaître les programmes de ministère actuellement disponibles.~Wasiliana na timu ya kanisa letu kufahamu programu za huduma zinazopatikana kwa sasa.
Worship and Music Ministry~Ministère de louange et de musique~Huduma ya Ibada na Muziki
Glorifying God through music, praise, worship and prayer.~Glorifier Dieu par la musique, la louange, l'adoration et la prière.~Kumtukuza Mungu kupitia muziki, sifa, ibada na maombi.
Choir and singing~Chorale et chant~Kwaya na Uimbaji
Musical instruments~Instruments de musique~Vyombo vya Muziki
Worship service support~Soutien aux cultes~Msaada katika Ibada
Express Interest~Manifester votre intérêt~Onyesha Nia Yako
Youth Ministry~Ministère des jeunes~Huduma ya Vijana
Encouraging young people to develop their faith, discover their purpose and grow in Christ.~Encourager les jeunes à développer leur foi, découvrir leur vocation et grandir en Christ.~Kuwahimiza vijana kukuza imani yao, kutambua kusudi lao na kukua katika Kristo.
Youth fellowship~Communion fraternelle des jeunes~Ushirika wa Vijana
Biblical teaching~Enseignement biblique~Mafundisho ya Biblia
Leadership development~Développement des capacités de responsable~Ukuzaji wa Uongozi
Community service~Service communautaire~Huduma kwa Jamii
Children's Ministry~Ministère des enfants~Huduma ya Watoto
Helping children learn about Jesus Christ through age-appropriate biblical teaching and activities.~Aider les enfants à découvrir Jésus-Christ par des enseignements bibliques et des activités adaptés à leur âge.~Kuwasaidia watoto kujifunza kuhusu Yesu Kristo kupitia mafundisho ya Biblia na shughuli zinazolingana na umri wao.
Bible lessons~Leçons bibliques~Masomo ya Biblia
Christian songs~Chants chrétiens~Nyimbo za Kikristo
Prayer and fellowship~Prière et communion fraternelle~Maombi na Ushirika
Family spiritual development~Développement spirituel des familles~Ukuaji wa Kiroho wa Familia
Learn More~En savoir plus~Fahamu Zaidi
Prayer Ministry~Ministère de prière~Huduma ya Maombi
Encouraging believers to seek God through prayer, thanksgiving and spiritual fellowship.~Encourager les croyants à rechercher Dieu par la prière, l'action de grâce et la communion spirituelle.~Kuwahimiza waumini kumtafuta Mungu kupitia maombi, shukrani na ushirika wa kiroho.
Corporate prayer~Prière collective~Maombi ya Pamoja
Intercessory prayer~Prière d'intercession~Maombi ya Maombezi
Spiritual encouragement~Encouragement spirituel~Faraja ya Kiroho
Bible Study and Discipleship~Étude biblique et formation de disciples~Masomo ya Biblia na Uanafunzi
Growing in biblical understanding and applying God's Word to everyday life.~Approfondir la compréhension de la Bible et appliquer la Parole de Dieu dans la vie quotidienne.~Kukua katika ufahamu wa Biblia na kutumia Neno la Mungu katika maisha ya kila siku.
Scripture study~Étude des Écritures~Kujifunza Maandiko
Group discussions~Discussions en groupe~Majadiliano ya Vikundi
Christian discipleship~Formation de disciples chrétiens~Uanafunzi wa Kikristo
Personal spiritual growth~Croissance spirituelle personnelle~Ukuaji Binafsi wa Kiroho
Women's Ministry~Ministère des femmes~Huduma ya Wanawake
Encouraging women through faith, fellowship, prayer and mutual spiritual support.~Encourager les femmes par la foi, la communion fraternelle, la prière et le soutien spirituel mutuel.~Kuwatia moyo wanawake kupitia imani, ushirika, maombi na kusaidiana kiroho.
Fellowship opportunities~Occasions de communion fraternelle~Nafasi za Ushirika
Prayer and service~Prière et service~Maombi na Huduma
Men's Ministry~Ministère des hommes~Huduma ya Wanaume
Encouraging men to grow in faith, biblical responsibility, fellowship and Christian leadership.~Encourager les hommes à grandir dans la foi, la responsabilité biblique, la communion fraternelle et la responsabilité chrétienne.~Kuwahimiza wanaume kukua katika imani, uwajibikaji wa kibiblia, ushirika na uongozi wa Kikristo.
Bible study~Étude biblique~Masomo ya Biblia
Brotherhood and fellowship~Fraternité et communion~Udugu na Ushirika
Spiritual accountability~Responsabilité spirituelle~Uwajibikaji wa Kiroho
Community Outreach Ministry~Ministère de service communautaire~Huduma ya Kufikia Jamii
Sharing the love of Jesus Christ through compassion, generosity and service to others.~Partager l'amour de Jésus-Christ par la compassion, la générosité et le service aux autres.~Kushiriki upendo wa Yesu Kristo kupitia huruma, ukarimu na kuwatumikia wengine.
Community engagement~Engagement communautaire~Ushiriki katika Jamii
Volunteer opportunities~Possibilités de bénévolat~Nafasi za Kujitolea
Supporting individuals and families~Soutien aux personnes et aux familles~Kusaidia Watu na Familia
Media and Technology Ministry~Ministère des médias et de la technologie~Huduma ya Vyombo vya Habari na Teknolojia
Supporting church communications and sharing the Gospel through digital technology.~Soutenir les communications de l'église et partager l'Évangile grâce aux technologies numériques.~Kusaidia mawasiliano ya kanisa na kueneza Injili kupitia teknolojia ya kidijitali.
Livestream production~Production de diffusions en direct~Utayarishaji wa Matangazo Mubashara
Audio and video support~Assistance audio et vidéo~Msaada wa Sauti na Video
Photography~Photographie~Upigaji Picha
Website and digital communications~Site web et communications numériques~Tovuti na Mawasiliano ya Kidijitali
Hospitality Ministry~Ministère de l'accueil~Huduma ya Ukaribishaji
Creating a welcoming environment for church members, visitors and families.~Créer un environnement accueillant pour les membres de l'église, les visiteurs et les familles.~Kuunda mazingira ya ukaribishaji kwa washiriki wa kanisa, wageni na familia.
Welcoming visitors~Accueil des visiteurs~Kuwakaribisha Wageni
Ushering~Service d'accueil et de placement~Kuwaongoza Waumini na Wageni
Church event assistance~Assistance lors des événements de l'église~Msaada katika Matukio ya Kanisa
Fellowship support~Soutien à la communion fraternelle~Msaada wa Ushirika
Ministry availability, activities and meeting schedules may vary. Please contact our church team for current information.~La disponibilité des ministères, les activités et les horaires des réunions peuvent varier. Veuillez contacter notre équipe pour obtenir les informations actuelles.~Upatikanaji wa huduma, shughuli na ratiba za mikutano zinaweza kubadilika. Tafadhali wasiliana na timu ya kanisa letu kwa taarifa za sasa.
Worship and Fellowship~Culte et communion fraternelle~Ibada na Ushirika
Ministry Activities and Schedules~Activités et horaires des ministères~Shughuli na Ratiba za Huduma
Sunday Worship~Culte du dimanche~Ibada ya Jumapili
Every Sunday~Chaque dimanche~Kila Jumapili
1:00 PM~13 h 00~13:00
4:00 PM~16 h 00~16:00
Central Time~Heure du Centre des États-Unis~Saa za Eneo la Kati la Marekani
Bible Study~Étude biblique~Masomo ya Biblia
Contact our church team to confirm the current Bible study schedule.~Contactez notre équipe pour confirmer les horaires actuels des études bibliques.~Wasiliana na timu ya kanisa letu kuthibitisha ratiba ya sasa ya masomo ya Biblia.
Request Schedule~Demander les horaires~Omba Ratiba
Prayer Meetings~Réunions de prière~Mikutano ya Maombi
Check church announcements for confirmed prayer meeting dates.~Consultez les annonces de l'église pour connaître les dates confirmées des réunions de prière.~Angalia matangazo ya kanisa kwa tarehe zilizothibitishwa za mikutano ya maombi.
View Announcements~Voir les annonces~Tazama Matangazo
Special Ministry Events~Événements spéciaux des ministères~Matukio Maalum ya Huduma
Explore upcoming church gatherings, conferences and ministry activities.~Découvrez les prochaines rencontres, conférences et activités des ministères.~Fahamu mikutano ijayo ya kanisa, makongamano na shughuli za huduma.
View Calendar~Voir le calendrier~Tazama Kalenda
Take the Next Step~Passez à l'étape suivante~Chukua Hatua Inayofuata
How to Get Involved~Comment s'impliquer~Jinsi ya Kushiriki
Discover opportunities that align with your interests and abilities.~Découvrez des possibilités qui correspondent à vos intérêts et à vos capacités.~Tambua nafasi zinazolingana na mambo unayopenda na uwezo wako.
Connect With Our Team~Contactez notre équipe~Wasiliana na Timu Yetu
Contact church leadership to discuss your interests and availability.~Contactez les responsables de l'église pour discuter de vos intérêts et de vos disponibilités.~Wasiliana na viongozi wa kanisa kujadili mambo unayopenda na muda unaopatikana.
Complete Any Required Preparation~Effectuez toute préparation requise~Kamilisha Maandalizi Yanayohitajika
Participate in applicable orientation, training or safeguarding requirements.~Participez aux séances d'orientation, aux formations ou aux mesures de protection requises.~Shiriki katika utambulisho, mafunzo au taratibu za ulinzi zinazohitajika.
Begin Serving~Commencez à servir~Anza Kutumikia
Work with ministry leadership to find an appropriate opportunity to serve.~Collaborez avec les responsables des ministères pour trouver une occasion de service adaptée.~Shirikiana na viongozi wa huduma kupata nafasi inayofaa ya kutumikia.
Volunteer With Us~Faites du bénévolat avec nous~Jitolee Pamoja Nasi
Serving With Love~Servir avec amour~Kutumikia kwa Upendo
Use Your Gifts for God's Glory~Utilisez vos dons pour la gloire de Dieu~Tumia Karama Zako kwa Utukufu wa Mungu
“And whatsoever ye do, do it heartily, as to the Lord, and not unto men.”~« Tout ce que vous faites, faites-le de bon cœur, comme pour le Seigneur et non pour les hommes. »~“Lo lote mfanyalo, lifanyeni kwa moyo, kama kwa Bwana, wala si kwa wanadamu.”
Colossians 3:23 (KJV)~Colossiens 3:23 (traduction)~Wakolosai 3:23 (tafsiri)
Every act of faithful service matters. We encourage believers to discover their gifts and use them to bless others.~Chaque acte de service fidèle compte. Nous encourageons les croyants à découvrir leurs dons et à les utiliser pour bénir les autres.~Kila tendo la huduma ya uaminifu lina umuhimu. Tunawahimiza waumini kutambua karama zao na kuzitumia kuwabariki wengine.
How do I join a ministry?~Comment rejoindre un ministère ?~Ninajiungaje na Huduma?
Contact our church team to express your interest and learn about current opportunities.~Contactez notre équipe pour manifester votre intérêt et découvrir les possibilités actuelles.~Wasiliana na timu ya kanisa letu kuonyesha nia yako na kufahamu nafasi zilizopo.
Do I need to be a church member?~Dois-je être membre de l'église ?~Je, Lazima Niwe Mshiriki wa Kanisa?
Participation requirements may depend on the ministry and its responsibilities.~Les conditions de participation peuvent dépendre du ministère et de ses responsabilités.~Masharti ya kushiriki yanaweza kutegemea huduma na majukumu yake.
Do I need previous experience?~Ai-je besoin d'une expérience préalable ?~Je, Ninahitaji Uzoefu wa Awali?
Experience requirements vary. Contact ministry leadership to discuss training and preparation.~Les exigences en matière d'expérience varient. Contactez les responsables des ministères pour discuter de la formation et de la préparation.~Mahitaji ya uzoefu yanatofautiana. Wasiliana na viongozi wa huduma kujadili mafunzo na maandalizi.
Can my children participate?~Mes enfants peuvent-ils participer ?~Je, Watoto Wangu Wanaweza Kushiriki?
Parents and guardians should contact our church team about available children's and youth programs.~Les parents et tuteurs doivent contacter notre équipe au sujet des programmes disponibles pour les enfants et les jeunes.~Wazazi na walezi wanapaswa kuwasiliana na timu ya kanisa letu kuhusu programu zinazopatikana kwa watoto na vijana.
Can I participate in multiple ministries?~Puis-je participer à plusieurs ministères ?~Je, Ninaweza Kushiriki katika Huduma Nyingi?
Speak with church leadership about your interests, availability and ministry responsibilities.~Discutez avec les responsables de l'église de vos intérêts, de vos disponibilités et des responsabilités des ministères.~Zungumza na viongozi wa kanisa kuhusu mambo unayopenda, muda unaopatikana na majukumu ya huduma.
Where can I find ministry updates?~Où trouver les dernières informations sur les ministères ?~Ninaweza Kupata Wapi Taarifa Mpya za Huduma?
Visit our church announcements and events calendar.~Consultez les annonces de notre église et le calendrier des événements.~Tembelea matangazo ya kanisa letu na kalenda ya matukio.
There Is a Place for You~Il y a une place pour vous~Kuna Nafasi kwa Ajili Yako
Grow, Connect and Serve With Us~Grandissez, créez des liens et servez avec nous~Kua, Ungana na Utumikie Pamoja Nasi
Discover opportunities to make meaningful connections, strengthen your faith and serve others through Christian fellowship.~Découvrez des occasions de créer des liens profonds, de fortifier votre foi et de servir les autres par la communion fraternelle.~Tambua nafasi za kujenga mahusiano yenye maana, kuimarisha imani yako na kuwatumikia wengine kupitia ushirika wa Kikristo.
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

    data = json.loads(
        file.read_text(encoding="utf-8")
    )

    data["ministries"] = {
        f"text_{number:03d}": values[index]
        for number, values in enumerate(entries, 1)
    }

    catalogs[lang] = data


def normalize(text):
    return " ".join(html.unescape(text).split())


# Reuse existing translations.

lookup = {}

for section, values in catalogs["en"].items():
    if isinstance(values, dict):
        for key, value in values.items():
            if isinstance(value, str):
                lookup[normalize(value)] = f"{section}.{key}"


content = page.read_text(encoding="utf-8")

pattern = re.compile(
    r'<!--.*?-->|'
    r'<(?P<tag>title|h[1-6]|p|a|li|span|cite|summary|time)\b'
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
    "▾"
}

unmatched = set()
count = 0


def replace(match):
    global count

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

print("\nMinistries translation setup complete.")
