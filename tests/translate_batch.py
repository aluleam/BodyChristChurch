#!/usr/bin/env python3
"""Add offline French and Swahili translations without rewriting HTML structure.
Run from the website root, or pass --root PATH. Use --check for a dry run.
The built-in dictionary is for Volunteer, Contact and Plan Your Visit.
Future batches can supply --dictionary FILE (JSON: English -> [French, Swahili])
and --pages PAGE ... . Existing translations are reused when possible.
"""
import argparse
import hashlib
import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

LANGS = ('en', 'fr', 'sw')
PAGES = ('volunteer', 'contact', 'plan-your-visit')
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())
IGNORE = {'script', 'style', 'template', 'noscript'}
ATTRIBUTES = ('alt', 'aria-label', 'placeholder', 'title')
EXCLUDED = {'Body of Christ Church', 'YouTube', 'English', 'Français', 'Kiswahili', '▾', '©', '–', 'you@example.com', '(605) 555-0123', 'bodyofchristchurch7@yahoo.com', '6201 S Lyncrest Ave', 'Sioux Falls, SD 57108'}

TRANSLATIONS = {
  "Faith in Action": [
    "La foi en action",
    "Imani kwa Matendo"
  ],
  "Serve With Purpose": [
    "Servir avec un but",
    "Tumikia kwa Kusudi"
  ],
  "Use your gifts, talents and time to serve God, strengthen our church and make a meaningful difference in our community.": [
    "Utilisez vos dons, vos talents et votre temps pour servir Dieu, fortifier notre église et apporter un changement positif à notre communauté.",
    "Tumia karama, vipaji na muda wako kumtumikia Mungu, kuimarisha kanisa letu na kuleta mabadiliko yenye maana katika jamii yetu."
  ],
  "Explore Opportunities": [
    "Découvrez les possibilités de service",
    "Fahamu Nafasi za Huduma"
  ],
  "Called to Serve": [
    "Appelés à servir",
    "Tumeitwa Kutumikia"
  ],
  "Make a Difference Through Service": [
    "Faire une différence par le service",
    "Leta Mabadiliko Kupitia Huduma"
  ],
  "Volunteering is an opportunity to express your faith through compassion, generosity and service to others.": [
    "Le bénévolat est une occasion d'exprimer votre foi par la compassion, la générosité et le service aux autres.",
    "Kujitolea ni nafasi ya kuonyesha imani yako kupitia huruma, ukarimu na kuwatumikia wengine."
  ],
  "Whether you have years of experience or are just beginning, we encourage you to explore ways to contribute to the life of our church.": [
    "Que vous ayez des années d'expérience ou que vous débutiez, nous vous encourageons à découvrir comment contribuer à la vie de notre église.",
    "Iwe una uzoefu wa miaka mingi au unaanza tu, tunakuhimiza kuchunguza njia za kuchangia maisha ya kanisa letu."
  ],
  "“As every man hath received the gift, even so minister the same one to another, as good stewards of the manifold grace of God.”": [
    "« Que chacun mette au service des autres le don qu'il a reçu, comme un bon intendant des diverses grâces de Dieu. »",
    "“Kila mmoja na aitumie karama aliyopokea kuwahudumia wengine, kama msimamizi mwema wa neema mbalimbali za Mungu.”"
  ],
  "1 Peter 4:10 (KJV)": [
    "1 Pierre 4:10 (traduction)",
    "1 Petro 4:10 (tafsiri)"
  ],
  "Find Your Place": [
    "Trouvez votre place",
    "Pata Nafasi Yako"
  ],
  "Ways to Serve": [
    "Façons de servir",
    "Njia za Kutumikia"
  ],
  "Explore potential volunteer opportunities and contact our church team to learn which positions are currently available.": [
    "Découvrez les possibilités de bénévolat et contactez notre équipe pour connaître les postes actuellement disponibles.",
    "Chunguza nafasi za kujitolea na uwasiliane na timu ya kanisa letu kujua nafasi zinazopatikana kwa sasa."
  ],
  "Worship and Music": [
    "Louange et musique",
    "Ibada na Muziki"
  ],
  "Support congregational worship through music and praise.": [
    "Soutenir le culte de l'assemblée par la musique et la louange.",
    "Kusaidia ibada ya kusanyiko kupitia muziki na sifa."
  ],
  "Choir and singing": [
    "Chorale et chant",
    "Kwaya na Uimbaji"
  ],
  "Musical instruments": [
    "Instruments de musique",
    "Vyombo vya Muziki"
  ],
  "Worship preparation": [
    "Préparation du culte",
    "Maandalizi ya Ibada"
  ],
  "Express Interest": [
    "Manifester votre intérêt",
    "Onyesha Nia Yako"
  ],
  "Media and Technology": [
    "Médias et technologie",
    "Vyombo vya Habari na Teknolojia"
  ],
  "Help share the Gospel through technology and digital communications.": [
    "Aider à partager l'Évangile par la technologie et les communications numériques.",
    "Saidia kueneza Injili kupitia teknolojia na mawasiliano ya kidijitali."
  ],
  "Audio and sound systems": [
    "Audio et systèmes de sonorisation",
    "Sauti na Mifumo ya Sauti"
  ],
  "Livestream production": [
    "Production de diffusions en direct",
    "Utayarishaji wa Matangazo Mubashara"
  ],
  "Photography and video": [
    "Photographie et vidéo",
    "Upigaji Picha na Video"
  ],
  "Website administration": [
    "Administration du site web",
    "Usimamizi wa Tovuti"
  ],
  "Technical support": [
    "Assistance technique",
    "Msaada wa Kiufundi"
  ],
  "Hospitality and Ushering": [
    "Accueil et placement",
    "Ukaribishaji na Uelekezaji wa Wageni"
  ],
  "Help create a welcoming environment for church members and visitors.": [
    "Aider à créer un environnement accueillant pour les membres et les visiteurs.",
    "Saidia kuunda mazingira ya ukaribishaji kwa washiriki wa kanisa na wageni."
  ],
  "Welcoming visitors": [
    "Accueil des visiteurs",
    "Kuwakaribisha Wageni"
  ],
  "Ushering and seating assistance": [
    "Accueil et aide au placement",
    "Kuwaelekeza Wageni na Kuwasaidia Kupata Viti"
  ],
  "Fellowship support": [
    "Soutien à la communion fraternelle",
    "Msaada wa Ushirika"
  ],
  "Children and Youth Ministry": [
    "Ministère des enfants et des jeunes",
    "Huduma ya Watoto na Vijana"
  ],
  "Support the spiritual development of children and young people.": [
    "Soutenir le développement spirituel des enfants et des jeunes.",
    "Saidia ukuaji wa kiroho wa watoto na vijana."
  ],
  "Bible study assistance": [
    "Assistance aux études bibliques",
    "Msaada katika Masomo ya Biblia"
  ],
  "Youth activities": [
    "Activités des jeunes",
    "Shughuli za Vijana"
  ],
  "Educational support": [
    "Soutien éducatif",
    "Msaada wa Kielimu"
  ],
  "Christian mentorship": [
    "Mentorat chrétien",
    "Malezi ya Kikristo"
  ],
  "Subject to applicable safeguarding, screening and training requirements.": [
    "Sous réserve des exigences applicables de protection, de vérification et de formation.",
    "Inategemea masharti yanayohusika ya ulinzi, uchunguzi na mafunzo."
  ],
  "Community Outreach": [
    "Service communautaire",
    "Huduma kwa Jamii"
  ],
  "Demonstrate Christian love through community engagement and service.": [
    "Manifester l'amour chrétien par l'engagement communautaire et le service.",
    "Onyesha upendo wa Kikristo kupitia ushiriki na huduma kwa jamii."
  ],
  "Community service projects": [
    "Projets de service communautaire",
    "Miradi ya Huduma kwa Jamii"
  ],
  "Supporting families": [
    "Soutien aux familles",
    "Kusaidia Familia"
  ],
  "Outreach activities": [
    "Activités de sensibilisation",
    "Shughuli za Kufikia Jamii"
  ],
  "Evangelism support": [
    "Soutien à l'évangélisation",
    "Msaada wa Uinjilisti"
  ],
  "Prayer Ministry": [
    "Ministère de prière",
    "Huduma ya Maombi"
  ],
  "Encourage spiritual growth through prayer and Christian fellowship.": [
    "Encourager la croissance spirituelle par la prière et la communion fraternelle.",
    "Himiza ukuaji wa kiroho kupitia maombi na ushirika wa Kikristo."
  ],
  "Corporate prayer": [
    "Prière collective",
    "Maombi ya Pamoja"
  ],
  "Intercessory prayer": [
    "Prière d'intercession",
    "Maombi ya Maombezi"
  ],
  "Prayer meeting support": [
    "Soutien aux réunions de prière",
    "Msaada katika Mikutano ya Maombi"
  ],
  "Church Administration": [
    "Administration de l'église",
    "Usimamizi wa Kanisa"
  ],
  "Assist with the organization and coordination of church activities.": [
    "Aider à organiser et à coordonner les activités de l'église.",
    "Saidia kupanga na kuratibu shughuli za kanisa."
  ],
  "Administrative assistance": [
    "Assistance administrative",
    "Msaada wa Kiutawala"
  ],
  "Church communications": [
    "Communications de l'église",
    "Mawasiliano ya Kanisa"
  ],
  "Document preparation": [
    "Préparation de documents",
    "Maandalizi ya Nyaraka"
  ],
  "Event coordination": [
    "Coordination des événements",
    "Uratibu wa Matukio"
  ],
  "Events and Facilities": [
    "Événements et installations",
    "Matukio na Vifaa vya Kanisa"
  ],
  "Support church gatherings, celebrations and special activities.": [
    "Soutenir les rassemblements, les célébrations et les activités spéciales de l'église.",
    "Saidia mikutano, sherehe na shughuli maalum za kanisa."
  ],
  "Event preparation": [
    "Préparation des événements",
    "Maandalizi ya Matukio"
  ],
  "Setup and cleanup": [
    "Installation et nettoyage",
    "Kupanga na Kusafisha"
  ],
  "Decoration assistance": [
    "Aide à la décoration",
    "Msaada wa Mapambo"
  ],
  "Logistical support": [
    "Soutien logistique",
    "Msaada wa Vifaa na Mipango"
  ],
  "Growing Through Service": [
    "Grandir par le service",
    "Kukua Kupitia Huduma"
  ],
  "Why Volunteer?": [
    "Pourquoi faire du bénévolat ?",
    "Kwa Nini Ujitolee?"
  ],
  "Spiritual Growth": [
    "Croissance spirituelle",
    "Ukuaji wa Kiroho"
  ],
  "Strengthen your faith through practical service.": [
    "Fortifiez votre foi par le service concret.",
    "Imarisha imani yako kupitia huduma kwa vitendo."
  ],
  "Build Relationships": [
    "Créer des liens",
    "Jenga Mahusiano"
  ],
  "Connect with others through Christian fellowship.": [
    "Créez des liens avec les autres par la communion fraternelle.",
    "Ungana na wengine kupitia ushirika wa Kikristo."
  ],
  "Develop Your Gifts": [
    "Développer vos dons",
    "Kuza Karama Zako"
  ],
  "Discover and develop your talents and abilities.": [
    "Découvrez et développez vos talents et vos capacités.",
    "Tambua na kuza vipaji na uwezo wako."
  ],
  "Serve Your Community": [
    "Servir votre communauté",
    "Hudumia Jamii Yako"
  ],
  "Make a meaningful difference in the lives of others.": [
    "Apportez un changement positif dans la vie des autres.",
    "Leta mabadiliko yenye maana katika maisha ya wengine."
  ],
  "Gain Experience": [
    "Acquérir de l'expérience",
    "Pata Uzoefu"
  ],
  "Develop practical skills and leadership abilities.": [
    "Développez des compétences pratiques et des capacités de responsable.",
    "Kuza ujuzi wa vitendo na uwezo wa uongozi."
  ],
  "Strengthen the Church": [
    "Fortifier l'église",
    "Imarisha Kanisa"
  ],
  "Contribute to the mission and activities of the church.": [
    "Contribuez à la mission et aux activités de l'église.",
    "Changia utume na shughuli za kanisa."
  ],
  "Take the Next Step": [
    "Passez à l'étape suivante",
    "Chukua Hatua Inayofuata"
  ],
  "How to Become a Volunteer": [
    "Comment devenir bénévole",
    "Jinsi ya Kujitolea"
  ],
  "Identify areas of service that match your interests and abilities.": [
    "Identifiez les domaines de service qui correspondent à vos intérêts et à vos capacités.",
    "Tambua maeneo ya huduma yanayolingana na mambo unayopenda na uwezo wako."
  ],
  "Express Your Interest": [
    "Exprimez votre intérêt",
    "Onyesha Nia Yako"
  ],
  "Contact our church team and indicate how you would like to serve.": [
    "Contactez notre équipe et indiquez comment vous souhaitez servir.",
    "Wasiliana na timu ya kanisa letu na eleza jinsi ungependa kutumikia."
  ],
  "Meet With Ministry Leadership": [
    "Rencontrez les responsables des ministères",
    "Kutana na Viongozi wa Huduma"
  ],
  "Discuss available opportunities, responsibilities and your availability.": [
    "Discutez des possibilités disponibles, des responsabilités et de vos disponibilités.",
    "Jadili nafasi zilizopo, majukumu na muda unaopatikana."
  ],
  "Complete Required Preparation": [
    "Effectuez la préparation requise",
    "Kamilisha Maandalizi Yanayohitajika"
  ],
  "Complete any applicable orientation, training or screening requirements.": [
    "Effectuez les séances d'orientation, les formations ou les vérifications requises.",
    "Kamilisha utambulisho, mafunzo au uchunguzi wowote unaohitajika."
  ],
  "Begin Serving": [
    "Commencez à servir",
    "Anza Kutumikia"
  ],
  "Once approved, work with ministry leadership to begin volunteering.": [
    "Une fois approuvé, collaborez avec les responsables des ministères pour commencer votre bénévolat.",
    "Baada ya kuidhinishwa, shirikiana na viongozi wa huduma ili kuanza kujitolea."
  ],
  "Serving Responsibly": [
    "Servir de manière responsable",
    "Kutumikia kwa Uwajibikaji"
  ],
  "Volunteer Expectations": [
    "Attentes envers les bénévoles",
    "Matarajio kwa Wajitoleaji"
  ],
  "Treat church members and visitors with dignity and respect.": [
    "Traitez les membres et les visiteurs avec dignité et respect.",
    "Watendee washiriki wa kanisa na wageni kwa hadhi na heshima."
  ],
  "Communicate honestly and responsibly with ministry leadership.": [
    "Communiquez honnêtement et de manière responsable avec les responsables des ministères.",
    "Wasiliana kwa uaminifu na uwajibikaji na viongozi wa huduma."
  ],
  "Respect personal information and confidentiality.": [
    "Respectez les informations personnelles et leur confidentialité.",
    "Heshimu taarifa binafsi na usiri wake."
  ],
  "Follow applicable church policies and safety procedures.": [
    "Respectez les règles de l'église et les procédures de sécurité applicables.",
    "Fuata sera za kanisa na taratibu za usalama zinazohusika."
  ],
  "Complete agreed responsibilities faithfully and communicate availability.": [
    "Remplissez fidèlement les responsabilités convenues et communiquez vos disponibilités.",
    "Timiza majukumu mliyokubaliana kwa uaminifu na toa taarifa kuhusu muda unaopatikana."
  ],
  "Follow safeguarding requirements when working with children or vulnerable individuals.": [
    "Respectez les exigences de protection lorsque vous travaillez avec des enfants ou des personnes vulnérables.",
    "Fuata masharti ya ulinzi unapofanya kazi na watoto au watu walio katika mazingira hatarishi."
  ],
  "Serve with humility, compassion and integrity.": [
    "Servez avec humilité, compassion et intégrité.",
    "Tumikia kwa unyenyekevu, huruma na uadilifu."
  ],
  "Safety and Safeguarding": [
    "Sécurité et protection des personnes",
    "Usalama na Ulinzi"
  ],
  "Certain volunteer roles may require additional screening, training or approval from church leadership.": [
    "Certains rôles bénévoles peuvent nécessiter des vérifications supplémentaires, une formation ou l'approbation des responsables de l'église.",
    "Baadhi ya majukumu ya kujitolea yanaweza kuhitaji uchunguzi zaidi, mafunzo au idhini ya viongozi wa kanisa."
  ],
  "Please do not submit identification documents, background check information or confidential records through our general online contact form.": [
    "Veuillez ne pas transmettre de pièces d'identité, d'informations sur les vérifications d'antécédents ou de dossiers confidentiels par notre formulaire général de contact en ligne.",
    "Tafadhali usitume nyaraka za utambulisho, taarifa za uchunguzi wa historia binafsi au rekodi za siri kupitia fomu yetu ya jumla ya mawasiliano mtandaoni."
  ],
  "Contact church leadership for information about applicable requirements.": [
    "Contactez les responsables de l'église pour connaître les exigences applicables.",
    "Wasiliana na viongozi wa kanisa kupata taarifa kuhusu masharti yanayohusika."
  ],
  "Contact Church Leadership": [
    "Contacter les responsables de l'église",
    "Wasiliana na Viongozi wa Kanisa"
  ],
  "Your Gifts Matter": [
    "Vos dons comptent",
    "Karama Zako ni Muhimu"
  ],
  "Interested in Volunteering?": [
    "Le bénévolat vous intéresse ?",
    "Ungependa Kujitolea?"
  ],
  "Let us know which ministry you are interested in and how you would like to contribute.": [
    "Indiquez-nous le ministère qui vous intéresse et comment vous souhaitez contribuer.",
    "Tuambie huduma inayokuvutia na jinsi ungependa kuchangia."
  ],
  "Volunteer Interest Inquiry": [
    "Demande d'information sur le bénévolat",
    "Ombi la Taarifa kuhusu Kujitolea"
  ],
  "Use our contact form and select Volunteer Opportunities as your reason for contacting us.": [
    "Utilisez notre formulaire de contact et sélectionnez « Possibilités de bénévolat » comme motif de contact.",
    "Tumia fomu yetu ya mawasiliano na uchague “Nafasi za Kujitolea” kama sababu ya kuwasiliana nasi."
  ],
  "You may include:": [
    "Vous pouvez indiquer :",
    "Unaweza Kujumuisha:"
  ],
  "Your preferred area of service": [
    "Votre domaine de service préféré",
    "Eneo la huduma unalopendelea"
  ],
  "Your relevant skills or experience": [
    "Vos compétences ou votre expérience pertinentes",
    "Ujuzi au uzoefu wako unaofaa"
  ],
  "Your general availability": [
    "Vos disponibilités générales",
    "Muda wako unaopatikana kwa ujumla"
  ],
  "Questions about volunteering": [
    "Vos questions sur le bénévolat",
    "Maswali kuhusu kujitolea"
  ],
  "Submit Volunteer Inquiry": [
    "Envoyer une demande de bénévolat",
    "Wasilisha Ombi la Kujitolea"
  ],
  "Submitting an inquiry does not automatically approve a volunteer position. Our church team will provide information about next steps.": [
    "L'envoi d'une demande ne garantit pas automatiquement l'approbation d'un poste bénévole. Notre équipe vous informera des prochaines étapes.",
    "Kuwasilisha ombi hakuidhinishi moja kwa moja nafasi ya kujitolea. Timu ya kanisa letu itatoa taarifa kuhusu hatua zinazofuata."
  ],
  "Please review our": [
    "Veuillez consulter notre",
    "Tafadhali soma"
  ],
  "Privacy Policy": [
    "Politique de confidentialité",
    "Sera ya Faragha"
  ],
  "before submitting personal information.": [
    "avant de transmettre des informations personnelles.",
    "kabla ya kuwasilisha taarifa binafsi."
  ],
  "Frequently Asked Questions": [
    "Questions fréquemment posées",
    "Maswali Yanayoulizwa Mara kwa Mara"
  ],
  "Do I need previous volunteer experience?": [
    "Ai-je besoin d'une expérience préalable en bénévolat ?",
    "Je, ninahitaji uzoefu wa awali wa kujitolea?"
  ],
  "Experience requirements vary depending on the volunteer role. Contact our team to learn more.": [
    "Les exigences d'expérience varient selon le rôle. Contactez notre équipe pour en savoir plus.",
    "Mahitaji ya uzoefu yanatofautiana kulingana na jukumu. Wasiliana na timu yetu kujifunza zaidi."
  ],
  "Do I need to be a church member?": [
    "Dois-je être membre de l'église ?",
    "Je, lazima niwe mshiriki wa kanisa?"
  ],
  "Membership requirements may depend on the responsibilities of the role.": [
    "Les conditions d'adhésion peuvent dépendre des responsabilités du rôle.",
    "Masharti ya uanachama yanaweza kutegemea majukumu ya nafasi hiyo."
  ],
  "Learn About Membership": [
    "En savoir plus sur l'adhésion",
    "Fahamu Kuhusu Uanachama"
  ],
  "Can I volunteer in multiple ministries?": [
    "Puis-je faire du bénévolat dans plusieurs ministères ?",
    "Je, ninaweza kujitolea katika huduma nyingi?"
  ],
  "Discuss your interests and availability with ministry leadership.": [
    "Discutez de vos intérêts et de vos disponibilités avec les responsables des ministères.",
    "Jadili mambo unayopenda na muda unaopatikana na viongozi wa huduma."
  ],
  "Can young people volunteer?": [
    "Les jeunes peuvent-ils faire du bénévolat ?",
    "Je, vijana wanaweza kujitolea?"
  ],
  "Age requirements and supervision arrangements depend on the activity. Parents or guardians should contact our church team for information.": [
    "Les conditions d'âge et de supervision dépendent de l'activité. Les parents ou tuteurs doivent contacter notre équipe pour obtenir des informations.",
    "Masharti ya umri na usimamizi yanategemea shughuli. Wazazi au walezi wanapaswa kuwasiliana na timu ya kanisa letu kupata taarifa."
  ],
  "How much time do I need to commit?": [
    "Combien de temps dois-je consacrer au bénévolat ?",
    "Ninahitaji kutenga muda gani?"
  ],
  "Time commitments vary depending on the ministry and its responsibilities.": [
    "Le temps à consacrer varie selon le ministère et ses responsabilités.",
    "Muda unaohitajika unatofautiana kulingana na huduma na majukumu yake."
  ],
  "Will I receive training?": [
    "Vais-je recevoir une formation ?",
    "Je, nitapata mafunzo?"
  ],
  "Some volunteer roles may require orientation or specific training before beginning service.": [
    "Certains rôles bénévoles peuvent nécessiter une orientation ou une formation spécifique avant de commencer.",
    "Baadhi ya majukumu ya kujitolea yanaweza kuhitaji utambulisho au mafunzo maalum kabla ya kuanza huduma."
  ],
  "How can I contact the volunteer team?": [
    "Comment contacter l'équipe des bénévoles ?",
    "Ninawezaje kuwasiliana na timu ya wajitoleaji?"
  ],
  "Visit our contact page to inquire about available volunteer opportunities.": [
    "Consultez notre page de contact pour vous renseigner sur les possibilités de bénévolat disponibles.",
    "Tembelea ukurasa wetu wa mawasiliano kuuliza kuhusu nafasi za kujitolea zilizopo."
  ],
  "Serve With Love": [
    "Servir avec amour",
    "Kutumikia kwa Upendo"
  ],
  "Be Part of Something Meaningful": [
    "Faites partie de quelque chose qui a du sens",
    "Kuwa Sehemu ya Jambo Lenye Maana"
  ],
  "“And let us not be weary in well doing: for in due season we shall reap, if we faint not.”": [
    "« Ne nous lassons pas de faire le bien, car nous moissonnerons au temps convenable, si nous ne nous relâchons pas. »",
    "“Tusichoke kutenda mema, kwa maana tutavuna kwa wakati wake, tusipokata tamaa.”"
  ],
  "Galatians 6:9 (KJV)": [
    "Galates 6:9 (traduction)",
    "Wagalatia 6:9 (tafsiri)"
  ],
  "Explore Ministries": [
    "Découvrez les ministères",
    "Fahamu Huduma Zetu"
  ],
  "Contact Us | Body of Christ Church": [
    "Nous contacter | Body of Christ Church",
    "Wasiliana Nasi | Body of Christ Church"
  ],
  "Connect With Us": [
    "Prenez contact avec nous",
    "Wasiliana Nasi"
  ],
  "We'd Love to Hear From You": [
    "Nous aimerions avoir de vos nouvelles",
    "Tungependa Kusikia Kutoka Kwako"
  ],
  "Whether you have a question, need prayer or want to learn more about our church, we are here to help.": [
    "Que vous ayez une question, besoin de prière ou envie de mieux connaître notre église, nous sommes là pour vous aider.",
    "Iwe una swali, unahitaji maombi au unataka kufahamu zaidi kuhusu kanisa letu, tupo hapa kukusaidia."
  ],
  "Send a Message": [
    "Envoyer un message",
    "Tuma Ujumbe"
  ],
  "Get Directions": [
    "Obtenir un itinéraire",
    "Pata Maelekezo"
  ],
  "Breadcrumb": [
    "Fil d'Ariane",
    "Njia ya Urambazaji"
  ],
  "Get in Touch": [
    "Prenez contact",
    "Wasiliana Nasi"
  ],
  "How Can We Help You?": [
    "Comment pouvons-nous vous aider ?",
    "Tunawezaje Kukusaidia?"
  ],
  "Choose the best way to connect with our church community.": [
    "Choisissez la meilleure façon de prendre contact avec notre communauté.",
    "Chagua njia bora ya kuwasiliana na jumuiya ya kanisa letu."
  ],
  "General Inquiries": [
    "Demandes générales",
    "Maswali ya Jumla"
  ],
  "Have a question about our church, worship services or ministries? Send us a message.": [
    "Vous avez une question sur notre église, nos cultes ou nos ministères ? Envoyez-nous un message.",
    "Una swali kuhusu kanisa letu, ibada au huduma? Tutumie ujumbe."
  ],
  "Prayer Requests": [
    "Demandes de prière",
    "Maombi ya Maombezi"
  ],
  "Let us know how we can pray for you and your family.": [
    "Dites-nous comment nous pouvons prier pour vous et votre famille.",
    "Tuambie jinsi tunavyoweza kukuombea wewe na familia yako."
  ],
  "Request Prayer": [
    "Demander une prière",
    "Omba Maombezi"
  ],
  "Speak With a Pastor": [
    "Parler avec un pasteur",
    "Zungumza na Mchungaji"
  ],
  "Reach out to request a conversation, spiritual guidance or a pastoral appointment.": [
    "Contactez-nous pour demander un entretien, un accompagnement spirituel ou un rendez-vous pastoral.",
    "Wasiliana nasi kuomba mazungumzo, mwongozo wa kiroho au miadi na mchungaji."
  ],
  "Request an Appointment": [
    "Demander un rendez-vous",
    "Omba Miadi"
  ],
  "Church Membership": [
    "Adhésion à l'église",
    "Uanachama wa Kanisa"
  ],
  "Learn how you can become a member of our church family.": [
    "Découvrez comment devenir membre de notre famille ecclésiale.",
    "Fahamu jinsi ya kuwa mshiriki wa familia ya kanisa letu."
  ],
  "Become a Member": [
    "Devenir membre",
    "Kuwa Mshiriki"
  ],
  "Volunteer Opportunities": [
    "Possibilités de bénévolat",
    "Nafasi za Kujitolea"
  ],
  "Discover opportunities to serve our church and community using your gifts and talents.": [
    "Découvrez comment servir notre église et notre communauté grâce à vos dons et talents.",
    "Tambua nafasi za kulitumikia kanisa letu na jamii kwa kutumia karama na vipaji vyako."
  ],
  "Events and Activities": [
    "Événements et activités",
    "Matukio na Shughuli"
  ],
  "Find information about upcoming events, conferences and church gatherings.": [
    "Trouvez des informations sur les prochains événements, conférences et rassemblements de l'église.",
    "Pata taarifa kuhusu matukio yajayo, makongamano na mikutano ya kanisa."
  ],
  "View Events": [
    "Voir les événements",
    "Tazama Matukio"
  ],
  "Send Us a Message": [
    "Envoyez-nous un message",
    "Tutumie Ujumbe"
  ],
  "Let's Connect": [
    "Prenons contact",
    "Tuwasiliane"
  ],
  "Complete the form below to contact our church team.": [
    "Remplissez le formulaire ci-dessous pour contacter notre équipe.",
    "Jaza fomu hapa chini ili kuwasiliana na timu ya kanisa letu."
  ],
  "Fields marked with an asterisk (*) are required.": [
    "Les champs marqués d'un astérisque (*) sont obligatoires.",
    "Sehemu zilizo na alama ya nyota (*) ni za lazima."
  ],
  "Your Information": [
    "Vos informations",
    "Taarifa Zako"
  ],
  "First Name *": [
    "Prénom *",
    "Jina la Kwanza *"
  ],
  "Enter your first name": [
    "Saisissez votre prénom",
    "Weka jina lako la kwanza"
  ],
  "Last Name": [
    "Nom de famille",
    "Jina la Ukoo"
  ],
  "Enter your last name": [
    "Saisissez votre nom de famille",
    "Weka jina lako la ukoo"
  ],
  "Email Address *": [
    "Adresse e-mail *",
    "Anwani ya Barua Pepe *"
  ],
  "Phone Number (Optional)": [
    "Numéro de téléphone (facultatif)",
    "Nambari ya Simu (Hiari)"
  ],
  "How Can We Help?": [
    "Comment pouvons-nous vous aider ?",
    "Tunawezaje Kukusaidia?"
  ],
  "Reason for Contact *": [
    "Motif de contact *",
    "Sababu ya Kuwasiliana *"
  ],
  "Select a reason": [
    "Sélectionnez un motif",
    "Chagua Sababu"
  ],
  "General Inquiry": [
    "Demande générale",
    "Swali la Jumla"
  ],
  "Prayer Request": [
    "Demande de prière",
    "Ombi la Maombezi"
  ],
  "Pastoral Appointment": [
    "Rendez-vous pastoral",
    "Miadi na Mchungaji"
  ],
  "Spiritual Guidance": [
    "Accompagnement spirituel",
    "Mwongozo wa Kiroho"
  ],
  "First-Time Visitor": [
    "Première visite",
    "Mgeni wa Mara ya Kwanza"
  ],
  "Youth Ministry": [
    "Ministère des jeunes",
    "Huduma ya Vijana"
  ],
  "Music Ministry": [
    "Ministère de musique",
    "Huduma ya Muziki"
  ],
  "Family Ministry": [
    "Ministère des familles",
    "Huduma ya Familia"
  ],
  "Events and Conferences": [
    "Événements et conférences",
    "Matukio na Makongamano"
  ],
  "Donations and Giving": [
    "Dons et générosité",
    "Michango na Utoaji"
  ],
  "Website Support": [
    "Assistance du site web",
    "Msaada wa Tovuti"
  ],
  "Other": [
    "Autre",
    "Nyingine"
  ],
  "Subject": [
    "Objet",
    "Mada"
  ],
  "What is your message about?": [
    "Quel est le sujet de votre message ?",
    "Ujumbe wako unahusu nini?"
  ],
  "Your Message *": [
    "Votre message *",
    "Ujumbe Wako *"
  ],
  "Write your message here...": [
    "Écrivez votre message ici...",
    "Andika ujumbe wako hapa..."
  ],
  "Maximum 5,000 characters. Please avoid including sensitive personal or financial information.": [
    "Maximum 5 000 caractères. Veuillez éviter d'inclure des informations personnelles ou financières sensibles.",
    "Herufi zisizozidi 5,000. Tafadhali epuka kujumuisha taarifa binafsi au za kifedha zilizo nyeti."
  ],
  "Preferred Contact Method": [
    "Mode de contact préféré",
    "Njia Unayopendelea ya Mawasiliano"
  ],
  "Email": [
    "E-mail",
    "Barua Pepe"
  ],
  "Phone Call": [
    "Appel téléphonique",
    "Simu"
  ],
  "No Preference": [
    "Aucune préférence",
    "Sina Upendeleo"
  ],
  "No Response Needed": [
    "Aucune réponse nécessaire",
    "Sihitaji Jibu"
  ],
  "If you prefer a phone call, please provide your phone number.": [
    "Si vous préférez un appel téléphonique, veuillez fournir votre numéro de téléphone.",
    "Ikiwa unapendelea kupigiwa simu, tafadhali toa nambari yako ya simu."
  ],
  "Your message will be submitted through Formspree and sent to our church team.": [
    "Votre message sera transmis par Formspree et envoyé à notre équipe.",
    "Ujumbe wako utawasilishwa kupitia Formspree na kutumwa kwa timu ya kanisa letu."
  ],
  "before submitting.": [
    "avant l'envoi.",
    "kabla ya kuwasilisha."
  ],
  "Send Message": [
    "Envoyer le message",
    "Tuma Ujumbe"
  ],
  "Email Us": [
    "Écrivez-nous",
    "Tutumie Barua Pepe"
  ],
  "You can also reach us directly by email.": [
    "Vous pouvez aussi nous joindre directement par e-mail.",
    "Unaweza pia kuwasiliana nasi moja kwa moja kwa barua pepe."
  ],
  "Follow Us": [
    "Suivez-nous",
    "Tufuate"
  ],
  "Stay connected through our online worship services and church activities.": [
    "Restez en contact grâce à nos cultes en ligne et à nos activités.",
    "Endelea kuwasiliana nasi kupitia ibada zetu mtandaoni na shughuli za kanisa."
  ],
  "You Are Not Alone": [
    "Vous n'êtes pas seul",
    "Hauko Peke Yako"
  ],
  "How Can We Pray for You?": [
    "Comment pouvons-nous prier pour vous ?",
    "Tunawezaje Kukuombea?"
  ],
  "Whether you are celebrating a blessing, facing a difficult season or seeking spiritual encouragement, we would be honored to pray with you.": [
    "Que vous célébriez une bénédiction, traversiez une période difficile ou recherchiez un encouragement spirituel, nous serions honorés de prier avec vous.",
    "Iwe unasherehekea baraka, unapitia kipindi kigumu au unatafuta faraja ya kiroho, tutafurahi kuomba pamoja nawe."
  ],
  "“Pray one for another, that ye may be healed.”": [
    "« Priez les uns pour les autres, afin que vous soyez guéris. »",
    "“Ombeaneni, mpate kuponywa.”"
  ],
  "James 5:16 (KJV)": [
    "Jacques 5:16 (traduction)",
    "Yakobo 5:16 (tafsiri)"
  ],
  "Select Prayer Request in the contact form and share only what you are comfortable submitting online.": [
    "Sélectionnez « Demande de prière » dans le formulaire et partagez uniquement les informations que vous acceptez de transmettre en ligne.",
    "Chagua “Ombi la Maombezi” katika fomu ya mawasiliano na toa taarifa ambazo uko tayari kuwasilisha mtandaoni pekee."
  ],
  "Submit a Prayer Request": [
    "Envoyer une demande de prière",
    "Wasilisha Ombi la Maombezi"
  ],
  "Come Visit Us": [
    "Venez nous rendre visite",
    "Njoo Ututembelee"
  ],
  "Find Our Church": [
    "Trouver notre église",
    "Pata Kanisa Letu"
  ],
  "We look forward to welcoming you to our Sunday worship service.": [
    "Nous serons heureux de vous accueillir à notre culte du dimanche.",
    "Tunatarajia kukukaribisha katika ibada yetu ya Jumapili."
  ],
  "We meet at Oak Hills Baptist Church.": [
    "Nous nous réunissons à Oak Hills Baptist Church.",
    "Tunakusanyika katika Oak Hills Baptist Church."
  ],
  "United States": [
    "États-Unis",
    "Marekani"
  ],
  "Open Google Maps": [
    "Ouvrir Google Maps",
    "Fungua Google Maps"
  ],
  "Service Updates": [
    "Informations sur les cultes",
    "Taarifa za Ibada"
  ],
  "Body of Christ Church location in Sioux Falls": [
    "Emplacement de Body of Christ Church à Sioux Falls",
    "Mahali pa Body of Christ Church katika Sioux Falls"
  ],
  "Helpful Information": [
    "Informations utiles",
    "Taarifa Muhimu"
  ],
  "Can I attend church without being a member?": [
    "Puis-je assister au culte sans être membre ?",
    "Je, ninaweza kuhudhuria kanisa bila kuwa mshiriki?"
  ],
  "Yes. Visitors are welcome to join our worship services.": [
    "Oui. Les visiteurs sont les bienvenus à nos cultes.",
    "Ndiyo. Wageni wanakaribishwa kushiriki katika ibada zetu."
  ],
  "How can I request prayer?": [
    "Comment demander une prière ?",
    "Ninawezaje kuomba maombezi?"
  ],
  "Complete our contact form and select Prayer Request as your reason for contacting us.": [
    "Remplissez notre formulaire et sélectionnez « Demande de prière » comme motif de contact.",
    "Jaza fomu yetu ya mawasiliano na uchague “Ombi la Maombezi” kama sababu ya kuwasiliana nasi."
  ],
  "How do I become a church member?": [
    "Comment devenir membre de l'église ?",
    "Ninawezaje kuwa mshiriki wa kanisa?"
  ],
  "Visit our membership registration page to learn more about joining our church family.": [
    "Consultez notre page d'inscription pour en savoir plus sur l'adhésion à notre famille ecclésiale.",
    "Tembelea ukurasa wetu wa usajili wa uanachama ili kujifunza zaidi kuhusu kujiunga na familia ya kanisa letu."
  ],
  "Membership Registration": [
    "Inscription des membres",
    "Usajili wa Uanachama"
  ],
  "Can I request a meeting with a pastor?": [
    "Puis-je demander un rendez-vous avec un pasteur ?",
    "Je, ninaweza kuomba miadi na mchungaji?"
  ],
  "Yes. Select Pastoral Appointment in the contact form and include your preferred availability.": [
    "Oui. Sélectionnez « Rendez-vous pastoral » dans le formulaire et indiquez vos disponibilités.",
    "Ndiyo. Chagua “Miadi na Mchungaji” katika fomu ya mawasiliano na eleza muda unaopendelea."
  ],
  "Appointment requests are subject to confirmation.": [
    "Les demandes de rendez-vous sont soumises à confirmation.",
    "Maombi ya miadi yanahitaji kuthibitishwa."
  ],
  "How can I volunteer?": [
    "Comment faire du bénévolat ?",
    "Ninawezaje kujitolea?"
  ],
  "Select Volunteer Opportunities in the contact form and tell us how you would like to serve.": [
    "Sélectionnez « Possibilités de bénévolat » dans le formulaire et indiquez comment vous souhaitez servir.",
    "Chagua “Nafasi za Kujitolea” katika fomu ya mawasiliano na tuambie jinsi ungependa kutumikia."
  ],
  "Can I watch services online?": [
    "Puis-je regarder les cultes en ligne ?",
    "Je, ninaweza kutazama ibada mtandaoni?"
  ],
  "Visit our livestream page to find available online services.": [
    "Consultez notre page de diffusion en direct pour découvrir les cultes disponibles en ligne.",
    "Tembelea ukurasa wetu wa matangazo mubashara ili kupata ibada zinazopatikana mtandaoni."
  ],
  "What time does Sunday worship begin?": [
    "À quelle heure commence le culte du dimanche ?",
    "Ibada ya Jumapili inaanza saa ngapi?"
  ],
  "Our regular Sunday worship begins at 1:00 PM and ends at 4:00 PM Central Time.": [
    "Notre culte habituel du dimanche commence à 13 h et se termine à 16 h, heure du Centre des États-Unis.",
    "Ibada yetu ya kawaida ya Jumapili inaanza 13:00 na kumalizika 16:00 kwa saa za eneo la Kati la Marekani."
  ],
  "Check Schedule Changes": [
    "Consulter les changements d'horaires",
    "Angalia Mabadiliko ya Ratiba"
  ],
  "Plan Your Visit | Body of Christ Church": [
    "Planifiez votre visite | Body of Christ Church",
    "Panga Ziara Yako | Body of Christ Church"
  ],
  "You Are Welcome Here": [
    "Vous êtes les bienvenus ici",
    "Unakaribishwa Hapa"
  ],
  "Whether you are new to Christianity, looking for a church home or visiting Sioux Falls, we would love to welcome you to Body of Christ Church.": [
    "Que vous découvriez le christianisme, recherchiez une église ou visitiez Sioux Falls, nous serions heureux de vous accueillir à Body of Christ Church.",
    "Iwe wewe ni mpya katika Ukristo, unatafuta kanisa la kushiriki au unatembelea Sioux Falls, tungependa kukukaribisha katika Body of Christ Church."
  ],
  "Service Information": [
    "Informations sur les cultes",
    "Taarifa za Ibada"
  ],
  "Come Worship With Us": [
    "Venez adorer Dieu avec nous",
    "Njoo Kuabudu Pamoja Nasi"
  ],
  "Welcome to Body of Christ Church": [
    "Bienvenue à Body of Christ Church",
    "Karibu Body of Christ Church"
  ],
  "We invite you to join us for worship, prayer, biblical teaching and Christian fellowship.": [
    "Nous vous invitons à nous rejoindre pour le culte, la prière, l'enseignement biblique et la communion fraternelle.",
    "Tunakualika kujiunga nasi kwa ibada, maombi, mafundisho ya Biblia na ushirika wa Kikristo."
  ],
  "You do not need to be a church member to attend our worship services. We welcome individuals and families who wish to learn more about Jesus Christ.": [
    "Il n'est pas nécessaire d'être membre pour assister à nos cultes. Nous accueillons les personnes et les familles qui souhaitent mieux connaître Jésus-Christ.",
    "Si lazima uwe mshiriki wa kanisa ili kuhudhuria ibada zetu. Tunawakaribisha watu binafsi na familia zinazotaka kumfahamu Yesu Kristo zaidi."
  ],
  "“Wherefore receive ye one another, as Christ also received us to the glory of God.”": [
    "« Accueillez-vous donc les uns les autres, comme Christ vous a accueillis, pour la gloire de Dieu. »",
    "“Kwa hiyo karibishaneni, kama Kristo naye alivyotukaribisha, kwa utukufu wa Mungu.”"
  ],
  "Romans 15:7 (KJV)": [
    "Romains 15:7 (traduction)",
    "Warumi 15:7 (tafsiri)"
  ],
  "Worship Together": [
    "Adorons Dieu ensemble",
    "Tuabudu Pamoja"
  ],
  "Service Times and Location": [
    "Horaires et lieu des cultes",
    "Ratiba na Mahali pa Ibada"
  ],
  "Sunday Worship Service": [
    "Culte du dimanche",
    "Ibada ya Jumapili"
  ],
  "Every Sunday": [
    "Chaque dimanche",
    "Kila Jumapili"
  ],
  "1:00 PM": [
    "13 h 00",
    "13:00"
  ],
  "4:00 PM": [
    "16 h 00",
    "16:00"
  ],
  "Central Time": [
    "Heure du Centre des États-Unis",
    "Saa za Eneo la Kati la Marekani"
  ],
  "Check Service Updates": [
    "Consulter les informations sur les cultes",
    "Angalia Taarifa za Ibada"
  ],
  "Watch From Home": [
    "Regarder depuis chez soi",
    "Tazama Ukiwa Nyumbani"
  ],
  "Unable to attend in person? Explore available online worship services and recorded sermons.": [
    "Vous ne pouvez pas venir en personne ? Découvrez les cultes en ligne et les prédications enregistrées disponibles.",
    "Huwezi kuhudhuria ana kwa ana? Fahamu ibada zinazopatikana mtandaoni na mahubiri yaliyorekodiwa."
  ],
  "Watch Online": [
    "Regarder en ligne",
    "Tazama Mtandaoni"
  ],
  "Your First Sunday": [
    "Votre premier dimanche",
    "Jumapili Yako ya Kwanza"
  ],
  "What to Expect": [
    "À quoi s'attendre",
    "Mambo ya Kutarajia"
  ],
  "Learn more about the different aspects of a church worship service.": [
    "Découvrez les différents aspects d'un culte à l'église.",
    "Fahamu sehemu mbalimbali za ibada ya kanisa."
  ],
  "A Welcoming Community": [
    "Une communauté accueillante",
    "Jumuiya Inayokaribisha"
  ],
  "Meet fellow believers and connect with our church family.": [
    "Rencontrez d'autres croyants et créez des liens avec notre famille ecclésiale.",
    "Kutana na waumini wenzako na ungana na familia ya kanisa letu."
  ],
  "Praise and Worship": [
    "Louange et adoration",
    "Sifa na Ibada"
  ],
  "Join in worship through music, singing and thanksgiving to God.": [
    "Participez au culte par la musique, le chant et les remerciements à Dieu.",
    "Shiriki katika ibada kupitia muziki, uimbaji na kumshukuru Mungu."
  ],
  "Biblical Teaching": [
    "Enseignement biblique",
    "Mafundisho ya Biblia"
  ],
  "Explore Scripture and receive spiritual encouragement through biblical messages.": [
    "Explorez les Écritures et recevez des encouragements spirituels à travers des messages bibliques.",
    "Chunguza Maandiko na upokee faraja ya kiroho kupitia ujumbe wa Biblia."
  ],
  "Prayer": [
    "Prière",
    "Maombi"
  ],
  "Participate in opportunities for prayer and spiritual reflection.": [
    "Participez aux moments de prière et de réflexion spirituelle.",
    "Shiriki katika nyakati za maombi na tafakari ya kiroho."
  ],
  "Christian Fellowship": [
    "Communion fraternelle",
    "Ushirika wa Kikristo"
  ],
  "Build meaningful relationships and grow together in faith.": [
    "Créez des relations profondes et grandissez ensemble dans la foi.",
    "Jenga mahusiano yenye maana na mkue pamoja katika imani."
  ],
  "Opportunities to Grow": [
    "Possibilités de grandir",
    "Nafasi za Kukua"
  ],
  "Learn about church membership, ministries and opportunities to serve others.": [
    "Découvrez l'adhésion à l'église, les ministères et les possibilités de servir les autres.",
    "Fahamu kuhusu uanachama wa kanisa, huduma na nafasi za kuwatumikia wengine."
  ],
  "Preparing for Your Visit": [
    "Préparer votre visite",
    "Kujiandaa kwa Ziara Yako"
  ],
  "Your First Visit Guide": [
    "Guide de votre première visite",
    "Mwongozo wa Ziara Yako ya Kwanza"
  ],
  "Choose a Sunday": [
    "Choisissez un dimanche",
    "Chagua Jumapili"
  ],
  "Review our regular worship schedule and check for any announcements or service changes.": [
    "Consultez nos horaires habituels et vérifiez les annonces ou les changements de culte.",
    "Angalia ratiba yetu ya kawaida ya ibada na matangazo au mabadiliko ya ibada."
  ],
  "View Events Calendar": [
    "Voir le calendrier des événements",
    "Tazama Kalenda ya Matukio"
  ],
  "Use our location information to plan your journey to church.": [
    "Utilisez les informations sur notre emplacement pour préparer votre trajet jusqu'à l'église.",
    "Tumia taarifa za mahali tulipo kupanga safari yako ya kwenda kanisani."
  ],
  "Arrive Before Worship Begins": [
    "Arrivez avant le début du culte",
    "Fika Kabla ya Ibada Kuanza"
  ],
  "Consider arriving a few minutes early to become familiar with the meeting location.": [
    "Pensez à arriver quelques minutes à l'avance pour vous familiariser avec le lieu de réunion.",
    "Fikiria kufika dakika chache mapema ili kufahamu mahali tunapokusanyika."
  ],
  "Introduce Yourself": [
    "Présentez-vous",
    "Jitambulishe"
  ],
  "Feel free to introduce yourself and ask our church team any questions you may have.": [
    "N'hésitez pas à vous présenter et à poser vos questions à notre équipe.",
    "Jisikie huru kujitambulisha na kuuliza timu ya kanisa letu maswali yoyote uliyo nayo."
  ],
  "Enjoy Worship and Fellowship": [
    "Profitez du culte et de la communion fraternelle",
    "Furahia Ibada na Ushirika"
  ],
  "Join us in worship, prayer and learning from God's Word.": [
    "Rejoignez-nous pour adorer Dieu, prier et apprendre de sa Parole.",
    "Jiunge nasi katika ibada, maombi na kujifunza Neno la Mungu."
  ],
  "Find Your Way": [
    "Trouvez votre chemin",
    "Pata Njia Yako"
  ],
  "Location and Directions": [
    "Emplacement et itinéraire",
    "Mahali na Maelekezo"
  ],
  "Parking and Accessibility": [
    "Stationnement et accessibilité",
    "Maegesho na Ufikivu"
  ],
  "Please contact our church team for current parking information, accessible entrances and any special accommodations you may need.": [
    "Contactez notre équipe pour obtenir les informations actuelles sur le stationnement, les entrées accessibles et les aménagements particuliers dont vous pourriez avoir besoin.",
    "Tafadhali wasiliana na timu ya kanisa letu kupata taarifa za sasa kuhusu maegesho, milango inayofikika na mipango maalum unayoweza kuhitaji."
  ],
  "Ask for Assistance": [
    "Demander de l'aide",
    "Omba Msaada"
  ],
  "Body of Christ Church meeting location": [
    "Lieu de réunion de Body of Christ Church",
    "Mahali pa Mikutano ya Body of Christ Church"
  ],
  "Growing Together": [
    "Grandir ensemble",
    "Kukua Pamoja"
  ],
  "Visiting With Your Family": [
    "Venir en famille",
    "Kutembelea Pamoja na Familia Yako"
  ],
  "We welcome families who wish to worship and grow together in faith.": [
    "Nous accueillons les familles qui souhaitent adorer Dieu et grandir ensemble dans la foi.",
    "Tunakaribisha familia zinazotaka kuabudu na kukua pamoja katika imani."
  ],
  "If you are visiting with children, contact our church team to learn about available children's activities, youth programs and participation arrangements.": [
    "Si vous venez avec des enfants, contactez notre équipe pour connaître les activités pour enfants, les programmes pour jeunes et les modalités de participation disponibles.",
    "Ikiwa unakuja na watoto, wasiliana na timu ya kanisa letu kufahamu shughuli za watoto, programu za vijana na taratibu za kushiriki zinazopatikana."
  ],
  "Ask About Family Programs": [
    "Se renseigner sur les programmes familiaux",
    "Uliza Kuhusu Programu za Familia"
  ],
  "Connect Before You Arrive": [
    "Prenez contact avant votre arrivée",
    "Wasiliana Nasi Kabla ya Kufika"
  ],
  "Have Questions About Your Visit?": [
    "Vous avez des questions sur votre visite ?",
    "Una Maswali Kuhusu Ziara Yako?"
  ],
  "You are welcome to attend without registering in advance.": [
    "Vous êtes les bienvenus sans inscription préalable.",
    "Unakaribishwa kuhudhuria bila kujisajili mapema."
  ],
  "If you would like additional information or assistance before your first visit, contact our church team.": [
    "Si vous souhaitez des informations supplémentaires ou de l'aide avant votre première visite, contactez notre équipe.",
    "Ikiwa ungependa taarifa zaidi au msaada kabla ya ziara yako ya kwanza, wasiliana na timu ya kanisa letu."
  ],
  "Contact Our Church": [
    "Contactez notre église",
    "Wasiliana na Kanisa Letu"
  ],
  "Ask questions about worship, schedules or visiting our church.": [
    "Posez vos questions sur le culte, les horaires ou votre visite à l'église.",
    "Uliza maswali kuhusu ibada, ratiba au kutembelea kanisa letu."
  ],
  "Reach our church team directly by email.": [
    "Contactez directement notre équipe par e-mail.",
    "Wasiliana na timu ya kanisa letu moja kwa moja kwa barua pepe."
  ],
  "Email Our Church": [
    "Écrire à notre église",
    "Tuma Barua Pepe kwa Kanisa Letu"
  ],
  "Meet Our Leadership": [
    "Rencontrez nos responsables",
    "Kutana na Viongozi Wetu"
  ],
  "Learn about spiritual leadership and pastoral guidance.": [
    "Découvrez la responsabilité spirituelle et l'accompagnement pastoral.",
    "Fahamu kuhusu uongozi wa kiroho na mwongozo wa kichungaji."
  ],
  "Church Leadership": [
    "Responsables de l'église",
    "Uongozi wa Kanisa"
  ],
  "First-Time Visitor Questions": [
    "Questions des nouveaux visiteurs",
    "Maswali ya Wageni wa Mara ya Kwanza"
  ],
  "Do I need to be a church member to attend?": [
    "Dois-je être membre de l'église pour assister au culte ?",
    "Je, lazima niwe mshiriki wa kanisa ili kuhudhuria?"
  ],
  "No. Visitors are welcome to attend our regular worship services.": [
    "Non. Les visiteurs sont les bienvenus à nos cultes habituels.",
    "Hapana. Wageni wanakaribishwa kuhudhuria ibada zetu za kawaida."
  ],
  "Our regular Sunday worship service begins at 1:00 PM and ends at 4:00 PM Central Time.": [
    "Notre culte habituel du dimanche commence à 13 h et se termine à 16 h, heure du Centre des États-Unis.",
    "Ibada yetu ya kawaida ya Jumapili inaanza 13:00 na kumalizika 16:00 kwa saa za eneo la Kati la Marekani."
  ],
  "What should I wear?": [
    "Comment dois-je m'habiller ?",
    "Nivae Nini?"
  ],
  "Choose comfortable and respectful clothing suitable for worship. Contact us if you have questions.": [
    "Choisissez une tenue confortable et respectueuse, adaptée au culte. Contactez-nous si vous avez des questions.",
    "Chagua mavazi ya starehe na heshima yanayofaa kwa ibada. Wasiliana nasi ikiwa una maswali."
  ],
  "Can I bring my children?": [
    "Puis-je venir avec mes enfants ?",
    "Je, ninaweza kuja na watoto wangu?"
  ],
  "Families are welcome. Please contact our church team for information about children's and youth activities.": [
    "Les familles sont les bienvenues. Contactez notre équipe pour obtenir des informations sur les activités pour enfants et jeunes.",
    "Familia zinakaribishwa. Tafadhali wasiliana na timu ya kanisa letu kupata taarifa kuhusu shughuli za watoto na vijana."
  ],
  "Am I required to make a donation?": [
    "Suis-je obligé de faire un don ?",
    "Je, lazima nitoe mchango?"
  ],
  "Giving is voluntary and is not required to attend worship.": [
    "Les dons sont volontaires et ne sont pas obligatoires pour assister au culte.",
    "Utoaji ni wa hiari na si sharti la kuhudhuria ibada."
  ],
  "Is accessible seating available?": [
    "Des places accessibles sont-elles disponibles ?",
    "Je, kuna viti vinavyofikika kwa wenye mahitaji maalum?"
  ],
  "Contact our church team before your visit to discuss accessibility requirements and available accommodations.": [
    "Contactez notre équipe avant votre visite pour discuter des besoins d'accessibilité et des aménagements disponibles.",
    "Wasiliana na timu ya kanisa letu kabla ya ziara yako ili kujadili mahitaji ya ufikivu na mipango inayopatikana."
  ],
  "What language is used during worship?": [
    "Quelle langue est utilisée pendant le culte ?",
    "Ni lugha gani inayotumiwa wakati wa ibada?"
  ],
  "Please contact our church team for information about service languages and available interpretation.": [
    "Contactez notre équipe pour connaître les langues utilisées pendant les cultes et les possibilités d'interprétation.",
    "Tafadhali wasiliana na timu ya kanisa letu kupata taarifa kuhusu lugha za ibada na ukalimani unaopatikana."
  ],
  "Can I watch the service online first?": [
    "Puis-je d'abord regarder le culte en ligne ?",
    "Je, ninaweza kutazama ibada mtandaoni kwanza?"
  ],
  "Yes. Visit our livestream page or YouTube channel to explore available worship services.": [
    "Oui. Consultez notre page de diffusion en direct ou notre chaîne YouTube pour découvrir les cultes disponibles.",
    "Ndiyo. Tembelea ukurasa wetu wa matangazo mubashara au chaneli yetu ya YouTube ili kufahamu ibada zinazopatikana."
  ],
  "How can I become a church member?": [
    "Comment devenir membre de l'église ?",
    "Ninawezaje kuwa mshiriki wa kanisa?"
  ],
  "Visit our membership page for information about joining Body of Christ Church.": [
    "Consultez notre page d'adhésion pour savoir comment rejoindre Body of Christ Church.",
    "Tembelea ukurasa wetu wa uanachama kupata taarifa kuhusu kujiunga na Body of Christ Church."
  ],
  "Membership Information": [
    "Informations sur l'adhésion",
    "Taarifa za Uanachama"
  ],
  "A Place to Belong": [
    "Un lieu où trouver sa place",
    "Mahali pa Kuwa Sehemu"
  ],
  "We Look Forward to Meeting You": [
    "Nous avons hâte de vous rencontrer",
    "Tunatarajia Kukutana Nawe"
  ],
  "Join us as we worship Jesus Christ, grow in faith and encourage one another through Christian fellowship.": [
    "Rejoignez-nous pour adorer Jésus-Christ, grandir dans la foi et nous encourager mutuellement par la communion fraternelle.",
    "Jiunge nasi tunapomwabudu Yesu Kristo, kukua katika imani na kutiana moyo kupitia ushirika wa Kikristo."
  ],
  "Visit Us This Sunday": [
    "Venez nous rendre visite ce dimanche",
    "Tutembelee Jumapili Hii"
  ],
  "Explore Our Beliefs": [
    "Découvrez nos croyances",
    "Fahamu Imani Yetu"
  ],
  "Home": [
    "Accueil",
    "Mwanzo"
  ],
  "About Us": [
    "À propos de nous",
    "Kuhusu Sisi"
  ],
  "Our Church": [
    "Notre église",
    "Kanisa Letu"
  ],
  "Our Beliefs": [
    "Nos croyances",
    "Imani Yetu"
  ],
  "Leadership": [
    "Responsables",
    "Uongozi"
  ],
  "Get Involved": [
    "Impliquez-vous",
    "Shiriki"
  ],
  "Ministries": [
    "Ministères",
    "Huduma"
  ],
  "Membership": [
    "Adhésion",
    "Uanachama"
  ],
  "Volunteer": [
    "Bénévolat",
    "Kujitolea"
  ],
  "Events & Media": [
    "Événements et médias",
    "Matukio na Vyombo vya Habari"
  ],
  "Events Calendar": [
    "Calendrier des événements",
    "Kalenda ya Matukio"
  ],
  "Announcements": [
    "Annonces",
    "Matangazo"
  ],
  "Watch Live": [
    "Regarder en direct",
    "Tazama Mubashara"
  ],
  "Gallery": [
    "Galerie",
    "Matunzio"
  ],
  "Blog": [
    "Blog",
    "Blogu"
  ],
  "Resources": [
    "Ressources",
    "Nyenzo"
  ],
  "Contact & Visit": [
    "Contact et visite",
    "Mawasiliano na Ziara"
  ],
  "Contact Us": [
    "Contactez-nous",
    "Wasiliana Nasi"
  ],
  "Plan Your Visit": [
    "Planifiez votre visite",
    "Panga Ziara Yako"
  ],
  "Give": [
    "Faire un don",
    "Toa Mchango"
  ],
  "Contact": [
    "Contact",
    "Mawasiliano"
  ],
  "Visit Us": [
    "Rendez-nous visite",
    "Tutembelee"
  ],
  "Terms of Use": [
    "Conditions d'utilisation",
    "Masharti ya Matumizi"
  ],
  "Skip to main content": [
    "Aller au contenu principal",
    "Nenda kwenye maudhui makuu"
  ],
  "Body of Christ Church Logo": [
    "Logo de Body of Christ Church",
    "Nembo ya Body of Christ Church"
  ],
  "Main navigation": [
    "Navigation principale",
    "Urambazaji mkuu"
  ],
  "Footer navigation": [
    "Navigation de pied de page",
    "Urambazaji wa chini ya ukurasa"
  ],
  "Website language": [
    "Langue du site web",
    "Lugha ya tovuti"
  ],
  "Volunteer | Body of Christ Church": [
    "Bénévolat | Body of Christ Church",
    "Kujitolea | Body of Christ Church"
  ],
  "Volunteer Opportunities | Body of Christ Church": [
    "Possibilités de bénévolat | Body of Christ Church",
    "Nafasi za Kujitolea | Body of Christ Church"
  ],
  "Serve With Purpose | Body of Christ Church": [
    "Servir avec un but | Body of Christ Church",
    "Tumikia kwa Kusudi | Body of Christ Church"
  ],
  "Volunteer With Us | Body of Christ Church": [
    "Faites du bénévolat avec nous | Body of Christ Church",
    "Jitolee Pamoja Nasi | Body of Christ Church"
  ]
}


def normalize(s):
    return ' '.join(s.split())


def exempt(s):
    return not s or s in EXCLUDED or s.isdigit()


class SourceParser(HTMLParser):
    """Record source offsets; do not serialize or reformat the original HTML."""
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.source = source
        self.lines = [0] + [m.end() for m in re.finditer('\n', source)]
        self.nodes = []
        self.stack = []
        self.feed(source)
        self.close()

    def source_offset(self):
        line, column = self.getpos()
        return self.lines[line - 1] + column

    def handle_starttag(self, tag, attrs):
        start = self.source_offset()
        raw = self.get_starttag_text()
        parent = self.stack[-1] if self.stack else None
        node = {'tag': tag, 'attrs': dict(attrs), 'start': start, 'end': start + len(raw),
                'children': [], 'texts': [], 'parent': parent}
        if parent is not None:
            parent['children'].append(node)
        self.nodes.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]['tag'] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if not self.stack or any(n['tag'] in IGNORE for n in self.stack):
            return
        if not normalize(data):
            return
        start = self.source_offset()
        end = self.source.find('<', start)
        if end < 0:
            end = len(self.source)
        raw = self.source[start:end]
        # Fail safely on unusual markup instead of guessing at text boundaries.
        if normalize(html.unescape(raw)) != normalize(data):
            raise ValueError(f'Unsupported text boundary at character {start}: {data[:60]!r}')
        self.stack[-1]['texts'].append((start, end, normalize(data)))


def blocked(node, include_self=True):
    n = node if include_self else node['parent']
    while n is not None:
        if n['tag'] in IGNORE or 'data-i18n' in n['attrs']:
            return True
        n = n['parent']
    return False


def patch_page(source, find_key):
    parser = SourceParser(source)
    edits = []
    missing = set()
    text_count = attr_count = 0
    for node in parser.nodes:
        tag, attrs = node['tag'], node['attrs']
        if tag in IGNORE:
            continue
        additions = []
        for attr in ATTRIBUTES:
            value = attrs.get(attr)
            if not value or f'data-i18n-{attr}' in attrs:
                continue
            value = normalize(value)
            if exempt(value):
                continue
            key = find_key(value)
            if key:
                additions.append(f' data-i18n-{attr}="{key}"')
                attr_count += 1
            else:
                missing.add(f'[{attr}] {value}')

        if not blocked(node):
            for start, end, text in node['texts']:
                if exempt(text):
                    continue
                key = find_key(text)
                if not key:
                    missing.add(text)
                    continue
                if not node['children'] and len(node['texts']) == 1:
                    additions.append(f' data-i18n="{key}"')
                else:
                    # Mixed content (privacy links, addresses, etc.): wrap only
                    # the direct text, preserving every original child element.
                    if tag in {'option', 'title', 'textarea', 'select', 'table', 'tr', 'ul', 'ol'}:
                        missing.add(f'[mixed {tag}] {text}')
                        continue
                    raw = source[start:end]
                    leading = len(raw) - len(raw.lstrip())
                    trailing = len(raw) - len(raw.rstrip())
                    a, b = start + leading, end - trailing
                    edits.append((a, b, f'<span data-i18n="{key}">' + source[a:b] + '</span>'))
                text_count += 1
        if additions:
            raw = source[node['start']:node['end']]
            pos = node['end'] - (2 if raw.endswith('/>') else 1)
            edits.append((pos, pos, ''.join(additions)))

    # Preserve all original source outside the exact insertion points.
    for a, b, replacement in sorted(edits, reverse=True):
        source = source[:a] + replacement + source[b:]
    return source, missing, text_count, attr_count


def walk_strings(data, prefix=''):
    for key, value in data.items():
        path = f'{prefix}.{key}' if prefix else key
        if isinstance(value, dict):
            yield from walk_strings(value, path)
        elif isinstance(value, str):
            yield path, value


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path, default=Path.cwd())
    ap.add_argument('--pages', nargs='+', default=list(PAGES))
    ap.add_argument('--dictionary', type=Path)
    ap.add_argument('--check', action='store_true', help='Preview without writing files')
    args = ap.parse_args()
    root = args.root.resolve()
    paths = {lang: root / 'data' / 'translations' / f'{lang}.json' for lang in LANGS}
    catalogs = {lang: json.loads(path.read_text(encoding='utf-8')) for lang, path in paths.items()}
    dictionary = dict(TRANSLATIONS)
    if args.dictionary:
        dictionary.update(json.loads(args.dictionary.read_text(encoding='utf-8')))
    for en, pair in dictionary.items():
        if not isinstance(pair, list) or len(pair) != 2 or not all(isinstance(x, str) and x.strip() for x in pair):
            raise ValueError(f'Invalid French/Swahili pair: {en!r}')
    flattened = {lang: dict(walk_strings(catalogs[lang])) for lang in LANGS}
    lookup = {}
    # Shared navigation/labels are preferred over page-specific duplicates.
    for key, value in sorted(flattened['en'].items(), key=lambda kv: (not kv[0].startswith(('nav.', 'common.', 'footer.')), kv[0])):
        if all(flattened[lang].get(key, '').strip() for lang in LANGS):
            lookup.setdefault(normalize(value), key)

    def find_key(text):
        if text in lookup:
            return lookup[text]
        pair = dictionary.get(text)
        if pair is None:
            return None
        # Stable keys do not change when future entries are added.
        key = 'text_' + hashlib.sha256(text.encode('utf-8')).hexdigest()[:20]
        full_key = 'batch_ui.' + key
        for lang, value in zip(LANGS, (text, *pair)):
            section = catalogs[lang].setdefault('batch_ui', {})
            if key in section and section[key] != value:
                raise ValueError(f'Existing translation differs for {full_key}; review before overwriting')
            section[key] = value
        lookup[text] = full_key
        return full_key

    results = []
    all_missing = False
    for name in args.pages:
        path = root / 'pages' / (name.removesuffix('.html') + '.html')
        if not path.is_file():
            raise FileNotFoundError(path)
        before = path.read_text(encoding='utf-8')
        after, missing, text_count, attr_count = patch_page(before, find_key)
        results.append((path, before, after))
        print(f'{path.name}: {text_count} text markers, {attr_count} attribute markers')
        if missing:
            all_missing = True
            print('  Remaining text requiring review:')
            for item in sorted(missing):
                print('   -', item)
        else:
            print('  All detected text mapped (existing markers preserved).')

    if args.check:
        print('DRY RUN: no files changed.')
    else:
        for lang, path in paths.items():
            output = json.dumps(catalogs[lang], ensure_ascii=False, indent=4) + '\n'
            if output != path.read_text(encoding='utf-8'):
                path.write_text(output, encoding='utf-8')
        for path, before, after in results:
            if after != before:
                path.write_text(after, encoding='utf-8')
        print('Batch written. Run the website and translation tests next.')
    if all_missing:
        print('REVIEW: some text was not mapped; do not treat this as full coverage.')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
