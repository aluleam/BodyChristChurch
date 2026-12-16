import json
import re
import html
from pathlib import Path

root = Path(__file__).resolve().parents[1]
page = root / "pages/membership.html"

# English ~ French ~ Swahili

rows = """
Church Membership | Body of Christ Church~Adhésion | Body of Christ Church~Uanachama | Body of Christ Church
Belong, Believe and Grow~Appartenir, croire et grandir~Kuwa Sehemu, Amini na Ukue
Become Part of Our Church Family~Faites partie de notre famille ecclésiale~Kuwa Sehemu ya Familia ya Kanisa Letu
Take the next step in your spiritual journey. Join a community of believers committed to worship, fellowship, spiritual growth and serving Jesus Christ.~Franchissez une nouvelle étape dans votre parcours spirituel. Rejoignez une communauté de croyants engagés dans le culte, la communion fraternelle, la croissance spirituelle et le service de Jésus-Christ.~Chukua hatua inayofuata katika safari yako ya kiroho. Jiunge na jumuiya ya waumini waliojitolea katika ibada, ushirika, ukuaji wa kiroho na kumtumikia Yesu Kristo.
Apply for Membership~Demander l'adhésion~Omba Uanachama
Learn About Membership~En savoir plus sur l'adhésion~Fahamu Kuhusu Uanachama
Church Membership~Adhésion à l'église~Uanachama wa Kanisa
Find Your Place~Trouvez votre place~Pata Nafasi Yako
Why Become a Member?~Pourquoi devenir membre ?~Kwa Nini Uwe Mshiriki?
Membership provides opportunities to deepen your relationship with God and participate in the life of our church community.~L'adhésion offre des occasions d'approfondir votre relation avec Dieu et de participer à la vie de notre communauté ecclésiale.~Uanachama unatoa nafasi za kuimarisha uhusiano wako na Mungu na kushiriki katika maisha ya jumuiya ya kanisa letu.
Spiritual Growth~Croissance spirituelle~Ukuaji wa Kiroho
Strengthen your faith through worship, prayer, biblical teaching and spiritual encouragement.~Fortifiez votre foi par le culte, la prière, l'enseignement biblique et l'encouragement spirituel.~Imarisha imani yako kupitia ibada, maombi, mafundisho ya Biblia na faraja ya kiroho.
Christian Fellowship~Communion fraternelle~Ushirika wa Kikristo
Build meaningful relationships with fellow believers and become part of a supportive church family.~Créez des relations profondes avec d'autres croyants et faites partie d'une famille ecclésiale solidaire.~Jenga mahusiano yenye maana na waumini wengine na uwe sehemu ya familia ya kanisa inayosaidiana.
Ministry Opportunities~Possibilités de service~Nafasi za Huduma
Discover opportunities to use your gifts, talents and abilities to serve God and others.~Découvrez des occasions d'utiliser vos dons, talents et capacités pour servir Dieu et les autres.~Tambua nafasi za kutumia karama, vipaji na uwezo wako kumtumikia Mungu na wengine.
Pastoral Guidance~Accompagnement pastoral~Mwongozo wa Kichungaji
Receive spiritual encouragement, guidance and support from church pastors and leaders.~Recevez des encouragements spirituels, des conseils et le soutien des pasteurs et responsables de l'église.~Pokea faraja ya kiroho, mwongozo na msaada kutoka kwa wachungaji na viongozi wa kanisa.
Church Activities~Activités de l'église~Shughuli za Kanisa
Participate in church gatherings, ministry activities, conferences and fellowship opportunities.~Participez aux rassemblements de l'église, aux activités des ministères, aux conférences et aux rencontres fraternelles.~Shiriki katika mikutano ya kanisa, shughuli za huduma, makongamano na nafasi za ushirika.
Church Participation~Participation à la vie de l'église~Ushiriki katika Kanisa
Participate in appropriate church decision-making processes in accordance with church policies.~Participez aux processus décisionnels appropriés conformément aux règles de l'église.~Shiriki katika michakato inayofaa ya kufanya maamuzi kulingana na sera za kanisa.
Growing Together~Grandir ensemble~Kukua Pamoja
Our Commitment as Members~Notre engagement en tant que membres~Kujitolea Kwetu Kama Washiriki
We encourage members to actively participate in the spiritual life and mission of our church.~Nous encourageons les membres à participer activement à la vie spirituelle et à la mission de notre église.~Tunawahimiza washiriki kushiriki kikamilifu katika maisha ya kiroho na utume wa kanisa letu.
Faith and Worship~Foi et adoration~Imani na Ibada
Pursue a growing relationship with Jesus Christ through prayer, Scripture and worship.~Développez votre relation avec Jésus-Christ par la prière, les Écritures et l'adoration.~Endelea kukuza uhusiano wako na Yesu Kristo kupitia maombi, Maandiko na ibada.
Regular Participation~Participation régulière~Ushiriki wa Mara kwa Mara
Participate in worship services, fellowship and church activities whenever possible.~Participez aux cultes, aux rencontres fraternelles et aux activités de l'église chaque fois que possible.~Shiriki katika ibada, ushirika na shughuli za kanisa kila inapowezekana.
Love and Unity~Amour et unité~Upendo na Umoja
Treat others with kindness, compassion, respect and Christian love.~Traitez les autres avec bienveillance, compassion, respect et amour chrétien.~Watendee wengine kwa wema, huruma, heshima na upendo wa Kikristo.
Service and Generosity~Service et générosité~Huduma na Ukarimu
Support the church through prayer, service, encouragement and voluntary giving.~Soutenez l'église par la prière, le service, l'encouragement et les dons volontaires.~Saidia kanisa kupitia maombi, huduma, kutiana moyo na utoaji wa hiari.
Please speak with our church leadership for information about formal membership requirements and responsibilities.~Veuillez consulter les responsables de notre église pour connaître les conditions officielles d'adhésion et les responsabilités des membres.~Tafadhali zungumza na viongozi wa kanisa letu kuhusu masharti rasmi ya uanachama na majukumu ya washiriki.
Your Next Steps~Vos prochaines étapes~Hatua Zako Zinazofuata
How to Become a Member~Comment devenir membre~Jinsi ya Kuwa Mshiriki
We invite you to begin your membership journey through the following steps.~Nous vous invitons à commencer votre parcours d'adhésion en suivant les étapes suivantes.~Tunakualika kuanza safari yako ya uanachama kwa kufuata hatua zifuatazo.
Attend Our Church Services~Assistez à nos cultes~Hudhuria Ibada Zetu
Attend our worship services regularly and learn more about our church, beliefs, mission and vision.~Assistez régulièrement à nos cultes et découvrez notre église, nos croyances, notre mission et notre vision.~Hudhuria ibada zetu mara kwa mara na ujifunze zaidi kuhusu kanisa letu, imani, utume na maono yetu.
Learn About Our Church~Découvrez notre église~Fahamu Kanisa Letu
Submit Your Application~Soumettez votre demande~Wasilisha Ombi Lako
Complete the membership application below to express your interest in becoming a church member.~Remplissez la demande d'adhésion ci-dessous pour exprimer votre souhait de devenir membre de l'église.~Jaza fomu ya uanachama hapa chini kuonyesha nia yako ya kuwa mshiriki wa kanisa.
Complete Application~Remplir la demande~Jaza Fomu
Meet With Church Leadership~Rencontrez les responsables de l'église~Kutana na Viongozi wa Kanisa
Meet with a pastor or designated church leader to discuss your faith, membership expectations and any questions you may have.~Rencontrez un pasteur ou un responsable désigné pour discuter de votre foi, des attentes liées à l'adhésion et de vos questions.~Kutana na mchungaji au kiongozi aliyeteuliwa kujadili imani yako, matarajio ya uanachama na maswali yoyote uliyo nayo.
Contact Our Church~Contactez notre église~Wasiliana na Kanisa Letu
Complete Membership~Finalisez votre adhésion~Kamilisha Uanachama
Complete the membership oath and any remaining requirements according to the guidance of church leadership.~Prononcez le serment d'adhésion et remplissez les autres conditions selon les directives des responsables de l'église.~Timiza kiapo cha uanachama na masharti mengine yaliyobaki kulingana na mwongozo wa viongozi wa kanisa.
Begin your journey as a member of Body of Christ Church.~Commencez votre parcours en tant que membre de Body of Christ Church.~Anza safari yako kama mshiriki wa Body of Christ Church.
Begin Your Journey~Commencez votre parcours~Anza Safari Yako
Membership Application~Demande d'adhésion~Ombi la Uanachama
Complete the application below to express your interest in joining Body of Christ Church.~Remplissez la demande ci-dessous pour exprimer votre souhait de rejoindre Body of Christ Church.~Jaza fomu hapa chini kuonyesha nia yako ya kujiunga na Body of Christ Church.
Fields marked with an asterisk (*) are required.~Les champs marqués d'un astérisque (*) sont obligatoires.~Sehemu zilizo na alama ya nyota (*) ni za lazima.
Personal Information~Informations personnelles~Taarifa Binafsi
First Name *~Prénom *~Jina la Kwanza *
Enter your first name~Saisissez votre prénom~Weka jina lako la kwanza
Last Name *~Nom de famille *~Jina la Ukoo *
Enter your last name~Saisissez votre nom de famille~Weka jina lako la ukoo
Email Address *~Adresse e-mail *~Anwani ya Barua Pepe *
Phone Number (Optional)~Numéro de téléphone (facultatif)~Nambari ya Simu (Hiari)
City (Optional)~Ville (facultatif)~Jiji (Hiari)
Enter your city~Saisissez votre ville~Weka jina la jiji lako
State (Optional)~État (facultatif)~Jimbo (Hiari)
Enter your state~Saisissez votre État~Weka jina la jimbo lako
Church Background (Optional)~Parcours ecclésial (facultatif)~Historia ya Kanisa (Hiari)
How long have you attended Body of Christ Church?~Depuis combien de temps fréquentez-vous Body of Christ Church ?~Umehudhuria Body of Christ Church kwa muda gani?
Select an option~Sélectionnez une option~Chagua Jibu
I have not attended yet~Je n'ai pas encore assisté aux cultes~Bado Sijahudhuria
First-Time Visitor~Première visite~Mgeni wa Mara ya Kwanza
Less than one month~Moins d'un mois~Chini ya Mwezi Mmoja
One to six months~Un à six mois~Mwezi Mmoja hadi Miezi Sita
Six months to one year~Six mois à un an~Miezi Sita hadi Mwaka Mmoja
More than one year~Plus d'un an~Zaidi ya Mwaka Mmoja
Previous Church (If Applicable)~Église précédente (le cas échéant)~Kanisa la Awali (Ikiwa Linahusika)
Name of previous church~Nom de l'église précédente~Jina la kanisa la awali
How did you hear about our church?~Comment avez-vous entendu parler de notre église ?~Ulisikia Kuhusu Kanisa Letu Kupitia Nani au Nini?
Family~Famille~Familia
Friend~Ami(e)~Rafiki
Church Member~Membre de l'église~Mshiriki wa Kanisa
Church Website~Site web de l'église~Tovuti ya Kanisa
Social Media~Réseaux sociaux~Mitandao ya Kijamii
Community Event~Événement communautaire~Tukio la Jamii
Other~Autre~Nyingine
Your Membership Interest~Votre intérêt pour l'adhésion~Nia Yako ya Uanachama
Why would you like to become a member of our church? *~Pourquoi souhaitez-vous devenir membre de notre église ? *~Kwa nini ungependa kuwa mshiriki wa kanisa letu? *
Tell us why you are interested in joining our church...~Dites-nous pourquoi vous souhaitez rejoindre notre église...~Tuambie kwa nini ungependa kujiunga na kanisa letu...
Maximum 5,000 characters. Please share only information you are comfortable submitting online.~Maximum 5 000 caractères. Veuillez partager uniquement les informations que vous acceptez de transmettre en ligne.~Herufi zisizozidi 5,000. Tafadhali toa taarifa ambazo uko tayari kuwasilisha mtandaoni pekee.
Questions or Additional Information (Optional)~Questions ou informations complémentaires (facultatif)~Maswali au Taarifa za Ziada (Hiari)
Do you have any questions about membership?~Avez-vous des questions concernant l'adhésion ?~Je, una maswali kuhusu uanachama?
Ministry Interests (Optional)~Ministères qui vous intéressent (facultatif)~Huduma Unazopenda (Hiari)
Are you interested in serving or learning more about a ministry? Select any areas that interest you.~Souhaitez-vous servir ou en apprendre davantage sur un ministère ? Sélectionnez les domaines qui vous intéressent.~Je, ungependa kutumikia au kujifunza zaidi kuhusu huduma? Chagua maeneo yanayokuvutia.
Worship and Music~Louange et musique~Ibada na Muziki
Youth Ministry~Ministère des jeunes~Huduma ya Vijana
Children's Ministry~Ministère des enfants~Huduma ya Watoto
Prayer Ministry~Ministère de prière~Huduma ya Maombi
Media and Technology~Médias et technologie~Vyombo vya Habari na Teknolojia
Community Outreach~Service communautaire~Huduma kwa Jamii
Hospitality~Accueil~Ukaribishaji
Bible Study~Étude biblique~Masomo ya Biblia
Still Exploring~Encore en réflexion~Bado Ninachunguza
Ministry availability and participation requirements may vary. Selecting an interest does not automatically enroll you in a ministry.~La disponibilité des ministères et les conditions de participation peuvent varier. Exprimer un intérêt ne vous inscrit pas automatiquement à un ministère.~Upatikanaji wa huduma na masharti ya kushiriki yanaweza kutofautiana. Kuchagua huduma unayopenda hakukuandikishi moja kwa moja katika huduma hiyo.
Preferred Contact Method~Mode de contact préféré~Njia Unayopendelea ya Mawasiliano
Email~E-mail~Barua Pepe
Phone Call~Appel téléphonique~Simu
No Preference~Aucune préférence~Sina Upendeleo
If you prefer a phone call, please provide your phone number.~Si vous préférez un appel téléphonique, veuillez fournir votre numéro de téléphone.~Ikiwa unapendelea kupigiwa simu, tafadhali toa nambari yako ya simu.
Application Acknowledgment~Reconnaissance des conditions de la demande~Uthibitisho wa Masharti ya Ombi
I understand that submitting this application does not automatically confirm my church membership. Membership is subject to the church's membership process. *~Je comprends que soumettre cette demande ne confirme pas automatiquement mon adhésion. L'adhésion est soumise au processus établi par l'église. *~Ninaelewa kuwa kuwasilisha ombi hili hakuthibitishi uanachama wangu moja kwa moja. Uanachama unategemea utaratibu wa kanisa. *
I agree to be contacted by Body of Christ Church regarding my membership application. *~J'accepte que Body of Christ Church me contacte concernant ma demande d'adhésion. *~Ninakubali kuwasiliana na Body of Christ Church kuhusu ombi langu la uanachama. *
I acknowledge the submission of my information through Formspree and have reviewed the church's Privacy Policy. *~Je reconnais que mes informations sont transmises par Formspree et j'ai pris connaissance de la politique de confidentialité de l'église. *~Ninatambua kuwa taarifa zangu zinawasilishwa kupitia Formspree na nimesoma Sera ya Faragha ya kanisa. *
Your application will be submitted through Formspree for review by our church team.~Votre demande sera transmise par Formspree pour être examinée par notre équipe.~Ombi lako litawasilishwa kupitia Formspree ili likaguliwe na timu ya kanisa letu.
Please do not include financial information, government identification numbers, passwords or other highly sensitive personal information.~Veuillez ne pas inclure d'informations financières, de numéros d'identification officiels, de mots de passe ou d'autres informations personnelles hautement sensibles.~Tafadhali usijumuishe taarifa za kifedha, nambari za vitambulisho vya serikali, nywila au taarifa nyingine binafsi nyeti sana.
Read Our Privacy Policy (opens in a new tab)~Lire notre politique de confidentialité (s'ouvre dans un nouvel onglet)~Soma Sera Yetu ya Faragha (inafunguka katika kichupo kipya)
Submit Membership Application~Envoyer la demande d'adhésion~Wasilisha Ombi la Uanachama
What Happens Next?~Que se passe-t-il ensuite ?~Nini Kinafuata?
After submitting your application, our church team can review your information and contact you regarding the next steps.~Après l'envoi de votre demande, notre équipe pourra examiner vos informations et vous contacter au sujet des prochaines étapes.~Baada ya kuwasilisha ombi lako, timu ya kanisa letu inaweza kukagua taarifa zako na kuwasiliana nawe kuhusu hatua zinazofuata.
Please allow time for your application to be reviewed.~Veuillez prévoir un délai pour l'examen de votre demande.~Tafadhali ruhusu muda wa kukagua ombi lako.
Have Questions?~Vous avez des questions ?~Una Maswali?
Speak with our church team if you have questions about becoming a member.~Contactez notre équipe si vous avez des questions concernant l'adhésion.~Zungumza na timu ya kanisa letu ikiwa una maswali kuhusu kuwa mshiriki.
Helpful Information~Informations utiles~Taarifa Muhimu
Frequently Asked Questions~Questions fréquemment posées~Maswali Yanayoulizwa Mara kwa Mara
How do I become a church member?~Comment devenir membre de l'église ?~Ninawezaje Kuwa Mshiriki wa Kanisa?
Attend our church services, submit a membership application, meet with church leadership and complete the church's membership requirements.~Assistez à nos cultes, soumettez une demande d'adhésion, rencontrez les responsables et remplissez les conditions d'adhésion.~Hudhuria ibada zetu, wasilisha ombi la uanachama, kutana na viongozi wa kanisa na ukamilishe masharti ya uanachama.
Do I need to be a member to attend church?~Dois-je être membre pour assister aux cultes ?~Je, Lazima Niwe Mshiriki ili Kuhudhuria Kanisa?
No. Visitors are welcome to attend our worship services without becoming a church member.~Non. Les visiteurs sont les bienvenus à nos cultes sans être membres de l'église.~Hapana. Wageni wanakaribishwa kuhudhuria ibada zetu bila kuwa washiriki wa kanisa.
Is there a membership fee?~Y a-t-il des frais d'adhésion ?~Je, Kuna Ada ya Uanachama?
Please contact our church leadership for information about formal membership requirements.~Veuillez contacter les responsables de notre église pour connaître les conditions officielles d'adhésion.~Tafadhali wasiliana na viongozi wa kanisa letu kuhusu masharti rasmi ya uanachama.
Does submitting an application automatically make me a member?~L'envoi d'une demande fait-il automatiquement de moi un membre ?~Je, Kuwasilisha Ombi Kunanifanya Mshiriki Moja kwa Moja?
No. Submitting an application is an initial step in the membership process. Church leadership will provide guidance regarding the remaining requirements.~Non. L'envoi d'une demande constitue une première étape. Les responsables de l'église vous guideront concernant les conditions restantes.~Hapana. Kuwasilisha ombi ni hatua ya kwanza katika utaratibu wa uanachama. Viongozi wa kanisa watatoa mwongozo kuhusu masharti yaliyobaki.
Do I need to be baptized before becoming a member?~Dois-je être baptisé avant de devenir membre ?~Je, Lazima Nibatizwe Kabla ya Kuwa Mshiriki?
Please speak with a pastor or church leader regarding baptism and church membership requirements.~Veuillez consulter un pasteur ou un responsable concernant le baptême et les conditions d'adhésion.~Tafadhali zungumza na mchungaji au kiongozi wa kanisa kuhusu ubatizo na masharti ya uanachama.
Can I transfer my membership from another church?~Puis-je transférer mon adhésion depuis une autre église ?~Je, Ninaweza Kuhamisha Uanachama Wangu Kutoka Kanisa Lingine?
Contact our church leadership to discuss your previous church membership and any applicable transfer requirements.~Contactez nos responsables pour discuter de votre ancienne adhésion et des conditions de transfert applicables.~Wasiliana na viongozi wa kanisa letu kujadili uanachama wako wa awali na masharti yoyote ya uhamisho yanayohusika.
Can I volunteer before becoming a member?~Puis-je faire du bénévolat avant de devenir membre ?~Je, Ninaweza Kujitolea Kabla ya Kuwa Mshiriki?
Some ministry opportunities may have specific participation requirements. Contact our church team to learn more.~Certaines possibilités de service peuvent avoir des conditions particulières. Contactez notre équipe pour en savoir plus.~Baadhi ya nafasi za huduma zinaweza kuwa na masharti maalum ya kushiriki. Wasiliana na timu ya kanisa letu kujifunza zaidi.
How long does the membership process take?~Combien de temps dure le processus d'adhésion ?~Utaratibu wa Uanachama Unachukua Muda Gani?
The membership timeline may vary. Our church leadership can provide additional information about the process and next steps.~La durée du processus peut varier. Nos responsables peuvent vous renseigner sur la procédure et les prochaines étapes.~Muda wa kupata uanachama unaweza kutofautiana. Viongozi wa kanisa letu wanaweza kutoa taarifa zaidi kuhusu utaratibu na hatua zinazofuata.
How is my application information handled?~Comment les informations de ma demande sont-elles traitées ?~Taarifa za Ombi Langu Zinashughulikiwaje?
Your application is submitted through Formspree for review by our church team.~Votre demande est transmise par Formspree pour être examinée par notre équipe.~Ombi lako linawasilishwa kupitia Formspree ili likaguliwe na timu ya kanisa letu.
Please review our Privacy Policy before submitting personal information.~Veuillez consulter notre politique de confidentialité avant de transmettre des informations personnelles.~Tafadhali soma Sera Yetu ya Faragha kabla ya kuwasilisha taarifa binafsi.
Read Our Privacy Policy~Lire notre politique de confidentialité~Soma Sera Yetu ya Faragha
Who can I contact about membership?~Qui puis-je contacter concernant l'adhésion ?~Ninaweza Kuwasiliana na Nani Kuhusu Uanachama?
Contact our church team through our contact page or email us directly.~Contactez notre équipe depuis notre page de contact ou envoyez-nous directement un e-mail.~Wasiliana na timu ya kanisa letu kupitia ukurasa wa mawasiliano au tutumie barua pepe moja kwa moja.
Breadcrumb~Fil d'Ariane~Njia ya Urambazaji
"""

entries = [
    line.split("~")
    for line in rows.strip().splitlines()
    if line.strip()
]

assert all(len(row) == 3 for row in entries)

languages = ["en", "fr", "sw"]
catalogs = {}

for index, lang in enumerate(languages):

    file = root / f"data/translations/{lang}.json"
    data = json.loads(file.read_text(encoding="utf-8"))

    data["membership"] = {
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


# Prefer membership-specific translations.

for key, value in catalogs["en"]["membership"].items():
    lookup[normalize(value)] = f"membership.{key}"


content = page.read_text(encoding="utf-8")

excluded = {
    "Body of Christ Church",
    "YouTube",
    "English",
    "Français",
    "Kiswahili",
    "▾",
    "©",
    "you@example.com",
    "(605) 555-0123",
    "bodyofchristchurch7@yahoo.com"
}

unmatched = set()
count = 0
attribute_count = 0

pattern = re.compile(
    r'<!--.*?-->|'
    r'<(?P<tag>title|h[1-6]|p|a|li|span|cite|summary|'
    r'time|label|legend|small|option|button|strong)\b'
    r'(?P<attrs>[^>]*)>'
    r'(?P<text>[^<>]+)'
    r'</(?P=tag)>',
    re.DOTALL
)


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


# Translate placeholders and accessibility attributes.

tag_pattern = re.compile(
    r'<!--.*?-->|<[a-zA-Z][^<>]*>',
    re.DOTALL
)


def translate_attributes(match):

    global attribute_count

    tag = match.group()

    if tag.startswith("<!--"):
        return tag

    for attr in ["placeholder", "aria-label", "alt", "title"]:

        marker = f"data-i18n-{attr}"

        if f"{marker}=" in tag:
            continue

        result = re.search(
            rf'\s{attr}="([^"]*)"',
            tag
        )

        if not result:
            continue

        value = normalize(result.group(1))
        key = lookup.get(value)

        if key:
            tag = tag[:-1] + f' {marker}="{key}">'
            attribute_count += 1

        elif value and value not in excluded:
            unmatched.add(f"[{attr}] {value}")

    return tag


content = tag_pattern.sub(translate_attributes, content)


for lang, data in catalogs.items():

    file = root / f"data/translations/{lang}.json"

    file.write_text(
        json.dumps(data, ensure_ascii=False, indent=4) + "\n",
        encoding="utf-8"
    )

    print(f"UPDATED: {file.name}")


page.write_text(content, encoding="utf-8")

print(f"\nTranslation entries: {len(entries)}")
print(f"Text attributes added: {count}")
print(f"Form/accessibility attributes added: {attribute_count}")

if unmatched:

    print("\nRemaining text requiring review:")

    for text in sorted(unmatched):
        print(f" - {text}")

else:
    print("All detected text has been mapped.")

print("\nMembership translation setup complete.")
