#!/usr/bin/env python3
"""Translate gallery, blog, resources, and donation pages.
Run from project root. Use --check to preview without writing.
Preserves HTML markup, URLs, form values and existing translation keys.
"""
import argparse, hashlib, html, json, re, sys
from pathlib import Path
from html.parser import HTMLParser
LANGS = ('en', 'fr', 'sw')
PAGES = ('gallery', 'blog', 'resources', 'donation')
VOID = {'link', 'embed', 'track', 'col', 'meta', 'area', 'hr', 'param', 'source', 'br', 'base', 'wbr', 'input', 'img'}
IGNORE = {'style', 'template', 'noscript', 'script'}
ATTRIBUTES = ('alt', 'aria-label', 'placeholder', 'title')
EXCLUDED = {'American Express',
 'Apple Pay',
 'Body of Christ Church',
 'English',
 'Français',
 'Google Pay',
 'Kiswahili',
 'Mastercard',
 'PDF',
 'Visa',
 'YouTube',
 'Zeffy',
 'bodyofchristchurch7@yahoo.com',
 '©',
 '×',
 '–',
 '▾',
 '❮',
 '❯'}
DICTIONARY = {'1 Thessalonians 5:17 (KJV)': ['1 Thessaloniciens 5:17 (traduction du KJV)', '1 Wathesalonike 5:17 (tafsiri ya KJV)'],
 '2 Corinthians 9:7 (KJV)': ['2 Corinthiens 9:7 (traduction du KJV)', '2 Wakorintho 9:7 (tafsiri ya KJV)'],
 '2 Timothy 2:15 (KJV)': ['2 Timothée 2:15 (traduction du KJV)', '2 Timotheo 2:15 (tafsiri ya KJV)'],
 'A Heart of Generosity': ['Un cœur généreux', 'Moyo wa Ukarimu'],
 'A consistent prayer life can help us grow in faith and develop a deeper relationship with God.': ['Une vie de prière régulière '
                                                                                                    'peut nous aider à grandir '
                                                                                                    'dans la foi et à '
                                                                                                    'approfondir notre relation '
                                                                                                    'avec Dieu.',
                                                                                                    'Maisha ya maombi ya kudumu '
                                                                                                    'yanaweza kutusaidia kukua '
                                                                                                    'katika imani na kuimarisha '
                                                                                                    'uhusiano wetu na Mungu.'],
 'Acts 20:35 (KJV)': ['Actes 20:35 (traduction du KJV)', 'Matendo 20:35 (tafsiri ya KJV)'],
 'All Articles': ['Tous les articles', 'Makala Zote'],
 'All Photos': ['Toutes les photos', 'Picha Zote'],
 'All Resources': ['Toutes les ressources', 'Nyenzo Zote'],
 'American Express': ['American Express', 'American Express'],
 'Announcements': ['Annonces', 'Matangazo'],
 'Apple Pay': ['Apple Pay', 'Apple Pay'],
 'Apply for Membership': ["Demander l'adhésion", 'Omba Uanachama'],
 'Are donations tax-deductible?': ['Les dons sont-ils déductibles des impôts ?', 'Je, michango inaweza kupunguzwa kwenye kodi?'],
 'Article categories': ["Catégories d'articles", 'Kategoria za makala'],
 'Articles': ['Articles', 'Makala'],
 'Articles and Devotionals': ['Articles et méditations', 'Makala na Tafakari za Kiroho'],
 'Ask a Question': ['Poser une question', 'Uliza Swali'],
 'Available Payment Methods': ['Moyens de paiement disponibles', 'Njia za Malipo Zinazopatikana'],
 'Bank Transfer': ['Virement bancaire', 'Uhamisho wa Benki'],
 'Become a Member': ['Devenir membre', 'Kuwa Mshiriki'],
 'Begin and end your Bible study with prayer.': ['Commencez et terminez votre étude biblique par la prière.',
                                                 'Anza na maliza somo lako la Biblia kwa maombi.'],
 'Begin with gratitude.': ['Commencez par la gratitude.', 'Anza kwa shukrani.'],
 'Bible Study': ['Étude biblique', 'Masomo ya Biblia'],
 'Bible Study Materials': ["Matériel d'étude biblique", 'Nyenzo za Kujifunza Biblia'],
 'Bible Study Notes': ["Notes d'étude biblique", 'Maelezo ya Masomo ya Biblia'],
 'Bible Study Resources': ["Ressources d'étude biblique", 'Nyenzo za Masomo ya Biblia'],
 'Blog': ['Blog', 'Blogu'],
 'Blog | Body of Christ Church': ['Blog — Body of Christ Church', 'Blogu — Body of Christ Church'],
 'Body of Christ Church community': ['Communauté de Body of Christ Church', 'Jamii ya Body of Christ Church'],
 'Breadcrumb': ["Fil d'Ariane", 'Njia ya Urambazaji'],
 'Bring your concerns before God.': ['Présentez vos préoccupations à Dieu.', 'Mweleze Mungu mahangaiko yako.'],
 'Browse available materials and information from our church.': ['Parcourez les documents et informations disponibles de notre '
                                                                 'église.',
                                                                 'Chunguza nyenzo na taarifa zinazopatikana kutoka kanisa letu.'],
 'Building a Christ-Centered Family': ['Bâtir une famille centrée sur Christ', 'Kujenga Familia Inayomweka Kristo Katikati'],
 'Building a Christ-centered home begins with small and consistent acts of faith.': ['Bâtir un foyer centré sur Christ commence '
                                                                                     'par de petits actes de foi réguliers.',
                                                                                     'Kujenga nyumba inayomweka Kristo katikati '
                                                                                     'huanza kwa matendo madogo ya imani '
                                                                                     'yanayofanywa kwa uthabiti.'],
 'Building a Consistent Prayer Life': ['Développer une vie de prière régulière', 'Kujenga Maisha ya Maombi ya Kudumu'],
 'Can I donate using PayPal or cryptocurrency?': ['Puis-je donner via PayPal ou en cryptomonnaie ?',
                                                  'Je, ninaweza kutoa kupitia PayPal au sarafu za kidijitali?'],
 'Can I give without being a church member?': ["Puis-je donner sans être membre de l'église ?",
                                               'Je, ninaweza kutoa bila kuwa mshiriki wa kanisa?'],
 'Can I receive a donation receipt?': ['Puis-je recevoir un reçu de don ?', 'Je, ninaweza kupata risiti ya mchango?'],
 'Can I request Bible study materials?': ["Puis-je demander du matériel d'étude biblique ?",
                                          'Je, ninaweza kuomba nyenzo za kujifunza Biblia?'],
 'Can I set up recurring donations?': ['Puis-je mettre en place des dons réguliers ?',
                                       'Je, ninaweza kupanga michango ya mara kwa mara?'],
 'Can I share church resources with other people?': ["Puis-je partager les ressources de l'église avec d'autres personnes ?",
                                                     'Je, ninaweza kushiriki nyenzo za kanisa na watu wengine?'],
 "Can't Find What You're Looking For?": ['Vous ne trouvez pas ce que vous cherchez ?', 'Hupati Unachotafuta?'],
 'Capturing Meaningful Moments': ['Capturer des moments précieux', 'Kuhifadhi Nyakati za Maana'],
 'Celebrating God through music, praise and worship.': ["Célébrer Dieu par la musique, la louange et l'adoration.",
                                                        'Kumtukuza Mungu kupitia muziki, sifa na ibada.'],
 'Celebrating the birth of Jesus Christ with joy, gratitude and fellowship.': ['Célébrer la naissance de Jésus-Christ dans la '
                                                                               'joie, la gratitude et la communion fraternelle.',
                                                                               'Kusherehekea kuzaliwa kwa Yesu Kristo kwa '
                                                                               'furaha, shukrani na ushirika.'],
 'Choose an available payment method during checkout.': ['Choisissez un moyen de paiement disponible au moment du paiement.',
                                                         'Chagua njia ya malipo inayopatikana wakati wa kulipa.'],
 'Christian Articles and Reflections': ['Articles et réflexions chrétiennes', 'Makala na Tafakari za Kikristo'],
 'Christmas Celebration': ['Célébration de Noël', 'Sherehe ya Krismasi'],
 'Christmas celebration': ['Célébration de Noël', 'Sherehe ya Krismasi'],
 'Church Announcements': ["Annonces de l'église", 'Matangazo ya Kanisa'],
 'Church Development': ["Développement de l'église", 'Maendeleo ya Kanisa'],
 'Church Documents': ["Documents de l'église", 'Nyaraka za Kanisa'],
 'Church Events': ["Événements de l'église", 'Matukio ya Kanisa'],
 'Church Events Calendar': ["Calendrier des événements de l'église", 'Kalenda ya Matukio ya Kanisa'],
 'Church Membership': ["Adhésion à l'église", 'Uanachama wa Kanisa'],
 'Church News and Announcements': ["Nouvelles et annonces de l'église", 'Habari na Matangazo ya Kanisa'],
 'Church Operations': ["Fonctionnement de l'église", 'Uendeshaji wa Kanisa'],
 'Church Resources': ["Ressources de l'église", 'Nyenzo za Kanisa'],
 'Church Sermon Archive': ['Archives des prédications', 'Kumbukumbu za Mahubiri ya Kanisa'],
 'Church Updates': ["Actualités de l'église", 'Taarifa za Kanisa'],
 'Church Website Privacy Policy': ["Politique de confidentialité du site de l'église", 'Sera ya Faragha ya Tovuti ya Kanisa'],
 'Church YouTube Channel': ["Chaîne YouTube de l'église", 'Chaneli ya YouTube ya Kanisa'],
 'Church fellowship': ["Communion fraternelle à l'église", 'Ushirika wa kanisa'],
 'Clear': ['Effacer', 'Futa'],
 'Close photo viewer': ['Fermer la visionneuse de photos', 'Funga kitazamaji cha picha'],
 'Community': ['Communauté', 'Jamii'],
 'Community Outreach': ['Service communautaire', 'Huduma kwa Jamii'],
 'Community Outreach Flyer': ['Dépliant de service communautaire', 'Kipeperushi cha Huduma kwa Jamii'],
 'Compassion': ['Compassion', 'Huruma'],
 'Complete your donation using Apple Pay on supported devices and browsers.': ['Effectuez votre don avec Apple Pay sur les '
                                                                               'appareils et navigateurs compatibles.',
                                                                               'Kamilisha mchango wako kwa kutumia Apple Pay '
                                                                               'kwenye vifaa na vivinjari vinavyotumika.'],
 'Connect with our church team for prayer and spiritual guidance.': ["Contactez notre équipe pour la prière et l'accompagnement "
                                                                     'spirituel.',
                                                                     'Wasiliana na timu ya kanisa letu kwa maombi na mwongozo wa '
                                                                     'kiroho.'],
 'Consider these questions when studying Scripture:': ['Réfléchissez à ces questions en étudiant les Écritures :',
                                                       'Tafakari maswali haya unapojifunza Maandiko:'],
 'Contact Our Team': ['Contactez notre équipe', 'Wasiliana na Timu Yetu'],
 'Contact Us': ['Contactez-nous', 'Wasiliana Nasi'],
 'Contact our church team if you have questions about giving.': ['Contactez notre équipe si vous avez des questions sur les '
                                                                 'dons.',
                                                                 'Wasiliana na timu ya kanisa letu ikiwa una maswali kuhusu '
                                                                 'utoaji.'],
 'Contact our church team if you need additional assistance.': ["Contactez notre équipe si vous avez besoin d'aide "
                                                                'supplémentaire.',
                                                                'Wasiliana na timu ya kanisa letu ikiwa unahitaji msaada zaidi.'],
 'Contact our church team through our contact page or email us directly.': ['Contactez notre équipe via notre page de contact ou '
                                                                            'directement par e-mail.',
                                                                            'Wasiliana na timu ya kanisa letu kupitia ukurasa '
                                                                            'wetu wa mawasiliano au barua pepe moja kwa moja.'],
 'Contact our church team to learn about supporting special projects, ministries and church initiatives.': ['Contactez notre '
                                                                                                            'équipe pour savoir '
                                                                                                            'comment soutenir '
                                                                                                            'des projets '
                                                                                                            'spéciaux, des '
                                                                                                            'ministères et des '
                                                                                                            'initiatives de '
                                                                                                            "l'église.",
                                                                                                            'Wasiliana na timu '
                                                                                                            'ya kanisa letu '
                                                                                                            'kujua jinsi ya '
                                                                                                            'kusaidia miradi '
                                                                                                            'maalum, huduma na '
                                                                                                            'mipango ya kanisa.'],
 'Contact our church team to learn how you can submit photographs for consideration in our gallery.': ['Contactez notre équipe '
                                                                                                       'pour savoir comment '
                                                                                                       'soumettre des photos '
                                                                                                       'pour notre galerie.',
                                                                                                       'Wasiliana na timu ya '
                                                                                                       'kanisa letu kujua jinsi '
                                                                                                       'ya kuwasilisha picha ili '
                                                                                                       'zizingatiwe kwa ajili ya '
                                                                                                       'albamu yetu.'],
 'Continue your spiritual journey with a community of believers dedicated to worship, fellowship and service.': ['Poursuivez '
                                                                                                                 'votre '
                                                                                                                 'cheminement '
                                                                                                                 'spirituel avec '
                                                                                                                 'une communauté '
                                                                                                                 'de croyants '
                                                                                                                 'engagés dans '
                                                                                                                 'le culte, la '
                                                                                                                 'communion et '
                                                                                                                 'le service.',
                                                                                                                 'Endelea na '
                                                                                                                 'safari yako ya '
                                                                                                                 'kiroho pamoja '
                                                                                                                 'na waumini '
                                                                                                                 'waliojitolea '
                                                                                                                 'kwa ibada, '
                                                                                                                 'ushirika na '
                                                                                                                 'huduma.'],
 'Convenient Giving': ['Des dons en toute simplicité', 'Utoaji kwa Urahisi'],
 'Credit and Debit Cards': ['Cartes de crédit et de débit', 'Kadi za Mkopo na Debiti'],
 'Daily Bible Reading': ['Lecture quotidienne de la Bible', 'Usomaji wa Biblia Kila Siku'],
 'December 20, 2024': ['20 décembre 2024', '20 Desemba 2024'],
 'Develop a deeper understanding of Scripture through reading, prayer, reflection and fellowship.': ['Approfondissez votre '
                                                                                                     'compréhension des '
                                                                                                     'Écritures par la lecture, '
                                                                                                     'la prière, la réflexion et '
                                                                                                     'la communion fraternelle.',
                                                                                                     'Ongeza ufahamu wako wa '
                                                                                                     'Maandiko kupitia kusoma, '
                                                                                                     'maombi, tafakari na '
                                                                                                     'ushirika.'],
 'Difficult seasons can challenge our confidence and leave us feeling uncertain about the future.': ['Les périodes difficiles '
                                                                                                     'peuvent ébranler notre '
                                                                                                     'confiance et nous laisser '
                                                                                                     "dans l'incertitude face à "
                                                                                                     "l'avenir.",
                                                                                                     'Nyakati ngumu zinaweza '
                                                                                                     'kutikisa ujasiri wetu na '
                                                                                                     'kutufanya tusijue '
                                                                                                     'yatakayokuja.'],
 'Discover More': ['Découvrir davantage', 'Gundua Zaidi'],
 'Discover additional materials to support your spiritual journey.': ["Découvrez d'autres ressources pour accompagner votre "
                                                                      'cheminement spirituel.',
                                                                      'Gundua nyenzo zaidi za kusaidia safari yako ya kiroho.'],
 'Discover encouraging messages, spiritual reflections, church news and stories from our community.': ['Découvrez des messages '
                                                                                                       'encourageants, des '
                                                                                                       'réflexions spirituelles, '
                                                                                                       'des nouvelles de '
                                                                                                       "l'église et des récits "
                                                                                                       'de notre communauté.',
                                                                                                       'Gundua ujumbe wa kutia '
                                                                                                       'moyo, tafakari za '
                                                                                                       'kiroho, habari za kanisa '
                                                                                                       'na simulizi kutoka kwa '
                                                                                                       'jamii yetu.'],
 'Discover how prayer can transform our lives, strengthen our faith and bring peace during difficult seasons.': ['Découvrez '
                                                                                                                 'comment la '
                                                                                                                 'prière peut '
                                                                                                                 'transformer '
                                                                                                                 'notre vie, '
                                                                                                                 'fortifier '
                                                                                                                 'notre foi et '
                                                                                                                 'apporter la '
                                                                                                                 'paix dans les '
                                                                                                                 'moments '
                                                                                                                 'difficiles.',
                                                                                                                 'Gundua jinsi '
                                                                                                                 'maombi '
                                                                                                                 'yanavyoweza '
                                                                                                                 'kubadilisha '
                                                                                                                 'maisha yetu, '
                                                                                                                 'kuimarisha '
                                                                                                                 'imani na '
                                                                                                                 'kuleta amani '
                                                                                                                 'katika nyakati '
                                                                                                                 'ngumu.'],
 'Discover practical ways to strengthen your family through prayer, love and biblical teachings.': ['Découvrez des moyens '
                                                                                                    'pratiques de fortifier '
                                                                                                    'votre famille par la '
                                                                                                    "prière, l'amour et les "
                                                                                                    'enseignements bibliques.',
                                                                                                    'Gundua njia za vitendo za '
                                                                                                    'kuimarisha familia yako '
                                                                                                    'kupitia maombi, upendo na '
                                                                                                    'mafundisho ya Biblia.'],
 'Discover spiritual resources, Bible study materials, sermons, church documents and helpful information to strengthen your relationship with Jesus Christ.': ['Découvrez '
                                                                                                                                                               'des '
                                                                                                                                                               'ressources '
                                                                                                                                                               'spirituelles, '
                                                                                                                                                               'du '
                                                                                                                                                               'matériel '
                                                                                                                                                               "d'étude "
                                                                                                                                                               'biblique, '
                                                                                                                                                               'des '
                                                                                                                                                               'prédications, '
                                                                                                                                                               'des '
                                                                                                                                                               'documents '
                                                                                                                                                               'de '
                                                                                                                                                               "l'église "
                                                                                                                                                               'et '
                                                                                                                                                               'des '
                                                                                                                                                               'informations '
                                                                                                                                                               'utiles '
                                                                                                                                                               'pour '
                                                                                                                                                               'fortifier '
                                                                                                                                                               'votre '
                                                                                                                                                               'relation '
                                                                                                                                                               'avec '
                                                                                                                                                               'Jésus-Christ.',
                                                                                                                                                               'Gundua '
                                                                                                                                                               'nyenzo '
                                                                                                                                                               'za '
                                                                                                                                                               'kiroho, '
                                                                                                                                                               'masomo '
                                                                                                                                                               'ya '
                                                                                                                                                               'Biblia, '
                                                                                                                                                               'mahubiri, '
                                                                                                                                                               'nyaraka '
                                                                                                                                                               'za '
                                                                                                                                                               'kanisa '
                                                                                                                                                               'na '
                                                                                                                                                               'taarifa '
                                                                                                                                                               'muhimu '
                                                                                                                                                               'za '
                                                                                                                                                               'kuimarisha '
                                                                                                                                                               'uhusiano '
                                                                                                                                                               'wako '
                                                                                                                                                               'na '
                                                                                                                                                               'Yesu '
                                                                                                                                                               'Kristo.'],
 'Discovering Your Purpose in Christ': ['Découvrir votre vocation en Christ', 'Kugundua Kusudi Lako katika Kristo'],
 'Do I need to be a church member to access these resources?': ["Dois-je être membre de l'église pour accéder à ces ressources ?",
                                                                'Je, lazima niwe mshiriki wa kanisa ili kutumia nyenzo hizi?'],
 'Do you have photographs from church services, ministry activities or special church events?': ['Avez-vous des photos de '
                                                                                                 "cultes, d'activités des "
                                                                                                 "ministères ou d'événements "
                                                                                                 "spéciaux de l'église ?",
                                                                                                 'Je, una picha za ibada, '
                                                                                                 'shughuli za huduma au matukio '
                                                                                                 'maalum ya kanisa?'],
 'Documents': ['Documents', 'Nyaraka'],
 'Donate Now': ['Faire un don', 'Toa Mchango Sasa'],
 'Donate directly from an eligible bank account using ACH.': ['Faites un don directement depuis un compte bancaire admissible '
                                                              'via ACH.',
                                                              'Toa mchango moja kwa moja kutoka akaunti ya benki inayostahiki '
                                                              'kwa kutumia ACH.'],
 'Download Center': ['Centre de téléchargement', 'Kituo cha Kupakua'],
 'Download not currently available.': ['Téléchargement actuellement indisponible.', 'Upakuaji haupatikani kwa sasa.'],
 'During challenging moments, prayer reminds us that we do not have to carry every burden on our own.': ['Dans les moments '
                                                                                                         'difficiles, la prière '
                                                                                                         'nous rappelle que nous '
                                                                                                         "n'avons pas à porter "
                                                                                                         'seuls tous nos '
                                                                                                         'fardeaux.',
                                                                                                         'Katika nyakati ngumu, '
                                                                                                         'maombi hutukumbusha '
                                                                                                         'kwamba hatuhitaji '
                                                                                                         'kubeba kila mzigo peke '
                                                                                                         'yetu.'],
 'Email Our Church': ['Écrire à notre église', 'Tuma Barua Pepe kwa Kanisa Letu'],
 'Email Us': ['Écrivez-nous', 'Tutumie Barua Pepe'],
 'Encourage the spiritual development of children, young people and families.': ['Favorisez le développement spirituel des '
                                                                                 'enfants, des jeunes et des familles.',
                                                                                 'Himiza maendeleo ya kiroho ya watoto, vijana '
                                                                                 'na familia.'],
 'Encouragement for young people seeking direction, identity and purpose in their lives.': ['Des encouragements pour les jeunes '
                                                                                            'qui cherchent une direction, une '
                                                                                            'identité et un but dans leur vie.',
                                                                                            'Maneno ya kutia moyo vijana '
                                                                                            'wanaotafuta mwelekeo, utambulisho '
                                                                                            'na kusudi maishani.'],
 'Ephesians 4': ['Éphésiens 4', 'Waefeso 4'],
 'Equipping the Body of Christ': ['Équiper le corps de Christ', 'Kuliandaa Mwili wa Kristo'],
 'Evangelism and Missions': ['Évangélisation et missions', 'Uinjilisti na Misheni'],
 'Events': ['Événements', 'Matukio'],
 'Events Calendar': ['Calendrier des événements', 'Kalenda ya Matukio'],
 'Every opportunity to show compassion gives us a chance to reflect the love of Jesus Christ.': ['Chaque occasion de faire '
                                                                                                 'preuve de compassion nous '
                                                                                                 "permet de refléter l'amour de "
                                                                                                 'Jésus-Christ.',
                                                                                                 'Kila nafasi ya kuonyesha '
                                                                                                 'huruma hutupa fursa ya kuakisi '
                                                                                                 'upendo wa Yesu Kristo.'],
 'Explore Bible Studies': ['Explorer les études bibliques', 'Chunguza Masomo ya Biblia'],
 'Explore Gallery': ['Explorer la galerie', 'Chunguza Albamu'],
 'Explore Our Articles': ['Découvrir nos articles', 'Chunguza Makala Zetu'],
 'Explore Our Collection': ['Découvrir notre collection', 'Chunguza Mkusanyiko Wetu'],
 'Explore Resources': ['Explorer les ressources', 'Chunguza Nyenzo'],
 'Explore Topics': ['Explorer les thèmes', 'Chunguza Mada'],
 'Explore articles, biblical reflections and encouragement for your spiritual journey.': ['Découvrez des articles, des '
                                                                                          'réflexions bibliques et des '
                                                                                          'encouragements pour votre cheminement '
                                                                                          'spirituel.',
                                                                                          'Gundua makala, tafakari za Biblia na '
                                                                                          'maneno ya kutia moyo kwa safari yako '
                                                                                          'ya kiroho.'],
 'Explore how everyday acts of kindness can make a difference in the lives of others.': ['Découvrez comment les gestes '
                                                                                         'quotidiens de bonté peuvent changer la '
                                                                                         'vie des autres.',
                                                                                         'Gundua jinsi matendo ya kila siku ya '
                                                                                         'wema yanavyoweza kuleta mabadiliko '
                                                                                         'katika maisha ya wengine.'],
 'Explore messages of encouragement and practical ways to grow in your Christian faith.': ['Découvrez des messages encourageants '
                                                                                           'et des moyens pratiques de grandir '
                                                                                           'dans votre foi chrétienne.',
                                                                                           'Gundua ujumbe wa kutia moyo na njia '
                                                                                           'za vitendo za kukua katika imani '
                                                                                           'yako ya Kikristo.'],
 'Explore moments of worship, fellowship, spiritual growth and celebration as we come together in the love of Jesus Christ.': ['Découvrez '
                                                                                                                               'des '
                                                                                                                               'moments '
                                                                                                                               'de '
                                                                                                                               'culte, '
                                                                                                                               'de '
                                                                                                                               'communion, '
                                                                                                                               'de '
                                                                                                                               'croissance '
                                                                                                                               'spirituelle '
                                                                                                                               'et '
                                                                                                                               'de '
                                                                                                                               'célébration '
                                                                                                                               'dans '
                                                                                                                               "l'amour "
                                                                                                                               'de '
                                                                                                                               'Jésus-Christ.',
                                                                                                                               'Gundua '
                                                                                                                               'nyakati '
                                                                                                                               'za '
                                                                                                                               'ibada, '
                                                                                                                               'ushirika, '
                                                                                                                               'ukuaji '
                                                                                                                               'wa '
                                                                                                                               'kiroho '
                                                                                                                               'na '
                                                                                                                               'sherehe '
                                                                                                                               'tunapokusanyika '
                                                                                                                               'katika '
                                                                                                                               'upendo '
                                                                                                                               'wa '
                                                                                                                               'Yesu '
                                                                                                                               'Kristo.'],
 'Explore photographs and visual highlights of church life, ministry activities and special occasions.': ['Découvrez des photos '
                                                                                                          'et des moments '
                                                                                                          'marquants de la vie '
                                                                                                          "de l'église, des "
                                                                                                          'ministères et des '
                                                                                                          'occasions spéciales.',
                                                                                                          'Chunguza picha na '
                                                                                                          'matukio muhimu ya '
                                                                                                          'maisha ya kanisa, '
                                                                                                          'shughuli za huduma na '
                                                                                                          'hafla maalum.'],
 'Explore previous messages and worship services on our YouTube channel.': ['Découvrez les messages et cultes précédents sur '
                                                                            'notre chaîne YouTube.',
                                                                            'Chunguza jumbe na ibada zilizopita kwenye chaneli '
                                                                            'yetu ya YouTube.'],
 'Explore study resources designed to encourage biblical understanding.': ["Découvrez des ressources d'étude conçues pour "
                                                                           'favoriser la compréhension de la Bible.',
                                                                           'Chunguza nyenzo za masomo zilizoundwa kusaidia '
                                                                           'kuelewa Biblia.'],
 'Express gratitude and generosity through voluntary offerings.': ['Exprimez votre gratitude et votre générosité par des '
                                                                   'offrandes volontaires.',
                                                                   'Onyesha shukrani na ukarimu kupitia sadaka za hiari.'],
 'External Video': ['Vidéo externe', 'Video ya Nje'],
 'Faith': ['Foi', 'Imani'],
 'Faith, Fellowship and Memories': ['Foi, communion fraternelle et souvenirs', 'Imani, Ushirika na Kumbukumbu'],
 'Faith, Generosity and Service': ['Foi, générosité et service', 'Imani, Ukarimu na Huduma'],
 'Faith. Inspiration. Community.': ['Foi. Inspiration. Communauté.', 'Imani. Msukumo. Jamii.'],
 'Faithful Stewardship': ['Gestion fidèle des ressources', 'Usimamizi Mwaminifu'],
 'Family': ['Famille', 'Familia'],
 'Featured Article': ['Article à la une', 'Makala Maalum'],
 'Featured Reading': ['Lecture à la une', 'Somo Maalum'],
 'Fellowship': ['Communion fraternelle', 'Ushirika'],
 'Filter gallery by category': ['Filtrer la galerie par catégorie', 'Chuja picha kwa kategoria'],
 'Filter resources by category': ['Filtrer les ressources par catégorie', 'Chuja nyenzo kwa kategoria'],
 'Find What You Need': ['Trouvez ce dont vous avez besoin', 'Pata Unachohitaji'],
 'Find downloadable church materials as they become available.': ["Trouvez les documents de l'église à télécharger dès leur mise "
                                                                  'à disposition.',
                                                                  'Pata nyenzo za kanisa za kupakua kadiri zinavyopatikana.'],
 'Find important church updates and service schedule changes.': ['Retrouvez les actualités importantes et les changements '
                                                                 "d'horaires des cultes.",
                                                                 'Pata taarifa muhimu za kanisa na mabadiliko ya ratiba za '
                                                                 'ibada.'],
 'Frequently Asked Questions': ['Questions fréquemment posées', 'Maswali Yanayoulizwa Mara kwa Mara'],
 'Generosity and Responsibility': ['Générosité et responsabilité', 'Ukarimu na Uwajibikaji'],
 'Give Online': ['Donner en ligne', 'Toa Mtandaoni'],
 'Give Today': ["Donner aujourd'hui", 'Toa Leo'],
 'Give an Offering': ['Faire une offrande', 'Toa Sadaka'],
 'Give using Google Pay when available during checkout.': ['Donnez avec Google Pay si cette option est disponible au moment du '
                                                           'paiement.',
                                                           'Toa kupitia Google Pay inapopatikana wakati wa malipo.'],
 'Give using supported credit and debit cards.': ["Donnez à l'aide de cartes de crédit ou de débit compatibles.",
                                                  'Toa kupitia kadi za mkopo au debiti zinazokubaliwa.'],
 'Giving & Donations': ['Dons et offrandes', 'Utoaji na Michango'],
 'Giving & Donations | Body of Christ Church': ['Dons et offrandes — Body of Christ Church',
                                                'Utoaji na Michango — Body of Christ Church'],
 'Giving With a Grateful Heart': ['Donner avec un cœur reconnaissant', 'Kutoa kwa Moyo wa Shukrani'],
 'Giving and Donation Information': ['Informations sur les dons et les offrandes', 'Taarifa za Michango na Utoaji'],
 'Giving in Person': ['Donner en personne', 'Kutoa Ana kwa Ana'],
 "Giving is an expression of faith, gratitude and worship. Through generosity, we have opportunities to bless others and support the work of God's kingdom.": ['Donner '
                                                                                                                                                               'est '
                                                                                                                                                               'une '
                                                                                                                                                               'expression '
                                                                                                                                                               'de '
                                                                                                                                                               'foi, '
                                                                                                                                                               'de '
                                                                                                                                                               'gratitude '
                                                                                                                                                               'et '
                                                                                                                                                               "d'adoration. "
                                                                                                                                                               'Par '
                                                                                                                                                               'la '
                                                                                                                                                               'générosité, '
                                                                                                                                                               'nous '
                                                                                                                                                               'avons '
                                                                                                                                                               "l'occasion "
                                                                                                                                                               'de '
                                                                                                                                                               'bénir '
                                                                                                                                                               'les '
                                                                                                                                                               'autres '
                                                                                                                                                               'et '
                                                                                                                                                               'de '
                                                                                                                                                               'soutenir '
                                                                                                                                                               "l'œuvre "
                                                                                                                                                               'du '
                                                                                                                                                               'royaume '
                                                                                                                                                               'de '
                                                                                                                                                               'Dieu.',
                                                                                                                                                               'Kutoa '
                                                                                                                                                               'ni '
                                                                                                                                                               'ishara '
                                                                                                                                                               'ya '
                                                                                                                                                               'imani, '
                                                                                                                                                               'shukrani '
                                                                                                                                                               'na '
                                                                                                                                                               'ibada. '
                                                                                                                                                               'Kupitia '
                                                                                                                                                               'ukarimu, '
                                                                                                                                                               'tunapata '
                                                                                                                                                               'fursa '
                                                                                                                                                               'za '
                                                                                                                                                               'kuwabariki '
                                                                                                                                                               'wengine '
                                                                                                                                                               'na '
                                                                                                                                                               'kusaidia '
                                                                                                                                                               'kazi '
                                                                                                                                                               'ya '
                                                                                                                                                               'ufalme '
                                                                                                                                                               'wa '
                                                                                                                                                               'Mungu.'],
 'Google Pay': ['Google Pay', 'Google Pay'],
 'Grow With Us': ['Grandissez avec nous', 'Kua Pamoja Nasi'],
 'Growing Through Scripture': ['Grandir par les Écritures', 'Kukua Kupitia Maandiko'],
 'Growing in faith and understanding through the Word of God.': ['Grandir dans la foi et la compréhension par la Parole de Dieu.',
                                                                 'Kukua katika imani na ufahamu kupitia Neno la Mungu.'],
 'Growing up often comes with questions about identity, relationships and the future.': ["Grandir s'accompagne souvent de "
                                                                                         "questions sur l'identité, les "
                                                                                         "relations et l'avenir.",
                                                                                         'Kukua mara nyingi huambatana na '
                                                                                         'maswali kuhusu utambulisho, mahusiano '
                                                                                         'na siku zijazo.'],
 'Growth': ['Croissance', 'Ukuaji'],
 'Guitar representing music and worship': ['Guitare représentant la musique et le culte',
                                           'Gitaa linalowakilisha muziki na ibada'],
 'Have Photos to Share?': ['Des photos à partager ?', 'Una Picha za Kushiriki?'],
 'Help create opportunities to serve individuals and families within our community.': ['Aidez à créer des occasions de servir '
                                                                                       'les personnes et les familles de notre '
                                                                                       'communauté.',
                                                                                       'Saidia kuunda fursa za kuwahudumia watu '
                                                                                       'na familia katika jamii yetu.'],
 'Help create opportunities to share the Gospel and spread the love of Jesus Christ.': ['Aidez à créer des occasions de partager '
                                                                                        "l'Évangile et de répandre l'amour de "
                                                                                        'Jésus-Christ.',
                                                                                        'Saidia kuunda fursa za kushiriki Injili '
                                                                                        'na kueneza upendo wa Yesu Kristo.'],
 'Helpful Information': ['Informations utiles', 'Taarifa Muhimu'],
 'Home': ['Accueil', 'Mwanzo'],
 'Honor God through faithful giving and support the ongoing work of the church.': ['Honorez Dieu par des dons fidèles et '
                                                                                   "soutenez l'œuvre de l'église.",
                                                                                   'Mheshimu Mungu kwa utoaji wa uaminifu na '
                                                                                   'saidia kazi inayoendelea ya kanisa.'],
 'Hope': ['Espérance', 'Tumaini'],
 'How can I apply it to my life?': ["Comment puis-je l'appliquer à ma vie ?", 'Ninawezaje kuyatumia maishani mwangu?'],
 'How can I download church documents?': ["Comment télécharger les documents de l'église ?",
                                          'Ninawezaje kupakua nyaraka za kanisa?'],
 'How can I report a broken resource link?': ['Comment signaler un lien de ressource défectueux ?',
                                              'Ninawezaje kuripoti kiungo cha nyenzo kisichofanya kazi?'],
 'How can we continue trusting God when life does not go according to our plans?': ['Comment continuer à faire confiance à Dieu '
                                                                                    'lorsque la vie ne se déroule pas comme '
                                                                                    'prévu ?',
                                                                                    'Tunawezaje kuendelea kumtumaini Mungu '
                                                                                    'wakati maisha hayaendi kulingana na mipango '
                                                                                    'yetu?'],
 'How do I make an online donation?': ['Comment faire un don en ligne ?', 'Ninawezaje kutoa mchango mtandaoni?'],
 'If recurring giving is enabled on our donation form, you may select an available recurring donation option.': ['Si les dons '
                                                                                                                 'réguliers sont '
                                                                                                                 'activés sur '
                                                                                                                 'notre '
                                                                                                                 'formulaire, '
                                                                                                                 'vous pouvez '
                                                                                                                 'sélectionner '
                                                                                                                 'une option de '
                                                                                                                 'don récurrent '
                                                                                                                 'disponible.',
                                                                                                                 'Ikiwa utoaji '
                                                                                                                 'wa mara kwa '
                                                                                                                 'mara '
                                                                                                                 'umewezeshwa '
                                                                                                                 'kwenye fomu '
                                                                                                                 'yetu, unaweza '
                                                                                                                 'kuchagua '
                                                                                                                 'chaguo '
                                                                                                                 'linalopatikana '
                                                                                                                 'la michango ya '
                                                                                                                 'mara kwa '
                                                                                                                 'mara.'],
 'If you cannot find a document, please contact our church team to request additional information.': ['Si vous ne trouvez pas un '
                                                                                                      'document, contactez notre '
                                                                                                      'équipe pour obtenir plus '
                                                                                                      "d'informations.",
                                                                                                      'Ikiwa huwezi kupata '
                                                                                                      'waraka, tafadhali '
                                                                                                      'wasiliana na timu ya '
                                                                                                      'kanisa letu kuomba '
                                                                                                      'taarifa zaidi.'],
 'If you have a concern about a photograph displayed on this website or would like to request its removal, please contact our church team.': ['Si '
                                                                                                                                              'une '
                                                                                                                                              'photo '
                                                                                                                                              'publiée '
                                                                                                                                              'sur '
                                                                                                                                              'ce '
                                                                                                                                              'site '
                                                                                                                                              'vous '
                                                                                                                                              'préoccupe '
                                                                                                                                              'ou '
                                                                                                                                              'si '
                                                                                                                                              'vous '
                                                                                                                                              'souhaitez '
                                                                                                                                              'demander '
                                                                                                                                              'son '
                                                                                                                                              'retrait, '
                                                                                                                                              'contactez '
                                                                                                                                              'notre '
                                                                                                                                              'équipe.',
                                                                                                                                              'Ikiwa '
                                                                                                                                              'una '
                                                                                                                                              'wasiwasi '
                                                                                                                                              'kuhusu '
                                                                                                                                              'picha '
                                                                                                                                              'kwenye '
                                                                                                                                              'tovuti '
                                                                                                                                              'hii '
                                                                                                                                              'au '
                                                                                                                                              'unataka '
                                                                                                                                              'iondolewe, '
                                                                                                                                              'tafadhali '
                                                                                                                                              'wasiliana '
                                                                                                                                              'na '
                                                                                                                                              'timu '
                                                                                                                                              'ya '
                                                                                                                                              'kanisa '
                                                                                                                                              'letu.'],
 'If you have questions about how donations are handled or would like additional information about giving, please contact our church team.': ['Si '
                                                                                                                                              'vous '
                                                                                                                                              'avez '
                                                                                                                                              'des '
                                                                                                                                              'questions '
                                                                                                                                              'sur '
                                                                                                                                              'la '
                                                                                                                                              'gestion '
                                                                                                                                              'des '
                                                                                                                                              'dons '
                                                                                                                                              'ou '
                                                                                                                                              'souhaitez '
                                                                                                                                              'plus '
                                                                                                                                              "d'informations, "
                                                                                                                                              'contactez '
                                                                                                                                              'notre '
                                                                                                                                              'équipe.',
                                                                                                                                              'Ikiwa '
                                                                                                                                              'una '
                                                                                                                                              'maswali '
                                                                                                                                              'kuhusu '
                                                                                                                                              'jinsi '
                                                                                                                                              'michango '
                                                                                                                                              'inavyoshughulikiwa '
                                                                                                                                              'au '
                                                                                                                                              'unataka '
                                                                                                                                              'taarifa '
                                                                                                                                              'zaidi '
                                                                                                                                              'kuhusu '
                                                                                                                                              'utoaji, '
                                                                                                                                              'tafadhali '
                                                                                                                                              'wasiliana '
                                                                                                                                              'na '
                                                                                                                                              'timu '
                                                                                                                                              'ya '
                                                                                                                                              'kanisa '
                                                                                                                                              'letu.'],
 'If you need a particular church document, Bible study resource, sermon or additional information, please contact our church team.': ['Si '
                                                                                                                                       'vous '
                                                                                                                                       'avez '
                                                                                                                                       'besoin '
                                                                                                                                       "d'un "
                                                                                                                                       'document '
                                                                                                                                       'précis, '
                                                                                                                                       "d'une "
                                                                                                                                       'ressource '
                                                                                                                                       "d'étude "
                                                                                                                                       'biblique, '
                                                                                                                                       "d'une "
                                                                                                                                       'prédication '
                                                                                                                                       'ou '
                                                                                                                                       "d'informations "
                                                                                                                                       'supplémentaires, '
                                                                                                                                       'contactez '
                                                                                                                                       'notre '
                                                                                                                                       'équipe.',
                                                                                                                                       'Ikiwa '
                                                                                                                                       'unahitaji '
                                                                                                                                       'waraka '
                                                                                                                                       'maalum '
                                                                                                                                       'wa '
                                                                                                                                       'kanisa, '
                                                                                                                                       'nyenzo '
                                                                                                                                       'ya '
                                                                                                                                       'kujifunza '
                                                                                                                                       'Biblia, '
                                                                                                                                       'mahubiri '
                                                                                                                                       'au '
                                                                                                                                       'taarifa '
                                                                                                                                       'zaidi, '
                                                                                                                                       'tafadhali '
                                                                                                                                       'wasiliana '
                                                                                                                                       'na '
                                                                                                                                       'timu '
                                                                                                                                       'ya '
                                                                                                                                       'kanisa '
                                                                                                                                       'letu.'],
 'If you prefer to give in person, contact our church team or speak with us during Sunday worship.': ['Si vous préférez donner '
                                                                                                      'en personne, contactez '
                                                                                                      'notre équipe ou '
                                                                                                      'parlez-nous lors du culte '
                                                                                                      'du dimanche.',
                                                                                                      'Ikiwa unapendelea kutoa '
                                                                                                      'ana kwa ana, wasiliana na '
                                                                                                      'timu ya kanisa letu au '
                                                                                                      'zungumza nasi wakati wa '
                                                                                                      'ibada ya Jumapili.'],
 'Illustrative photograph': ['Photo illustrative', 'Picha ya Mfano'],
 'Image representing Bible study': ["Image représentant l'étude biblique", 'Picha inayowakilisha kujifunza Biblia'],
 'Important Church Announcements': ["Annonces importantes de l'église", 'Matangazo Muhimu ya Kanisa'],
 'Is online giving secure?': ['Les dons en ligne sont-ils sécurisés ?', 'Je, utoaji mtandaoni ni salama?'],
 'John 15': ['Jean 15', 'Yohana 15'],
 'Join Our Church Community': ['Rejoignez notre communauté chrétienne', 'Jiunge na Jamii ya Kanisa Letu'],
 'Learn About Giving': ['En savoir plus sur les dons', 'Jifunze Kuhusu Utoaji'],
 'Learn More': ['En savoir plus', 'Fahamu Zaidi'],
 'Learn about church membership and submit an application to begin the membership process.': ["Renseignez-vous sur l'adhésion et "
                                                                                              'soumettez une demande pour '
                                                                                              'commencer la démarche.',
                                                                                              'Jifunze kuhusu uanachama wa '
                                                                                              'kanisa na wasilisha ombi ili '
                                                                                              'kuanza mchakato.'],
 'Learn about opportunities to serve others and support our church community.': ['Découvrez les occasions de servir les autres '
                                                                                 'et de soutenir notre communauté chrétienne.',
                                                                                 'Gundua fursa za kuwatumikia wengine na '
                                                                                 'kusaidia jamii ya kanisa letu.'],
 'Learn about tithes, offerings, online giving and ways to support our church.': ['Renseignez-vous sur les dîmes, les offrandes, '
                                                                                  'les dons en ligne et les moyens de soutenir '
                                                                                  'notre église.',
                                                                                  'Jifunze kuhusu zaka, sadaka, michango '
                                                                                  'mtandaoni na njia za kusaidia kanisa letu.'],
 'Learn how our website handles personal information and uses third-party services.': ['Découvrez comment notre site traite les '
                                                                                       'informations personnelles et utilise des '
                                                                                       'services tiers.',
                                                                                       'Jifunze jinsi tovuti yetu '
                                                                                       'inavyoshughulikia taarifa binafsi na '
                                                                                       'kutumia huduma za wahusika wengine.'],
 'Learn more about becoming a member of our church family.': ['Apprenez-en davantage sur la manière de rejoindre notre famille '
                                                              'chrétienne.',
                                                              'Jifunze zaidi kuhusu kuwa mshiriki wa familia ya kanisa letu.'],
 'Learn, Grow and Stay Connected': ['Apprendre, grandir et rester en lien', 'Jifunze, Kua na Endelea Kuwasiliana'],
 'Learning and Spiritual Development': ['Apprentissage et développement spirituel', 'Kujifunza na Maendeleo ya Kiroho'],
 'Life at Body of Christ Church': ['La vie à Body of Christ Church', 'Maisha katika Body of Christ Church'],
 'Love': ['Amour', 'Upendo'],
 'Make a Difference Today': ["Faire une différence aujourd'hui", 'Leta Mabadiliko Leo'],
 'Make a donation through our online giving platform.': ['Faites un don via notre plateforme de dons en ligne.',
                                                         'Toa mchango kupitia jukwaa letu la utoaji mtandaoni.'],
 'Make time for meaningful conversations.': ["Prenez le temps d'avoir des conversations enrichissantes.",
                                             'Tenga muda kwa mazungumzo yenye maana.'],
 'Making a Difference': ['Faire une différence', 'Kuleta Mabadiliko'],
 'Mastercard': ['Mastercard', 'Mastercard'],
 'Member Resources | Body of Christ Church': ['Ressources pour les membres — Body of Christ Church',
                                              'Nyenzo za Washiriki — Body of Christ Church'],
 'Membership': ['Adhésion', 'Uanachama'],
 'Membership Application': ["Demande d'adhésion", 'Ombi la Uanachama'],
 'Membership Information': ["Informations sur l'adhésion", 'Taarifa za Uanachama'],
 'Need Assistance?': ["Besoin d'aide ?", 'Unahitaji Msaada?'],
 'Need Prayer?': ['Besoin de prière ?', 'Unahitaji Maombezi?'],
 'No Articles Found': ['Aucun article trouvé', 'Hakuna Makala Zilizopatikana'],
 'No Photos Available': ['Aucune photo disponible', 'Hakuna Picha Zinazopatikana'],
 'No Resources Found': ['Aucune ressource trouvée', 'Hakuna Nyenzo Zilizopatikana'],
 'No resources match your current search or selected category.': ['Aucune ressource ne correspond à votre recherche ou à la '
                                                                  'catégorie sélectionnée.',
                                                                  'Hakuna nyenzo zinazolingana na utafutaji au kategoria '
                                                                  'uliyochagua.'],
 'Not Available': ['Indisponible', 'Haipatikani'],
 'Offerings': ['Offrandes', 'Sadaka'],
 'Online Form': ['Formulaire en ligne', 'Fomu ya Mtandaoni'],
 'Online donations are processed through Zeffy.': ['Les dons en ligne sont traités par Zeffy.',
                                                   'Michango ya mtandaoni inashughulikiwa kupitia Zeffy.'],
 'Online payments are handled through Zeffy rather than directly through our church website.': ['Les paiements en ligne sont '
                                                                                                'traités par Zeffy et non '
                                                                                                'directement par le site de '
                                                                                                'notre église.',
                                                                                                'Malipo ya mtandaoni '
                                                                                                'yanashughulikiwa kupitia Zeffy '
                                                                                                'badala ya moja kwa moja kupitia '
                                                                                                'tovuti ya kanisa letu.'],
 'Our Church Blog': ['Le blog de notre église', 'Blogu ya Kanisa Letu'],
 'Our Church in Pictures': ['Notre église en images', 'Kanisa Letu kwa Picha'],
 'Our church family would be honored to pray with you.': ['Notre famille ecclésiale serait honorée de prier avec vous.',
                                                          'Familia ya kanisa letu itafurahi kuomba pamoja nawe.'],
 'Our church website does not directly collect or store your payment card information.': ['Le site de notre église ne collecte '
                                                                                          'ni ne conserve directement les '
                                                                                          'informations de votre carte de '
                                                                                          'paiement.',
                                                                                          'Tovuti ya kanisa letu haikusanyi wala '
                                                                                          'kuhifadhi moja kwa moja taarifa za '
                                                                                          'kadi yako ya malipo.'],
 'Our gallery celebrates faith, unity, worship and the moments that bring our church community together.': ['Notre galerie '
                                                                                                            'célèbre la foi, '
                                                                                                            "l'unité, le culte "
                                                                                                            'et les moments qui '
                                                                                                            'rassemblent notre '
                                                                                                            'communauté.',
                                                                                                            'Albamu yetu '
                                                                                                            'inaadhimisha imani, '
                                                                                                            'umoja, ibada na '
                                                                                                            'nyakati '
                                                                                                            'zinazounganisha '
                                                                                                            'jamii ya kanisa '
                                                                                                            'letu.'],
 'Our goal is to encourage spiritual growth, support biblical learning and help individuals and families remain connected with our church.': ['Notre '
                                                                                                                                              'objectif '
                                                                                                                                              'est '
                                                                                                                                              'de '
                                                                                                                                              'favoriser '
                                                                                                                                              'la '
                                                                                                                                              'croissance '
                                                                                                                                              'spirituelle, '
                                                                                                                                              'de '
                                                                                                                                              'soutenir '
                                                                                                                                              "l'apprentissage "
                                                                                                                                              'biblique '
                                                                                                                                              'et '
                                                                                                                                              "d'aider "
                                                                                                                                              'les '
                                                                                                                                              'personnes '
                                                                                                                                              'et '
                                                                                                                                              'les '
                                                                                                                                              'familles '
                                                                                                                                              'à '
                                                                                                                                              'rester '
                                                                                                                                              'en '
                                                                                                                                              'lien '
                                                                                                                                              'avec '
                                                                                                                                              'notre '
                                                                                                                                              'église.',
                                                                                                                                              'Lengo '
                                                                                                                                              'letu '
                                                                                                                                              'ni '
                                                                                                                                              'kuhimiza '
                                                                                                                                              'ukuaji '
                                                                                                                                              'wa '
                                                                                                                                              'kiroho, '
                                                                                                                                              'kusaidia '
                                                                                                                                              'kujifunza '
                                                                                                                                              'Biblia '
                                                                                                                                              'na '
                                                                                                                                              'kuwasaidia '
                                                                                                                                              'watu '
                                                                                                                                              'na '
                                                                                                                                              'familia '
                                                                                                                                              'kuendelea '
                                                                                                                                              'kuwasiliana '
                                                                                                                                              'na '
                                                                                                                                              'kanisa '
                                                                                                                                              'letu.'],
 'PDF': ['PDF', 'PDF'],
 'PDF Document': ['Document PDF', 'Waraka wa PDF'],
 'PayPal and cryptocurrency are not offered through our listed online giving options.': ['PayPal et les cryptomonnaies ne font '
                                                                                         'pas partie de nos options de dons en '
                                                                                         'ligne indiquées.',
                                                                                         'PayPal na sarafu za kidijitali '
                                                                                         'hazipatikani katika njia zetu '
                                                                                         'zilizoorodheshwa za utoaji mtandaoni.'],
 'Payment method availability may depend on your device, browser, donation amount and the donation form settings.': ['Les moyens '
                                                                                                                     'de '
                                                                                                                     'paiement '
                                                                                                                     'disponibles '
                                                                                                                     'peuvent '
                                                                                                                     'dépendre '
                                                                                                                     'de votre '
                                                                                                                     'appareil, '
                                                                                                                     'de votre '
                                                                                                                     'navigateur, '
                                                                                                                     'du montant '
                                                                                                                     'du don et '
                                                                                                                     'des '
                                                                                                                     'paramètres '
                                                                                                                     'du '
                                                                                                                     'formulaire.',
                                                                                                                     'Upatikanaji '
                                                                                                                     'wa njia za '
                                                                                                                     'malipo '
                                                                                                                     'unaweza '
                                                                                                                     'kutegemea '
                                                                                                                     'kifaa, '
                                                                                                                     'kivinjari, '
                                                                                                                     'kiasi cha '
                                                                                                                     'mchango na '
                                                                                                                     'mipangilio '
                                                                                                                     'ya fomu ya '
                                                                                                                     'mchango.'],
 'Personal Bible Study': ['Étude biblique personnelle', 'Somo Binafsi la Biblia'],
 'Photo Gallery': ['Galerie photos', 'Albamu ya Picha'],
 'Photo Gallery | Body of Christ Church': ['Galerie photos — Body of Christ Church', 'Albamu ya Picha — Body of Christ Church'],
 'Photo Viewer': ['Visionneuse de photos', 'Kitazamaji cha Picha'],
 'Photographs should only be submitted when appropriate permission has been obtained from the photographer and the individuals pictured.': ['Les '
                                                                                                                                            'photos '
                                                                                                                                            'ne '
                                                                                                                                            'doivent '
                                                                                                                                            'être '
                                                                                                                                            'soumises '
                                                                                                                                            "qu'avec "
                                                                                                                                            "l'autorisation "
                                                                                                                                            'appropriée '
                                                                                                                                            'du '
                                                                                                                                            'photographe '
                                                                                                                                            'et '
                                                                                                                                            'des '
                                                                                                                                            'personnes '
                                                                                                                                            'représentées.',
                                                                                                                                            'Picha '
                                                                                                                                            'ziwasilishwe '
                                                                                                                                            'tu '
                                                                                                                                            'baada '
                                                                                                                                            'ya '
                                                                                                                                            'kupata '
                                                                                                                                            'ruhusa '
                                                                                                                                            'inayofaa '
                                                                                                                                            'kutoka '
                                                                                                                                            'kwa '
                                                                                                                                            'mpiga '
                                                                                                                                            'picha '
                                                                                                                                            'na '
                                                                                                                                            'watu '
                                                                                                                                            'walio '
                                                                                                                                            'kwenye '
                                                                                                                                            'picha.'],
 'Photography and Privacy': ['Photographie et vie privée', 'Upigaji Picha na Faragha'],
 'Plan Your Visit': ['Planifiez votre visite', 'Panga Ziara Yako'],
 "Please contact our church team for information about the church's tax-exempt status and donation receipts.": ['Contactez notre '
                                                                                                                'équipe pour '
                                                                                                                'obtenir des '
                                                                                                                'informations '
                                                                                                                'sur le statut '
                                                                                                                'fiscal de '
                                                                                                                "l'église et les "
                                                                                                                'reçus de dons.',
                                                                                                                'Tafadhali '
                                                                                                                'wasiliana na '
                                                                                                                'timu ya kanisa '
                                                                                                                'letu kupata '
                                                                                                                'taarifa kuhusu '
                                                                                                                'hadhi ya '
                                                                                                                'msamaha wa kodi '
                                                                                                                'wa kanisa na '
                                                                                                                'risiti za '
                                                                                                                'michango.'],
 'Please contact our church team to inquire about alternative giving arrangements.': ['Contactez notre équipe pour connaître les '
                                                                                      'autres modalités de don.',
                                                                                      'Tafadhali wasiliana na timu ya kanisa '
                                                                                      'letu kuuliza kuhusu njia nyingine za '
                                                                                      'utoaji.'],
 'Please obtain appropriate permission before sharing photographs of children or other individuals publicly.': ['Veuillez '
                                                                                                                'obtenir les '
                                                                                                                'autorisations '
                                                                                                                'appropriées '
                                                                                                                'avant de '
                                                                                                                'partager '
                                                                                                                'publiquement '
                                                                                                                'des photos '
                                                                                                                "d'enfants ou "
                                                                                                                "d'autres "
                                                                                                                'personnes.',
                                                                                                                'Tafadhali pata '
                                                                                                                'ruhusa inayofaa '
                                                                                                                'kabla ya '
                                                                                                                'kushiriki '
                                                                                                                'hadharani picha '
                                                                                                                'za watoto au '
                                                                                                                'watu wengine.'],
 'Please provide a valid email address during checkout and review the receipt information provided by Zeffy.': ['Indiquez une '
                                                                                                                'adresse e-mail '
                                                                                                                'valide au '
                                                                                                                'moment du '
                                                                                                                'paiement et '
                                                                                                                'consultez les '
                                                                                                                'informations de '
                                                                                                                'reçu fournies '
                                                                                                                'par Zeffy.',
                                                                                                                'Tafadhali toa '
                                                                                                                'anwani halali '
                                                                                                                'ya barua pepe '
                                                                                                                'wakati wa '
                                                                                                                'malipo na '
                                                                                                                'hakiki taarifa '
                                                                                                                'za risiti '
                                                                                                                'zinazotolewa na '
                                                                                                                'Zeffy.'],
 'Practice forgiveness.': ['Pratiquez le pardon.', 'Jizoeze kusamehe.'],
 'Praise and Worship': ['Louange et adoration', 'Sifa na Ibada'],
 'Pray for your family and community.': ['Priez pour votre famille et votre communauté.', 'Ombea familia yako na jamii yako.'],
 'Pray together regularly.': ['Priez régulièrement ensemble.', 'Ombeni pamoja mara kwa mara.'],
 'Prayer': ['Prière', 'Maombi'],
 'Prayer and Faith': ['Prière et foi', 'Maombi na Imani'],
 'Prayer and Pastoral Support': ['Prière et accompagnement pastoral', 'Maombi na Msaada wa Kichungaji'],
 'Prayer and Reflection': ['Prière et réflexion', 'Maombi na Tafakari'],
 'Prayer gives us an opportunity to communicate with God, express our gratitude and bring our concerns before Him.': ['La prière '
                                                                                                                      'nous '
                                                                                                                      'permet de '
                                                                                                                      'communiquer '
                                                                                                                      'avec '
                                                                                                                      'Dieu, '
                                                                                                                      "d'exprimer "
                                                                                                                      'notre '
                                                                                                                      'gratitude '
                                                                                                                      'et de lui '
                                                                                                                      'présenter '
                                                                                                                      'nos '
                                                                                                                      'préoccupations.',
                                                                                                                      'Maombi '
                                                                                                                      'hutupa '
                                                                                                                      'nafasi ya '
                                                                                                                      'kuwasiliana '
                                                                                                                      'na Mungu, '
                                                                                                                      'kutoa '
                                                                                                                      'shukrani '
                                                                                                                      'na '
                                                                                                                      'kumweleza '
                                                                                                                      'mahangaiko '
                                                                                                                      'yetu.'],
 'Printable PDF Document': ['Document PDF imprimable', 'Waraka wa PDF Unaoweza Kuchapishwa'],
 'Privacy Policy': ['Politique de confidentialité', 'Sera ya Faragha'],
 'Proverbs 3:5 (KJV)': ['Proverbes 3:5 (traduction du KJV)', 'Mithali 3:5 (tafsiri ya KJV)'],
 'Psalm 119:105 (KJV)': ['Psaume 119:105 (traduction du KJV)', 'Zaburi 119:105 (tafsiri ya KJV)'],
 'Psalm 133:1 (KJV)': ['Psaume 133:1 (traduction du KJV)', 'Zaburi 133:1 (tafsiri ya KJV)'],
 'Psalm 23': ['Psaume 23', 'Zaburi 23'],
 'Publicly available website resources can be accessed without becoming a church member.': ['Les ressources publiques du site '
                                                                                            'sont accessibles sans être membre '
                                                                                            "de l'église.",
                                                                                            'Nyenzo za tovuti zinazopatikana kwa '
                                                                                            'umma zinaweza kutumiwa bila kuwa '
                                                                                            'mshiriki wa kanisa.'],
 'Purpose': ['Vocation', 'Kusudi'],
 'Quick Access': ['Accès rapide', 'Ufikiaji wa Haraka'],
 'Read Full Article': ["Lire l'article complet", 'Soma Makala Kamili'],
 'Read Privacy Policy': ['Lire la politique de confidentialité', 'Soma Sera ya Faragha'],
 'Read Scripture as a family.': ['Lisez les Écritures en famille.', 'Someni Maandiko kama familia.'],
 'Reflect on what you have learned and ask God for wisdom and understanding.': ['Réfléchissez à ce que vous avez appris et '
                                                                                'demandez à Dieu sagesse et compréhension.',
                                                                                'Tafakari ulichojifunza na umwombe Mungu hekima '
                                                                                'na ufahamu.'],
 'Report a Problem': ['Signaler un problème', 'Ripoti Tatizo'],
 'Request Information': ['Demander des informations', 'Omba Taarifa'],
 'Request Photo Removal': ["Demander le retrait d'une photo", 'Omba Kuondolewa kwa Picha'],
 'Request Prayer': ['Demander une prière', 'Omba Maombezi'],
 'Request Study Materials': ["Demander du matériel d'étude", 'Omba Nyenzo za Masomo'],
 'Request a Document': ['Demander un document', 'Omba Waraka'],
 'Request a Resource': ['Demander une ressource', 'Omba Nyenzo'],
 'Resource Library': ['Bibliothèque de ressources', 'Maktaba ya Nyenzo'],
 'Resources': ['Ressources', 'Nyenzo'],
 'Resources for Your Spiritual Journey': ['Des ressources pour votre cheminement spirituel', 'Nyenzo za Safari Yako ya Kiroho'],
 'Respecting Our Community': ['Respecter notre communauté', 'Kuheshimu Jamii Yetu'],
 'Return to Home': ["Retour à l'accueil", 'Rudi Mwanzo'],
 'Review announcements and changes to church services and scheduled activities.': ['Consultez les annonces et les changements '
                                                                                   'concernant les cultes et les activités '
                                                                                   'prévues.',
                                                                                   'Soma matangazo na mabadiliko ya ibada na '
                                                                                   'shughuli zilizopangwa.'],
 'Revisit available messages, worship services and teachings from our church.': ['Retrouvez les messages, les cultes et les '
                                                                                 'enseignements disponibles de notre église.',
                                                                                 'Tazama tena jumbe, ibada na mafundisho '
                                                                                 'yanayopatikana kutoka kanisa letu.'],
 'Romans 8': ['Romains 8', 'Warumi 8'],
 'Scripture encourages us to trust God even when we cannot understand everything happening around us.': ['Les Écritures nous '
                                                                                                         'encouragent à faire '
                                                                                                         'confiance à Dieu même '
                                                                                                         'lorsque nous ne '
                                                                                                         'comprenons pas tout ce '
                                                                                                         'qui se passe autour de '
                                                                                                         'nous.',
                                                                                                         'Maandiko yanatutia '
                                                                                                         'moyo kumtumaini Mungu '
                                                                                                         'hata tusipoelewa kila '
                                                                                                         'kinachotokea karibu '
                                                                                                         'nasi.'],
 'Scripture for Reflection': ['Écriture à méditer', 'Andiko la Kutafakari'],
 'Search': ['Rechercher', 'Tafuta'],
 'Search Resources': ['Rechercher des ressources', 'Tafuta Nyenzo'],
 'Search articles...': ['Rechercher des articles...', 'Tafuta makala...'],
 'Search blog articles': ['Rechercher des articles du blog', 'Tafuta makala za blogu'],
 'Search church resources': ["Rechercher des ressources de l'église", 'Tafuta nyenzo za kanisa'],
 'Search sermons, Bible studies, documents...': ['Rechercher des prédications, études bibliques, documents...',
                                                 'Tafuta mahubiri, masomo ya Biblia, nyaraka...'],
 'Secure Online Giving': ['Dons en ligne sécurisés', 'Utoaji Salama Mtandaoni'],
 'Select a photograph to view it in its original size.': ["Sélectionnez une photo pour l'afficher dans sa taille originale.",
                                                          'Chagua picha ili kuitazama katika ukubwa wake wa asili.'],
 'Select the Donate Now button, enter your donation amount and complete the payment through Zeffy.': ['Sélectionnez le bouton '
                                                                                                      'Faire un don, saisissez '
                                                                                                      'le montant de votre don '
                                                                                                      'et effectuez le paiement '
                                                                                                      'via Zeffy.',
                                                                                                      'Chagua kitufe cha Toa '
                                                                                                      'Mchango Sasa, weka kiasi '
                                                                                                      'cha mchango wako na '
                                                                                                      'kamilisha malipo kupitia '
                                                                                                      'Zeffy.'],
 'Sermons': ['Prédications', 'Mahubiri'],
 'Sermons and Livestreams': ['Prédications et cultes en direct', 'Mahubiri na Ibada za Moja kwa Moja'],
 'Serve others together.': ['Servez les autres ensemble.', 'Watumikieni wengine pamoja.'],
 'Service': ['Service', 'Huduma'],
 'Service can begin with something simple, such as visiting someone who feels lonely, helping a neighbor or listening to someone in need.': ['Le '
                                                                                                                                             'service '
                                                                                                                                             'peut '
                                                                                                                                             'commencer '
                                                                                                                                             'par '
                                                                                                                                             'un '
                                                                                                                                             'geste '
                                                                                                                                             'simple, '
                                                                                                                                             'comme '
                                                                                                                                             'rendre '
                                                                                                                                             'visite '
                                                                                                                                             'à '
                                                                                                                                             'une '
                                                                                                                                             'personne '
                                                                                                                                             'seule, '
                                                                                                                                             'aider '
                                                                                                                                             'un '
                                                                                                                                             'voisin '
                                                                                                                                             'ou '
                                                                                                                                             'écouter '
                                                                                                                                             'une '
                                                                                                                                             'personne '
                                                                                                                                             'dans '
                                                                                                                                             'le '
                                                                                                                                             'besoin.',
                                                                                                                                             'Huduma '
                                                                                                                                             'inaweza '
                                                                                                                                             'kuanza '
                                                                                                                                             'kwa '
                                                                                                                                             'jambo '
                                                                                                                                             'rahisi, '
                                                                                                                                             'kama '
                                                                                                                                             'kumtembelea '
                                                                                                                                             'mtu '
                                                                                                                                             'aliye '
                                                                                                                                             'mpweke, '
                                                                                                                                             'kumsaidia '
                                                                                                                                             'jirani '
                                                                                                                                             'au '
                                                                                                                                             'kumsikiliza '
                                                                                                                                             'mwenye '
                                                                                                                                             'uhitaji.'],
 'Serving Others Through Love': ['Servir les autres avec amour', 'Kuwatumikia Wengine kwa Upendo'],
 'Serving others is one way we can put our faith into practice.': ['Servir les autres est une manière de mettre notre foi en '
                                                                   'pratique.',
                                                                   'Kuwatumikia wengine ni njia mojawapo ya kuweka imani yetu '
                                                                   'katika vitendo.'],
 'Set aside time each day to pray.': ['Réservez chaque jour du temps pour prier.', 'Tenga muda kila siku wa kuomba.'],
 "Set aside time each day to read Scripture and reflect on God's Word.": ['Réservez chaque jour du temps pour lire les Écritures '
                                                                          'et méditer la Parole de Dieu.',
                                                                          'Tenga muda kila siku kusoma Maandiko na kutafakari '
                                                                          'Neno la Mungu.'],
 'Share Your Memories': ['Partagez vos souvenirs', 'Shiriki Kumbukumbu Zako'],
 'Simple Ways to Grow Together': ['Des moyens simples de grandir ensemble', 'Njia Rahisi za Kukua Pamoja'],
 'Simple and Secure': ['Simple et sécurisé', 'Rahisi na Salama'],
 'Some documents may not have been uploaded yet or may require additional updates.': ["Certains documents n'ont peut-être pas "
                                                                                      'encore été publiés ou doivent être '
                                                                                      'actualisés.',
                                                                                      'Baadhi ya nyaraka huenda bado '
                                                                                      'hazijapakiwa au zinahitaji kusasishwa.'],
 'Special Contributions': ['Contributions spéciales', 'Michango Maalum'],
 'Special Events': ['Événements spéciaux', 'Matukio Maalum'],
 'Spend time reflecting on Scripture.': ['Prenez le temps de méditer les Écritures.', 'Tenga muda wa kutafakari Maandiko.'],
 'Spiritual Growth': ['Croissance spirituelle', 'Ukuaji wa Kiroho'],
 'Spiritual Resources': ['Ressources spirituelles', 'Nyenzo za Kiroho'],
 'Stay Informed': ['Restez informés', 'Endelea Kupata Taarifa'],
 'Stay connected with available church videos, worship services and online teachings.': ['Restez en lien grâce aux vidéos, aux '
                                                                                         'cultes et aux enseignements en ligne '
                                                                                         'disponibles.',
                                                                                         'Endelea kuwasiliana kupitia video, '
                                                                                         'ibada na mafundisho ya kanisa '
                                                                                         'yanayopatikana mtandaoni.'],
 'Stay connected with our church through worship services, fellowship gatherings and special events.': ['Restez en lien avec '
                                                                                                        'notre église par les '
                                                                                                        'cultes, les rencontres '
                                                                                                        'fraternelles et les '
                                                                                                        'événements spéciaux.',
                                                                                                        'Endelea kuwasiliana na '
                                                                                                        'kanisa letu kupitia '
                                                                                                        'ibada, mikutano ya '
                                                                                                        'ushirika na matukio '
                                                                                                        'maalum.'],
 'Stay informed about upcoming church gatherings, worship services and special occasions.': ['Restez informés des prochaines '
                                                                                             'rencontres, des cultes et des '
                                                                                             'occasions spéciales.',
                                                                                             'Pata taarifa kuhusu mikutano ijayo '
                                                                                             'ya kanisa, ibada na hafla maalum.'],
 'Stay informed about upcoming worship services and church activities.': ['Restez informés des prochains cultes et activités de '
                                                                          "l'église.",
                                                                          'Pata taarifa kuhusu ibada na shughuli zijazo za '
                                                                          'kanisa.'],
 'Stay updated on service changes, upcoming conferences and important church announcements.': ['Restez informés des changements '
                                                                                               'de cultes, des prochaines '
                                                                                               'conférences et des annonces '
                                                                                               "importantes de l'église.",
                                                                                               'Pata taarifa za mabadiliko ya '
                                                                                               'ibada, mikutano ijayo na '
                                                                                               'matangazo muhimu ya kanisa.'],
 'Study notes and reflections to help you continue learning from the Word of God.': ['Notes et réflexions pour vous aider à '
                                                                                     "continuer d'apprendre de la Parole de "
                                                                                     'Dieu.',
                                                                                     'Maelezo ya masomo na tafakari za '
                                                                                     'kukusaidia kuendelea kujifunza Neno la '
                                                                                     'Mungu.'],
 'Suggested passages:': ['Passages suggérés :', 'Vifungu Vinavyopendekezwa:'],
 'Support Body of Christ Church with a financial contribution through Zeffy.': ['Soutenez Body of Christ Church par une '
                                                                                'contribution financière via Zeffy.',
                                                                                'Saidia Body of Christ Church kwa mchango wa '
                                                                                'kifedha kupitia Zeffy.'],
 'Support opportunities for future church growth and development.': ['Soutenez les possibilités de croissance et de '
                                                                     "développement futurs de l'église.",
                                                                     'Saidia fursa za ukuaji na maendeleo ya kanisa siku '
                                                                     'zijazo.'],
 'Support the resources and daily operational needs of the church.': ['Soutenez les ressources et les besoins quotidiens de '
                                                                      "fonctionnement de l'église.",
                                                                      'Saidia nyenzo na mahitaji ya kila siku ya uendeshaji wa '
                                                                      'kanisa.'],
 'Support worship services, spiritual growth and church ministry activities.': ['Soutenez les cultes, la croissance spirituelle '
                                                                                'et les activités des ministères.',
                                                                                'Saidia ibada, ukuaji wa kiroho na shughuli za '
                                                                                'huduma za kanisa.'],
 'Take time to pray, seek guidance from trusted mentors and explore opportunities to serve within your community.': ['Prenez le '
                                                                                                                     'temps de '
                                                                                                                     'prier, '
                                                                                                                     'demandez '
                                                                                                                     'conseil à '
                                                                                                                     'des '
                                                                                                                     'mentors de '
                                                                                                                     'confiance '
                                                                                                                     'et '
                                                                                                                     'explorez '
                                                                                                                     'les '
                                                                                                                     'occasions '
                                                                                                                     'de servir '
                                                                                                                     'votre '
                                                                                                                     'communauté.',
                                                                                                                     'Tenga muda '
                                                                                                                     'wa kuomba, '
                                                                                                                     'tafuta '
                                                                                                                     'mwongozo '
                                                                                                                     'kutoka kwa '
                                                                                                                     'washauri '
                                                                                                                     'unaowaamini '
                                                                                                                     'na '
                                                                                                                     'chunguza '
                                                                                                                     'fursa za '
                                                                                                                     'kuitumikia '
                                                                                                                     'jamii '
                                                                                                                     'yako.'],
 'Thank You for Your Generosity': ['Merci pour votre générosité', 'Asante kwa Ukarimu Wako'],
 'The Power of Prayer': ['La puissance de la prière', 'Nguvu ya Maombi'],
 'There are currently no photographs in this category.': ["Aucune photo n'est actuellement disponible dans cette catégorie.",
                                                          'Kwa sasa hakuna picha katika kategoria hii.'],
 'Through prayer, Scripture and support from fellow believers, we can find encouragement to keep moving forward.': ['Par la '
                                                                                                                    'prière, les '
                                                                                                                    'Écritures '
                                                                                                                    'et le '
                                                                                                                    'soutien '
                                                                                                                    "d'autres "
                                                                                                                    'croyants, '
                                                                                                                    'nous '
                                                                                                                    'pouvons '
                                                                                                                    'trouver '
                                                                                                                    "l'encouragement "
                                                                                                                    'nécessaire '
                                                                                                                    'pour '
                                                                                                                    'avancer.',
                                                                                                                    'Kupitia '
                                                                                                                    'maombi, '
                                                                                                                    'Maandiko na '
                                                                                                                    'msaada wa '
                                                                                                                    'waumini '
                                                                                                                    'wenzetu, '
                                                                                                                    'tunaweza '
                                                                                                                    'kupata moyo '
                                                                                                                    'wa '
                                                                                                                    'kuendelea '
                                                                                                                    'mbele.'],
 'Tithes': ['Dîmes', 'Zaka'],
 'Tithes, Offerings and Donations': ['Dîmes, offrandes et dons', 'Zaka, Sadaka na Michango'],
 'Trust': ['Confiance', 'Tumaini'],
 'Trusting God Through Difficult Times': ['Faire confiance à Dieu dans les moments difficiles',
                                          'Kumtumaini Mungu Katika Nyakati Ngumu'],
 'Try searching with a different keyword or category.': ['Essayez une autre recherche ou catégorie.',
                                                         'Jaribu kutafuta kwa neno au kategoria tofauti.'],
 'Try using a different search term or return to all available resources.': ['Essayez un autre terme de recherche ou revenez à '
                                                                             'toutes les ressources disponibles.',
                                                                             'Jaribu neno tofauti la utafutaji au rudi kwenye '
                                                                             'nyenzo zote zinazopatikana.'],
 'Unity': ['Unité', 'Umoja'],
 'Upcoming Church Events': ["Prochains événements de l'église", 'Matukio Yajayo ya Kanisa'],
 'Upcoming Events': ['Événements à venir', 'Matukio Yajayo'],
 'Upcoming Events Calendar': ['Calendrier des événements à venir', 'Kalenda ya Matukio Yajayo'],
 'Use our contact page and provide the name of the resource and a description of the problem.': ['Utilisez notre page de contact '
                                                                                                 'et indiquez le nom de la '
                                                                                                 "ressource ainsi qu'une "
                                                                                                 'description du problème.',
                                                                                                 'Tumia ukurasa wetu wa '
                                                                                                 'mawasiliano na utoe jina la '
                                                                                                 'nyenzo pamoja na maelezo ya '
                                                                                                 'tatizo.'],
 'Video': ['Vidéo', 'Video'],
 'View All Photos': ['Voir toutes les photos', 'Tazama Picha Zote'],
 'View All Resources': ['Voir toutes les ressources', 'Tazama Nyenzo Zote'],
 'View Announcements': ['Voir les annonces', 'Tazama Matangazo'],
 'View Calendar': ['Voir le calendrier', 'Tazama Kalenda'],
 'View Events Calendar': ['Voir le calendrier des événements', 'Tazama Kalenda ya Matukio'],
 'View Giving Information': ['Voir les informations sur les dons', 'Tazama Taarifa za Utoaji'],
 'View Updates': ['Voir les actualités', 'Tazama Taarifa'],
 'View next photograph': ['Voir la photo suivante', 'Tazama picha inayofuata'],
 'View previous photograph': ['Voir la photo précédente', 'Tazama picha iliyotangulia'],
 'Visa': ['Visa', 'Visa'],
 'Visit Church Blog': ["Visiter le blog de l'église", 'Tembelea Blogu ya Kanisa'],
 'Visit YouTube': ['Visiter YouTube', 'Tembelea YouTube'],
 'Visit YouTube Channel': ['Visiter la chaîne YouTube', 'Tembelea Chaneli ya YouTube'],
 'Visit our livestream page or YouTube channel to explore available recorded services.': ['Visitez notre page de diffusion en '
                                                                                          'direct ou notre chaîne YouTube pour '
                                                                                          'découvrir les cultes enregistrés '
                                                                                          'disponibles.',
                                                                                          'Tembelea ukurasa wetu wa matangazo ya '
                                                                                          'moja kwa moja au chaneli yetu ya '
                                                                                          'YouTube kutazama ibada zilizorekodiwa '
                                                                                          'zinazopatikana.'],
 'Watch Our Sermons': ['Regarder nos prédications', 'Tazama Mahubiri Yetu'],
 'Watch Sermons': ['Regarder les prédications', 'Tazama Mahubiri'],
 'Watch worship services and explore available recorded messages.': ['Regardez les cultes et découvrez les messages enregistrés '
                                                                     'disponibles.',
                                                                     'Tazama ibada na chunguza jumbe zilizorekodiwa '
                                                                     'zinazopatikana.'],
 'Ways to Support Our Church': ['Comment soutenir notre église', 'Njia za Kusaidia Kanisa Letu'],
 'We Are Here to Help': ['Nous sommes là pour vous aider', 'Tuko Hapa Kukusaidia'],
 'We also welcome suggestions for helpful resources that may benefit our church community.': ['Nous accueillons aussi les '
                                                                                              'suggestions de ressources utiles '
                                                                                              'à notre communauté.',
                                                                                              'Pia tunakaribisha mapendekezo ya '
                                                                                              'nyenzo muhimu zinazoweza '
                                                                                              'kuisaidia jamii ya kanisa letu.'],
 'We recognize the importance of respecting the privacy and dignity of individuals and families within our church community.': ['Nous '
                                                                                                                                'reconnaissons '
                                                                                                                                "l'importance "
                                                                                                                                'de '
                                                                                                                                'respecter '
                                                                                                                                'la '
                                                                                                                                'vie '
                                                                                                                                'privée '
                                                                                                                                'et '
                                                                                                                                'la '
                                                                                                                                'dignité '
                                                                                                                                'des '
                                                                                                                                'personnes '
                                                                                                                                'et '
                                                                                                                                'des '
                                                                                                                                'familles '
                                                                                                                                'de '
                                                                                                                                'notre '
                                                                                                                                'communauté.',
                                                                                                                                'Tunatambua '
                                                                                                                                'umuhimu '
                                                                                                                                'wa '
                                                                                                                                'kuheshimu '
                                                                                                                                'faragha '
                                                                                                                                'na '
                                                                                                                                'utu '
                                                                                                                                'wa '
                                                                                                                                'watu '
                                                                                                                                'na '
                                                                                                                                'familia '
                                                                                                                                'katika '
                                                                                                                                'jamii '
                                                                                                                                'ya '
                                                                                                                                'kanisa '
                                                                                                                                'letu.'],
 'We recognize the importance of responsible stewardship and appreciate every contribution made to support our church.': ['Nous '
                                                                                                                          'reconnaissons '
                                                                                                                          "l'importance "
                                                                                                                          "d'une "
                                                                                                                          'gestion '
                                                                                                                          'responsable '
                                                                                                                          'des '
                                                                                                                          'ressources '
                                                                                                                          'et '
                                                                                                                          'apprécions '
                                                                                                                          'chaque '
                                                                                                                          'contribution '
                                                                                                                          'au '
                                                                                                                          'soutien '
                                                                                                                          'de '
                                                                                                                          'notre '
                                                                                                                          'église.',
                                                                                                                          'Tunatambua '
                                                                                                                          'umuhimu '
                                                                                                                          'wa '
                                                                                                                          'usimamizi '
                                                                                                                          'wa '
                                                                                                                          'rasilimali '
                                                                                                                          'kwa '
                                                                                                                          'uwajibikaji '
                                                                                                                          'na '
                                                                                                                          'tunathamini '
                                                                                                                          'kila '
                                                                                                                          'mchango '
                                                                                                                          'unaotolewa '
                                                                                                                          'kusaidia '
                                                                                                                          'kanisa '
                                                                                                                          'letu.'],
 'We sincerely appreciate your prayers, encouragement and financial support. Thank you for being part of the work of Body of Christ Church.': ['Nous '
                                                                                                                                               'apprécions '
                                                                                                                                               'sincèrement '
                                                                                                                                               'vos '
                                                                                                                                               'prières, '
                                                                                                                                               'vos '
                                                                                                                                               'encouragements '
                                                                                                                                               'et '
                                                                                                                                               'votre '
                                                                                                                                               'soutien '
                                                                                                                                               'financier. '
                                                                                                                                               'Merci '
                                                                                                                                               'de '
                                                                                                                                               'participer '
                                                                                                                                               'à '
                                                                                                                                               "l'œuvre "
                                                                                                                                               'de '
                                                                                                                                               'Body '
                                                                                                                                               'of '
                                                                                                                                               'Christ '
                                                                                                                                               'Church.',
                                                                                                                                               'Tunathamini '
                                                                                                                                               'kwa '
                                                                                                                                               'dhati '
                                                                                                                                               'maombi, '
                                                                                                                                               'maneno '
                                                                                                                                               'ya '
                                                                                                                                               'kutia '
                                                                                                                                               'moyo '
                                                                                                                                               'na '
                                                                                                                                               'msaada '
                                                                                                                                               'wako '
                                                                                                                                               'wa '
                                                                                                                                               'kifedha. '
                                                                                                                                               'Asante '
                                                                                                                                               'kwa '
                                                                                                                                               'kushiriki '
                                                                                                                                               'katika '
                                                                                                                                               'kazi '
                                                                                                                                               'ya '
                                                                                                                                               'Body '
                                                                                                                                               'of '
                                                                                                                                               'Christ '
                                                                                                                                               'Church.'],
 'Web Page': ['Page web', 'Ukurasa wa Tovuti'],
 'Weekly Bible Study Notes': ["Notes hebdomadaires d'étude biblique", 'Maelezo ya Kila Wiki ya Masomo ya Biblia'],
 'What Your Generosity Can Support': ['Ce que votre générosité peut soutenir', 'Mambo Ambayo Ukarimu Wako Unaweza Kusaidia'],
 'What can I learn from it?': ['Que puis-je en apprendre ?', 'Ninaweza kujifunza nini kutokana nayo?'],
 'What does it teach me about God?': ["Que m'enseigne-t-il sur Dieu ?", 'Inanifundisha nini kuhusu Mungu?'],
 'What does this passage say?': ['Que dit ce passage ?', 'Kifungu hiki kinasema nini?'],
 'When a document is available, select its download button to access the file.': ["Lorsqu'un document est disponible, "
                                                                                  'sélectionnez son bouton de téléchargement '
                                                                                  'pour accéder au fichier.',
                                                                                  'Waraka unapopatikana, chagua kitufe chake cha '
                                                                                  'kupakua ili kufikia faili.'],
 'When families practice patience, kindness and forgiveness, they create opportunities to reflect the love of Christ.': ['Lorsque '
                                                                                                                         'les '
                                                                                                                         'familles '
                                                                                                                         'pratiquent '
                                                                                                                         'la '
                                                                                                                         'patience, '
                                                                                                                         'la '
                                                                                                                         'bonté '
                                                                                                                         'et le '
                                                                                                                         'pardon, '
                                                                                                                         'elles '
                                                                                                                         'peuvent '
                                                                                                                         'refléter '
                                                                                                                         "l'amour "
                                                                                                                         'de '
                                                                                                                         'Christ.',
                                                                                                                         'Familia '
                                                                                                                         'zinapojizoeza '
                                                                                                                         'kuwa '
                                                                                                                         'na '
                                                                                                                         'subira, '
                                                                                                                         'wema '
                                                                                                                         'na '
                                                                                                                         'msamaha, '
                                                                                                                         'zinapata '
                                                                                                                         'nafasi '
                                                                                                                         'za '
                                                                                                                         'kuakisi '
                                                                                                                         'upendo '
                                                                                                                         'wa '
                                                                                                                         'Kristo.'],
 'Where can I find previous sermons?': ['Où trouver les prédications précédentes ?', 'Ninaweza kupata wapi mahubiri yaliyopita?'],
 'Whether you are a church member, a new visitor or someone seeking to grow in faith, we invite you to explore our collection of helpful resources.': ['Que '
                                                                                                                                                       'vous '
                                                                                                                                                       'soyez '
                                                                                                                                                       'membre '
                                                                                                                                                       'de '
                                                                                                                                                       "l'église, "
                                                                                                                                                       'nouveau '
                                                                                                                                                       'visiteur '
                                                                                                                                                       'ou '
                                                                                                                                                       'en '
                                                                                                                                                       'quête '
                                                                                                                                                       'de '
                                                                                                                                                       'croissance '
                                                                                                                                                       'dans '
                                                                                                                                                       'la '
                                                                                                                                                       'foi, '
                                                                                                                                                       'nous '
                                                                                                                                                       'vous '
                                                                                                                                                       'invitons '
                                                                                                                                                       'à '
                                                                                                                                                       'découvrir '
                                                                                                                                                       'notre '
                                                                                                                                                       'collection '
                                                                                                                                                       'de '
                                                                                                                                                       'ressources '
                                                                                                                                                       'utiles.',
                                                                                                                                                       'Iwe '
                                                                                                                                                       'wewe '
                                                                                                                                                       'ni '
                                                                                                                                                       'mshiriki '
                                                                                                                                                       'wa '
                                                                                                                                                       'kanisa, '
                                                                                                                                                       'mgeni '
                                                                                                                                                       'mpya '
                                                                                                                                                       'au '
                                                                                                                                                       'mtu '
                                                                                                                                                       'anayetafuta '
                                                                                                                                                       'kukua '
                                                                                                                                                       'katika '
                                                                                                                                                       'imani, '
                                                                                                                                                       'tunakualika '
                                                                                                                                                       'uchunguze '
                                                                                                                                                       'mkusanyiko '
                                                                                                                                                       'wetu '
                                                                                                                                                       'wa '
                                                                                                                                                       'nyenzo '
                                                                                                                                                       'muhimu.'],
 'Who can I contact about my donation?': ['Qui puis-je contacter au sujet de mon don ?',
                                          'Ninaweza kuwasiliana na nani kuhusu mchango wangu?'],
 'Why We Give': ['Pourquoi nous donnons', 'Kwa Nini Tunatoa'],
 'Why are some documents unavailable?': ['Pourquoi certains documents sont-ils indisponibles ?',
                                         'Kwa nini baadhi ya nyaraka hazipatikani?'],
 'With Gratitude': ['Avec gratitude', 'Kwa Shukrani'],
 'Worship': ['Adoration', 'Ibada'],
 'Worship With Us': ['Adorez Dieu avec nous', 'Abudu Pamoja Nasi'],
 'Worship and Ministry': ['Culte et ministère', 'Ibada na Huduma'],
 'Worship and Music': ['Louange et musique', 'Ibada na Muziki'],
 'Yes. Contact our church team to inquire about available Bible study resources.': ['Oui. Contactez notre équipe pour connaître '
                                                                                    "les ressources d'étude biblique "
                                                                                    'disponibles.',
                                                                                    'Ndiyo. Wasiliana na timu ya kanisa letu '
                                                                                    'kuuliza kuhusu nyenzo za kujifunza Biblia '
                                                                                    'zinazopatikana.'],
 'You can choose your donation amount and select from the available payment methods on the donation platform.': ['Vous pouvez '
                                                                                                                 'choisir le '
                                                                                                                 'montant de '
                                                                                                                 'votre don et '
                                                                                                                 "l'un des "
                                                                                                                 'moyens de '
                                                                                                                 'paiement '
                                                                                                                 'disponibles '
                                                                                                                 'sur la '
                                                                                                                 'plateforme de '
                                                                                                                 'dons.',
                                                                                                                 'Unaweza '
                                                                                                                 'kuchagua kiasi '
                                                                                                                 'cha mchango '
                                                                                                                 'wako na njia '
                                                                                                                 'mojawapo ya '
                                                                                                                 'malipo '
                                                                                                                 'inayopatikana '
                                                                                                                 'kwenye jukwaa '
                                                                                                                 'la utoaji.'],
 'You do not need to become a church member before supporting our church through a voluntary donation.': ["Vous n'avez pas "
                                                                                                          "besoin d'être membre "
                                                                                                          "de l'église pour la "
                                                                                                          'soutenir par un don '
                                                                                                          'volontaire.',
                                                                                                          'Huhitaji kuwa '
                                                                                                          'mshiriki wa kanisa '
                                                                                                          'kabla ya kulisaidia '
                                                                                                          'kupitia mchango wa '
                                                                                                          'hiari.'],
 'You may share links to our publicly available resources. Please obtain appropriate permission before reproducing or distributing copyrighted materials.': ['Vous '
                                                                                                                                                             'pouvez '
                                                                                                                                                             'partager '
                                                                                                                                                             'les '
                                                                                                                                                             'liens '
                                                                                                                                                             'vers '
                                                                                                                                                             'nos '
                                                                                                                                                             'ressources '
                                                                                                                                                             'publiques. '
                                                                                                                                                             'Veuillez '
                                                                                                                                                             'obtenir '
                                                                                                                                                             'les '
                                                                                                                                                             'autorisations '
                                                                                                                                                             'appropriées '
                                                                                                                                                             'avant '
                                                                                                                                                             'de '
                                                                                                                                                             'reproduire '
                                                                                                                                                             'ou '
                                                                                                                                                             'de '
                                                                                                                                                             'distribuer '
                                                                                                                                                             'des '
                                                                                                                                                             'documents '
                                                                                                                                                             'protégés '
                                                                                                                                                             'par '
                                                                                                                                                             'le '
                                                                                                                                                             'droit '
                                                                                                                                                             "d'auteur.",
                                                                                                                                                             'Unaweza '
                                                                                                                                                             'kushiriki '
                                                                                                                                                             'viungo '
                                                                                                                                                             'vya '
                                                                                                                                                             'nyenzo '
                                                                                                                                                             'zetu '
                                                                                                                                                             'za '
                                                                                                                                                             'umma. '
                                                                                                                                                             'Tafadhali '
                                                                                                                                                             'pata '
                                                                                                                                                             'ruhusa '
                                                                                                                                                             'inayofaa '
                                                                                                                                                             'kabla '
                                                                                                                                                             'ya '
                                                                                                                                                             'kunakili '
                                                                                                                                                             'au '
                                                                                                                                                             'kusambaza '
                                                                                                                                                             'nyenzo '
                                                                                                                                                             'zinazolindwa '
                                                                                                                                                             'na '
                                                                                                                                                             'hakimiliki.'],
 'You will be redirected to our third-party donation platform, Zeffy, in a new browser tab.': ['Vous serez redirigé vers notre '
                                                                                               'plateforme de dons tierce, '
                                                                                               'Zeffy, dans un nouvel onglet.',
                                                                                               'Utaelekezwa kwenye jukwaa letu '
                                                                                               'la utoaji la mhusika mwingine, '
                                                                                               'Zeffy, katika kichupo kipya cha '
                                                                                               'kivinjari.'],
 'Your contributions can help strengthen our church and create opportunities to serve others.': ['Vos contributions peuvent '
                                                                                                 'fortifier notre église et '
                                                                                                 'créer des occasions de servir '
                                                                                                 'les autres.',
                                                                                                 'Michango yako inaweza '
                                                                                                 'kuimarisha kanisa letu na '
                                                                                                 'kuunda fursa za kuwatumikia '
                                                                                                 'wengine.'],
 'Your generosity helps us serve our community, strengthen our church and share the love of Jesus Christ.': ['Votre générosité '
                                                                                                             'nous aide à servir '
                                                                                                             'notre communauté, '
                                                                                                             'à fortifier notre '
                                                                                                             'église et à '
                                                                                                             "partager l'amour "
                                                                                                             'de Jésus-Christ.',
                                                                                                             'Ukarimu wako '
                                                                                                             'unatusaidia '
                                                                                                             'kuitumikia jamii '
                                                                                                             'yetu, kuimarisha '
                                                                                                             'kanisa letu na '
                                                                                                             'kushiriki upendo '
                                                                                                             'wa Yesu Kristo.'],
 'Your gifts, interests and experiences can provide opportunities to serve others and glorify God.': ['Vos dons, vos intérêts et '
                                                                                                      'vos expériences peuvent '
                                                                                                      'vous donner des occasions '
                                                                                                      'de servir les autres et '
                                                                                                      'de glorifier Dieu.',
                                                                                                      'Karama, mambo unayopenda '
                                                                                                      'na uzoefu wako vinaweza '
                                                                                                      'kukupa nafasi za '
                                                                                                      'kuwatumikia wengine na '
                                                                                                      'kumtukuza Mungu.'],
 'Youth': ['Jeunesse', 'Vijana'],
 'Youth Ministry': ['Ministère des jeunes', 'Huduma ya Vijana'],
 'Youth and Family Ministry': ['Ministère des jeunes et des familles', 'Huduma ya Vijana na Familia'],
 '“Behold, how good and how pleasant it is for brethren to dwell together in unity!”': ["« Voici, qu'il est bon et agréable que "
                                                                                        'des frères demeurent ensemble dans '
                                                                                        "l'unité ! »",
                                                                                        '“Tazama, jinsi ilivyo vizuri na '
                                                                                        'kupendeza ndugu kuishi pamoja kwa '
                                                                                        'umoja!”'],
 '“Every man according as he purposeth in his heart, so let him give; not grudgingly, or of necessity: for God loveth a cheerful giver.”': ['« '
                                                                                                                                            'Que '
                                                                                                                                            'chacun '
                                                                                                                                            'donne '
                                                                                                                                            'comme '
                                                                                                                                            'il '
                                                                                                                                            "l'a "
                                                                                                                                            'résolu '
                                                                                                                                            'en '
                                                                                                                                            'son '
                                                                                                                                            'cœur, '
                                                                                                                                            'sans '
                                                                                                                                            'regret '
                                                                                                                                            'ni '
                                                                                                                                            'contrainte, '
                                                                                                                                            'car '
                                                                                                                                            'Dieu '
                                                                                                                                            'aime '
                                                                                                                                            'celui '
                                                                                                                                            'qui '
                                                                                                                                            'donne '
                                                                                                                                            'avec '
                                                                                                                                            'joie. '
                                                                                                                                            '»',
                                                                                                                                            '“Kila '
                                                                                                                                            'mtu '
                                                                                                                                            'na '
                                                                                                                                            'atoe '
                                                                                                                                            'kama '
                                                                                                                                            'alivyokusudia '
                                                                                                                                            'moyoni '
                                                                                                                                            'mwake, '
                                                                                                                                            'si '
                                                                                                                                            'kwa '
                                                                                                                                            'huzuni '
                                                                                                                                            'wala '
                                                                                                                                            'kwa '
                                                                                                                                            'kulazimishwa, '
                                                                                                                                            'kwa '
                                                                                                                                            'maana '
                                                                                                                                            'Mungu '
                                                                                                                                            'humpenda '
                                                                                                                                            'atoaye '
                                                                                                                                            'kwa '
                                                                                                                                            'furaha.”'],
 '“It is more blessed to give than to receive.”': ["« Il y a plus de bonheur à donner qu'à recevoir. »",
                                                   '“Ni heri kutoa kuliko kupokea.”'],
 '“Pray without ceasing.”': ['« Priez sans cesse. »', '“Ombeni bila kukoma.”'],
 '“Study to shew thyself approved unto God, a workman that needeth not to be ashamed, rightly dividing the word of truth.”': ['« '
                                                                                                                              'Efforce-toi '
                                                                                                                              'de '
                                                                                                                              'te '
                                                                                                                              'présenter '
                                                                                                                              'devant '
                                                                                                                              'Dieu '
                                                                                                                              'comme '
                                                                                                                              'un '
                                                                                                                              'homme '
                                                                                                                              'approuvé, '
                                                                                                                              'un '
                                                                                                                              'ouvrier '
                                                                                                                              'qui '
                                                                                                                              "n'a "
                                                                                                                              'pas '
                                                                                                                              'à '
                                                                                                                              'rougir, '
                                                                                                                              'qui '
                                                                                                                              'expose '
                                                                                                                              'avec '
                                                                                                                              'justesse '
                                                                                                                              'la '
                                                                                                                              'parole '
                                                                                                                              'de '
                                                                                                                              'vérité. '
                                                                                                                              '»',
                                                                                                                              '“Jitahidi '
                                                                                                                              'kujionyesha '
                                                                                                                              'mbele '
                                                                                                                              'za '
                                                                                                                              'Mungu '
                                                                                                                              'kuwa '
                                                                                                                              'umekubaliwa, '
                                                                                                                              'mtenda '
                                                                                                                              'kazi '
                                                                                                                              'asiye '
                                                                                                                              'na '
                                                                                                                              'sababu '
                                                                                                                              'ya '
                                                                                                                              'kuona '
                                                                                                                              'aibu, '
                                                                                                                              'ukilitumia '
                                                                                                                              'kwa '
                                                                                                                              'usahihi '
                                                                                                                              'neno '
                                                                                                                              'la '
                                                                                                                              'kweli.”'],
 '“Thy word is a lamp unto my feet, and a light unto my path.”': ['« Ta parole est une lampe à mes pieds et une lumière sur mon '
                                                                  'sentier. »',
                                                                  '“Neno lako ni taa ya miguu yangu na nuru ya njia yangu.”'],
 '“Trust in the LORD with all thine heart; and lean not unto thine own understanding.”': ["« Confie-toi en l'Éternel de tout ton "
                                                                                          "cœur et ne t'appuie pas sur ta propre "
                                                                                          'intelligence. »',
                                                                                          '“Mtumaini BWANA kwa moyo wako wote, '
                                                                                          'wala usitegemee ufahamu wako '
                                                                                          'mwenyewe.”']}
MESSAGES = {'blog_category_all': ['All Articles', 'Tous les articles', 'Makala Zote'],
 'blog_category_community': ['Community', 'Communauté', 'Jamii'],
 'blog_category_events': ['Events', 'Événements', 'Matukio'],
 'blog_category_faith': ['Faith', 'Foi', 'Imani'],
 'blog_category_family': ['Family', 'Famille', 'Familia'],
 'blog_category_prayer': ['Prayer', 'Prière', 'Maombi'],
 'blog_category_youth': ['Youth', 'Jeunesse', 'Vijana'],
 'blog_count': ['Showing {count} of {total} articles.',
                '{count} article(s) sur {total} affiché(s).',
                'Makala {count} kati ya {total} zinaonyeshwa.'],
 'blog_filter_label': ['Filter articles by category', 'Filtrer les articles par catégorie', 'Chuja makala kwa kategoria'],
 'gallery_count': ['Showing {count} of {total} photographs.',
                   '{count} photo(s) sur {total} affichée(s).',
                   'Picha {count} kati ya {total} zinaonyeshwa.'],
 'reset_filters': ['Reset Filters', 'Réinitialiser les filtres', 'Weka Vichujio Upya'],
 'resource_count': ['Showing {count} of {total} resources.',
                    '{count} ressource(s) sur {total} affichée(s).',
                    'Nyenzo {count} kati ya {total} zinaonyeshwa.']}
JS_ORIGINAL_HASH = {'blog': '64087941312b8018b53dbe16355d6ccc4aaf42cbabedc281208a1dbf97f4d458',
 'gallery': '72439620468eba3917a36cf0cb375f2768f9720aade9008972ce289a8a388348',
 'resources': 'c74500168c2eb1011616434d2f1b7926a77f9cd346eb94ea6716ace201802be0'}
JS_UPDATES = {'blog': '/* =========================================\n'
         '   BODY OF CHRIST CHURCH\n'
         '   Interactive Church Blog\n'
         '   ========================================= */\n'
         '\n'
         '"use strict";\n'
         '\n'
         'document.addEventListener("DOMContentLoaded", () => {\n'
         '\n'
         '    function t(key, fallback, values = {}) {\n'
         '        const text = window.churchI18n?.t("library_ui." + key, fallback) ?? fallback;\n'
         '        return text.replace(/\\{(\\w+)\\}/g, (match, name) =>\n'
         '            Object.hasOwn(values, name) ? String(values[name]) : match\n'
         '        );\n'
         '    }\n'
         '\n'
         '\n'
         '    const controls = document.getElementById("blog-controls");\n'
         '    const searchInput = document.getElementById("search-input");\n'
         '    const featured = document.getElementById("featured");\n'
         '    const noResults = document.getElementById("no-results");\n'
         '\n'
         '    const posts = Array.from(\n'
         '        document.querySelectorAll(".blog-post[data-category]")\n'
         '    );\n'
         '\n'
         '    if (!controls || !searchInput || !posts.length) return;\n'
         '\n'
         '    const searchForm = searchInput.closest("form");\n'
         '\n'
         '    let selectedCategory = "all";\n'
         '\n'
         '\n'
         '    /* =====================================\n'
         '       1. ENABLE SEARCH\n'
         '       ===================================== */\n'
         '\n'
         '    searchInput.disabled = false;\n'
         '\n'
         '    searchForm?.querySelectorAll("button").forEach(button => {\n'
         '        button.disabled = false;\n'
         '    });\n'
         '\n'
         '\n'
         '    /* =====================================\n'
         '       2. NORMALIZE SEARCH TEXT\n'
         '       ===================================== */\n'
         '\n'
         '    function normalize(value) {\n'
         '\n'
         '        return String(value || "")\n'
         '            .toLowerCase()\n'
         '            .normalize("NFD")\n'
         '            .replace(/[\\u0300-\\u036f]/g, "")\n'
         '            .replace(/\\s+/g, " ")\n'
         '            .trim();\n'
         '\n'
         '    }\n'
         '\n'
         '\n'
         '    /* =====================================\n'
         '       3. GENERATE CATEGORY FILTERS\n'
         '       ===================================== */\n'
         '\n'
         '    const categories = [\n'
         '        "all",\n'
         '        ...new Set(\n'
         '            posts.map(post => post.dataset.category)\n'
         '        )\n'
         '    ];\n'
         '\n'
         '    const filters = document.createElement("div");\n'
         '\n'
         '    filters.className = "blog-filter-controls";\n'
         '\n'
         '    filters.setAttribute("role", "group");\n'
         '\n'
         '    filters.setAttribute(\n'
         '        "aria-label",\n'
         '        t("blog_filter_label", "Filter articles by category")\n'
         '    );\n'
         '\n'
         '    function categoryLabel(category) {\n'
         '        const fallback = category === "all" ? "All Articles" :\n'
         '            category.replace(/-/g, " ").replace(/\\b\\w/g, letter => letter.toUpperCase());\n'
         '        return t("blog_category_" + category, fallback);\n'
         '    }\n'
         '\n'
         '    categories.forEach(category => {\n'
         '\n'
         '        const button = document.createElement("button");\n'
         '\n'
         '        button.type = "button";\n'
         '\n'
         '        button.className = "filter-button";\n'
         '\n'
         '        button.dataset.filter = category;\n'
         '\n'
         '        button.textContent = categoryLabel(category);\n'
         '\n'
         '        button.addEventListener("click", () => {\n'
         '\n'
         '            selectedCategory = category;\n'
         '\n'
         '            filterPosts();\n'
         '\n'
         '        });\n'
         '\n'
         '        filters.appendChild(button);\n'
         '\n'
         '    });\n'
         '\n'
         '    searchForm?.after(filters);\n'
         '\n'
         '    if (!searchForm) {\n'
         '        controls.appendChild(filters);\n'
         '    }\n'
         '\n'
         '\n'
         '    /* =====================================\n'
         '       4. RESULTS STATUS\n'
         '       ===================================== */\n'
         '\n'
         '    const status = document.createElement("p");\n'
         '\n'
         '    status.className = "blog-results-status";\n'
         '\n'
         '    status.setAttribute("role", "status");\n'
         '\n'
         '    status.setAttribute("aria-live", "polite");\n'
         '\n'
         '    filters.after(status);\n'
         '\n'
         '\n'
         '    /* =====================================\n'
         '       5. SEARCH AND FILTER ARTICLES\n'
         '       ===================================== */\n'
         '\n'
         '    function filterPosts() {\n'
         '\n'
         '        const query = normalize(searchInput.value);\n'
         '\n'
         '        const words = query.split(" ").filter(Boolean);\n'
         '\n'
         '        let visibleCount = 0;\n'
         '\n'
         '        posts.forEach(post => {\n'
         '\n'
         '            const category = post.dataset.category;\n'
         '\n'
         '            const content = normalize([\n'
         '\n'
         '                post.textContent,\n'
         '                post.dataset.tags,\n'
         '                category\n'
         '\n'
         '            ].join(" "));\n'
         '\n'
         '            const matchesCategory =\n'
         '\n'
         '                selectedCategory === "all" ||\n'
         '                category === selectedCategory;\n'
         '\n'
         '            const matchesSearch = words.every(word =>\n'
         '\n'
         '                content.includes(word)\n'
         '\n'
         '            );\n'
         '\n'
         '            const visible =\n'
         '                matchesCategory && matchesSearch;\n'
         '\n'
         '            post.hidden = !visible;\n'
         '\n'
         '            if (visible) {\n'
         '                visibleCount++;\n'
         '            }\n'
         '\n'
         '        });\n'
         '\n'
         '\n'
         '        /* FEATURED ARTICLE */\n'
         '\n'
         '        if (featured) {\n'
         '\n'
         '            featured.hidden = !posts.some(post =>\n'
         '\n'
         '                featured.contains(post) && !post.hidden\n'
         '\n'
         '            );\n'
         '\n'
         '        }\n'
         '\n'
         '\n'
         '        /* UPDATE CATEGORY BUTTONS */\n'
         '\n'
         '        filters.querySelectorAll("[data-filter]")\n'
         '            .forEach(button => {\n'
         '\n'
         '                const active =\n'
         '                    button.dataset.filter === selectedCategory;\n'
         '\n'
         '                button.classList.toggle("active", active);\n'
         '\n'
         '                button.setAttribute(\n'
         '                    "aria-pressed",\n'
         '                    String(active)\n'
         '                );\n'
         '\n'
         '            });\n'
         '\n'
         '\n'
         '        /* UPDATE RESULTS */\n'
         '\n'
         '        status.textContent =\n'
         '            t("blog_count", "Showing {count} of {total} articles.", {count: visibleCount, total: posts.length});\n'
         '\n'
         '        if (noResults) {\n'
         '\n'
         '            noResults.hidden = visibleCount !== 0;\n'
         '\n'
         '        }\n'
         '\n'
         '    }\n'
         '\n'
         '\n'
         '    /* =====================================\n'
         '       6. SEARCH EVENTS\n'
         '       ===================================== */\n'
         '\n'
         '    searchInput.addEventListener("input", filterPosts);\n'
         '\n'
         '    searchForm?.addEventListener("submit", event => {\n'
         '\n'
         '        event.preventDefault();\n'
         '\n'
         '        filterPosts();\n'
         '\n'
         '    });\n'
         '\n'
         '\n'
         '    /* =====================================\n'
         '       7. RESET SEARCH\n'
         '       ===================================== */\n'
         '\n'
         '    const resetButton = document.createElement("button");\n'
         '\n'
         '    resetButton.type = "button";\n'
         '\n'
         '    resetButton.className = "btn btn-secondary";\n'
         '\n'
         '    resetButton.textContent = t("reset_filters", "Reset Filters");\n'
         '\n'
         '    resetButton.addEventListener("click", () => {\n'
         '\n'
         '        searchInput.value = "";\n'
         '\n'
         '        selectedCategory = "all";\n'
         '\n'
         '        filterPosts();\n'
         '\n'
         '        searchInput.focus();\n'
         '\n'
         '    });\n'
         '\n'
         '    filters.appendChild(resetButton);\n'
         '\n'
         '\n'
         '    /* =====================================\n'
         '       8. SUPPORT DIRECT ARTICLE LINKS\n'
         '       ===================================== */\n'
         '\n'
         '    function revealLinkedArticle() {\n'
         '\n'
         '        const id = window.location.hash.slice(1);\n'
         '\n'
         '        if (!id) return;\n'
         '\n'
         '        const post = posts.find(article => article.id === id);\n'
         '\n'
         '        if (!post) return;\n'
         '\n'
         '        if (post.hidden) {\n'
         '\n'
         '            searchInput.value = "";\n'
         '\n'
         '            selectedCategory = "all";\n'
         '\n'
         '            filterPosts();\n'
         '\n'
         '        }\n'
         '\n'
         '        post.scrollIntoView({\n'
         '            block: "start"\n'
         '        });\n'
         '\n'
         '    }\n'
         '\n'
         '    window.addEventListener(\n'
         '        "hashchange",\n'
         '        revealLinkedArticle\n'
         '    );\n'
         '\n'
         '\n'
         '    /* =====================================\n'
         '       9. INITIALIZE\n'
         '       ===================================== */\n'
         '\n'
         '    filterPosts();\n'
         '\n'
         '    revealLinkedArticle();\n'
         '\n'
         '    document.addEventListener("church-language-changed", () => {\n'
         '        filters.setAttribute("aria-label", t("blog_filter_label", "Filter articles by category"));\n'
         '        filters.querySelectorAll("[data-filter]").forEach(button => {\n'
         '            button.textContent = categoryLabel(button.dataset.filter);\n'
         '        });\n'
         '        resetButton.textContent = t("reset_filters", "Reset Filters");\n'
         '        filterPosts();\n'
         '    });\n'
         '\n'
         '});\n',
 'gallery': '/* =========================================\n'
            '   BODY OF CHRIST CHURCH\n'
            '   Interactive Photo Gallery\n'
            '   ========================================= */\n'
            '\n'
            '"use strict";\n'
            '\n'
            'document.addEventListener("DOMContentLoaded", () => {\n'
            '\n'
            '    function t(key, fallback, values = {}) {\n'
            '        const text = window.churchI18n?.t("library_ui." + key, fallback) ?? fallback;\n'
            '        return text.replace(/\\{(\\w+)\\}/g, (match, name) =>\n'
            '            Object.hasOwn(values, name) ? String(values[name]) : match\n'
            '        );\n'
            '    }\n'
            '\n'
            '\n'
            '    const grid = document.getElementById("gallery-grid");\n'
            '\n'
            '    if (!grid) return;\n'
            '\n'
            '    const items = Array.from(\n'
            '        grid.querySelectorAll(".gallery-item")\n'
            '    );\n'
            '\n'
            '    const filters = document.getElementById("gallery-filters");\n'
            '\n'
            '    const filterButtons = document.querySelectorAll(\n'
            '        "#gallery-filters [data-filter]"\n'
            '    );\n'
            '\n'
            '    const emptyState = document.querySelector(\n'
            '        ".gallery-empty-state"\n'
            '    );\n'
            '\n'
            '    const status = document.querySelector(".gallery-status");\n'
            '\n'
            '    const resetButton = document.getElementById(\n'
            '        "reset-gallery-filter"\n'
            '    );\n'
            '\n'
            '    let visibleItems = [...items];\n'
            '    let currentIndex = 0;\n'
            '    let selectedCategory = "all";\n'
            '\n'
            '\n'
            '    /* =====================================\n'
            '       1. GALLERY FILTERING\n'
            '       ===================================== */\n'
            '\n'
            '    function filterGallery(category) {\n'
            '        selectedCategory = category;\n'
            '\n'
            '        visibleItems = [];\n'
            '\n'
            '        items.forEach(item => {\n'
            '\n'
            '            const matches =\n'
            '                category === "all" ||\n'
            '                item.dataset.category === category;\n'
            '\n'
            '            item.hidden = !matches;\n'
            '\n'
            '            if (matches) {\n'
            '                visibleItems.push(item);\n'
            '            }\n'
            '\n'
            '        });\n'
            '\n'
            '        filterButtons.forEach(button => {\n'
            '\n'
            '            const active = button.dataset.filter === category;\n'
            '\n'
            '            button.classList.toggle("active", active);\n'
            '\n'
            '            button.setAttribute(\n'
            '                "aria-pressed",\n'
            '                String(active)\n'
            '            );\n'
            '\n'
            '        });\n'
            '\n'
            '        if (emptyState) {\n'
            '            emptyState.hidden = visibleItems.length !== 0;\n'
            '        }\n'
            '\n'
            '        if (status) {\n'
            '\n'
            '            const count = visibleItems.length;\n'
            '\n'
            '            status.hidden = false;\n'
            '\n'
            '            status.textContent =\n'
            '                t("gallery_count", "Showing {count} of {total} photographs.", {count, total: items.length});\n'
            '\n'
            '        }\n'
            '\n'
            '    }\n'
            '\n'
            '    filterButtons.forEach(button => {\n'
            '\n'
            '        button.addEventListener("click", () => {\n'
            '\n'
            '            filterGallery(button.dataset.filter);\n'
            '\n'
            '        });\n'
            '\n'
            '    });\n'
            '\n'
            '    resetButton?.addEventListener("click", () => {\n'
            '\n'
            '        filterGallery("all");\n'
            '\n'
            '        filters?.querySelector(\'[data-filter="all"]\')?.focus();\n'
            '\n'
            '    });\n'
            '\n'
            '    if (filters) {\n'
            '        filters.hidden = false;\n'
            '    }\n'
            '\n'
            '    filterGallery("all");\n'
            '    document.addEventListener("church-language-changed", () => filterGallery(selectedCategory));\n'
            '\n'
            '\n'
            '    /* =====================================\n'
            '       2. PHOTO VIEWER\n'
            '       ===================================== */\n'
            '\n'
            '    const dialog = document.getElementById("gallery-lightbox");\n'
            '\n'
            '    const viewerImage = document.getElementById("lightbox-image");\n'
            '\n'
            '    const caption = document.getElementById("lightbox-caption");\n'
            '\n'
            '    const counter = document.getElementById("lightbox-counter");\n'
            '\n'
            '    const previousButton = document.getElementById(\n'
            '        "lightbox-previous"\n'
            '    );\n'
            '\n'
            '    const nextButton = document.getElementById(\n'
            '        "lightbox-next"\n'
            '    );\n'
            '\n'
            '    if (\n'
            '        !dialog ||\n'
            '        !viewerImage ||\n'
            '        !caption ||\n'
            '        !counter ||\n'
            '        !previousButton ||\n'
            '        !nextButton ||\n'
            '        typeof dialog.showModal !== "function"\n'
            '    ) return;\n'
            '\n'
            '\n'
            '    /* =====================================\n'
            '       3. DISPLAY PHOTOGRAPH\n'
            '       ===================================== */\n'
            '\n'
            '    function showPhoto(index) {\n'
            '\n'
            '        if (!visibleItems.length) return;\n'
            '\n'
            '        currentIndex = (\n'
            '            index + visibleItems.length\n'
            '        ) % visibleItems.length;\n'
            '\n'
            '        const item = visibleItems[currentIndex];\n'
            '\n'
            '        const image = item.querySelector("img");\n'
            '\n'
            '        const link = item.querySelector(\n'
            '            ".gallery-image-link"\n'
            '        );\n'
            '\n'
            '        const title = item.querySelector(\n'
            '            ".gallery-caption h3"\n'
            '        );\n'
            '\n'
            '        const description = item.querySelector(\n'
            '            ".gallery-caption p"\n'
            '        );\n'
            '\n'
            '        const credit = item.querySelector(\n'
            '            ".gallery-caption small"\n'
            '        );\n'
            '\n'
            '        if (!image) return;\n'
            '\n'
            '        viewerImage.src = link?.href || image.src;\n'
            '        viewerImage.alt = image.alt;\n'
            '        viewerImage.hidden = false;\n'
            '\n'
            '        caption.textContent = [\n'
            '            title?.textContent.trim(),\n'
            '            description?.textContent.trim(),\n'
            '            credit?.textContent.trim()\n'
            '        ].filter(Boolean).join(" — ");\n'
            '\n'
            '        counter.textContent =\n'
            '            `${currentIndex + 1} / ${visibleItems.length}`;\n'
            '\n'
            '        previousButton.disabled = visibleItems.length < 2;\n'
            '        nextButton.disabled = visibleItems.length < 2;\n'
            '\n'
            '    }\n'
            '\n'
            '\n'
            '    /* =====================================\n'
            '       4. OPEN PHOTO VIEWER\n'
            '       ===================================== */\n'
            '\n'
            '    let lastFocusedElement = null;\n'
            '\n'
            '    items.forEach(item => {\n'
            '\n'
            '        const link = item.querySelector(\n'
            '            ".gallery-image-link"\n'
            '        );\n'
            '\n'
            '        if (!link) return;\n'
            '\n'
            '        link.addEventListener("click", event => {\n'
            '\n'
            '            if (\n'
            '                event.ctrlKey ||\n'
            '                event.metaKey ||\n'
            '                event.shiftKey ||\n'
            '                event.altKey\n'
            '            ) return;\n'
            '\n'
            '            const index = visibleItems.indexOf(item);\n'
            '\n'
            '            if (index === -1) return;\n'
            '\n'
            '            event.preventDefault();\n'
            '\n'
            '            lastFocusedElement = link;\n'
            '\n'
            '            showPhoto(index);\n'
            '\n'
            '            if (!dialog.open) {\n'
            '                dialog.showModal();\n'
            '            }\n'
            '\n'
            '            document.body.classList.add("lightbox-open");\n'
            '\n'
            '        });\n'
            '\n'
            '    });\n'
            '\n'
            '\n'
            '    /* =====================================\n'
            '       5. PREVIOUS AND NEXT\n'
            '       ===================================== */\n'
            '\n'
            '    previousButton.addEventListener("click", () => {\n'
            '\n'
            '        showPhoto(currentIndex - 1);\n'
            '\n'
            '    });\n'
            '\n'
            '    nextButton.addEventListener("click", () => {\n'
            '\n'
            '        showPhoto(currentIndex + 1);\n'
            '\n'
            '    });\n'
            '\n'
            '\n'
            '    /* =====================================\n'
            '       6. KEYBOARD NAVIGATION\n'
            '       ===================================== */\n'
            '\n'
            '    dialog.addEventListener("keydown", event => {\n'
            '\n'
            '        if (event.key === "ArrowLeft") {\n'
            '\n'
            '            event.preventDefault();\n'
            '\n'
            '            showPhoto(currentIndex - 1);\n'
            '\n'
            '        }\n'
            '\n'
            '        if (event.key === "ArrowRight") {\n'
            '\n'
            '            event.preventDefault();\n'
            '\n'
            '            showPhoto(currentIndex + 1);\n'
            '\n'
            '        }\n'
            '\n'
            '    });\n'
            '\n'
            '\n'
            '    /* =====================================\n'
            '       7. CLOSE PHOTO VIEWER\n'
            '       ===================================== */\n'
            '\n'
            '    dialog.addEventListener("click", event => {\n'
            '\n'
            '        if (event.target === dialog) {\n'
            '\n'
            '            dialog.close();\n'
            '\n'
            '        }\n'
            '\n'
            '    });\n'
            '\n'
            '    dialog.addEventListener("close", () => {\n'
            '\n'
            '        document.body.classList.remove("lightbox-open");\n'
            '\n'
            '        viewerImage.hidden = true;\n'
            '\n'
            '        viewerImage.removeAttribute("src");\n'
            '\n'
            '        lastFocusedElement?.focus();\n'
            '\n'
            '    });\n'
            '\n'
            '    document.addEventListener("church-language-changed", () => {\n'
            '        if (dialog.open) showPhoto(currentIndex);\n'
            '    });\n'
            '\n'
            '});\n',
 'resources': '/* =========================================\n'
              '   BODY OF CHRIST CHURCH\n'
              '   Resource Library\n'
              '   ========================================= */\n'
              '\n'
              '"use strict";\n'
              '\n'
              'document.addEventListener("DOMContentLoaded", () => {\n'
              '\n'
              '    function t(key, fallback, values = {}) {\n'
              '        const text = window.churchI18n?.t("library_ui." + key, fallback) ?? fallback;\n'
              '        return text.replace(/\\{(\\w+)\\}/g, (match, name) =>\n'
              '            Object.hasOwn(values, name) ? String(values[name]) : match\n'
              '        );\n'
              '    }\n'
              '\n'
              '\n'
              '    const grid = document.getElementById("resource-grid");\n'
              '\n'
              '    const searchForm = document.getElementById(\n'
              '        "resource-search-form"\n'
              '    );\n'
              '\n'
              '    const searchInput = document.getElementById(\n'
              '        "search-input"\n'
              '    );\n'
              '\n'
              '    const filters = document.getElementById(\n'
              '        "resource-filters"\n'
              '    );\n'
              '\n'
              '    const status = document.getElementById(\n'
              '        "resource-results-status"\n'
              '    );\n'
              '\n'
              '    const emptyState = document.getElementById(\n'
              '        "resource-empty-state"\n'
              '    );\n'
              '\n'
              '    const resetButton = document.getElementById(\n'
              '        "reset-resource-filters"\n'
              '    );\n'
              '\n'
              '    if (!grid || !searchForm || !searchInput || !filters) return;\n'
              '\n'
              '    const filterButtons = filters.querySelectorAll(\n'
              '        "[data-filter]"\n'
              '    );\n'
              '\n'
              '    let selectedCategory = "all";\n'
              '\n'
              '\n'
              '    /* =====================================\n'
              '       1. SEARCH NORMALIZATION\n'
              '       ===================================== */\n'
              '\n'
              '    function normalize(value) {\n'
              '\n'
              '        return String(value || "")\n'
              '            .toLowerCase()\n'
              '            .normalize("NFD")\n'
              '            .replace(/[\\u0300-\\u036f]/g, "")\n'
              '            .replace(/\\s+/g, " ")\n'
              '            .trim();\n'
              '\n'
              '    }\n'
              '\n'
              '\n'
              '    /* =====================================\n'
              '       2. SEARCH AND FILTER RESOURCES\n'
              '       ===================================== */\n'
              '\n'
              '    function filterResources() {\n'
              '\n'
              '        const cards = Array.from(\n'
              '            grid.querySelectorAll(".resource-card")\n'
              '        );\n'
              '\n'
              '        const query = normalize(searchInput.value);\n'
              '\n'
              '        const words = query.split(" ").filter(Boolean);\n'
              '\n'
              '        let visibleCount = 0;\n'
              '\n'
              '        cards.forEach(card => {\n'
              '\n'
              '            const category = card.dataset.category || "";\n'
              '\n'
              '            const searchableContent = normalize([\n'
              '\n'
              '                card.textContent,\n'
              '                card.dataset.keywords,\n'
              '                category.replace(/-/g, " ")\n'
              '\n'
              '            ].join(" "));\n'
              '\n'
              '            const matchesCategory =\n'
              '\n'
              '                selectedCategory === "all" ||\n'
              '                category === selectedCategory;\n'
              '\n'
              '            const matchesSearch = words.every(word =>\n'
              '\n'
              '                searchableContent.includes(word)\n'
              '\n'
              '            );\n'
              '\n'
              '            const visible =\n'
              '                matchesCategory && matchesSearch;\n'
              '\n'
              '            card.hidden = !visible;\n'
              '\n'
              '            if (visible) {\n'
              '                visibleCount++;\n'
              '            }\n'
              '\n'
              '        });\n'
              '\n'
              '\n'
              '        /* UPDATE RESULTS COUNT */\n'
              '\n'
              '        if (status) {\n'
              '\n'
              '            status.hidden = false;\n'
              '\n'
              '            status.textContent =\n'
              '\n'
              '                t("resource_count", "Showing {count} of {total} resources.", {count: visibleCount, total: '
              'cards.length});\n'
              '\n'
              '        }\n'
              '\n'
              '\n'
              '        /* EMPTY SEARCH RESULTS */\n'
              '\n'
              '        if (emptyState) {\n'
              '\n'
              '            emptyState.hidden = visibleCount !== 0;\n'
              '\n'
              '        }\n'
              '\n'
              '\n'
              '        /* UPDATE FILTER BUTTONS */\n'
              '\n'
              '        filterButtons.forEach(button => {\n'
              '\n'
              '            const active =\n'
              '\n'
              '                button.dataset.filter === selectedCategory;\n'
              '\n'
              '            button.classList.toggle("active", active);\n'
              '\n'
              '            button.setAttribute(\n'
              '                "aria-pressed",\n'
              '                String(active)\n'
              '            );\n'
              '\n'
              '        });\n'
              '\n'
              '    }\n'
              '\n'
              '\n'
              '    /* =====================================\n'
              '       3. SEARCH EVENTS\n'
              '       ===================================== */\n'
              '\n'
              '    searchInput.addEventListener(\n'
              '        "input",\n'
              '        filterResources\n'
              '    );\n'
              '\n'
              '    searchForm.addEventListener("submit", event => {\n'
              '\n'
              '        event.preventDefault();\n'
              '\n'
              '        filterResources();\n'
              '\n'
              '    });\n'
              '\n'
              '\n'
              '    /* =====================================\n'
              '       4. CATEGORY FILTERS\n'
              '       ===================================== */\n'
              '\n'
              '    filterButtons.forEach(button => {\n'
              '\n'
              '        button.addEventListener("click", () => {\n'
              '\n'
              '            selectedCategory = button.dataset.filter;\n'
              '\n'
              '            filterResources();\n'
              '\n'
              '        });\n'
              '\n'
              '    });\n'
              '\n'
              '\n'
              '    /* =====================================\n'
              '       5. RESET SEARCH AND FILTERS\n'
              '       ===================================== */\n'
              '\n'
              '    function resetResources() {\n'
              '\n'
              '        searchInput.value = "";\n'
              '\n'
              '        selectedCategory = "all";\n'
              '\n'
              '        filterResources();\n'
              '\n'
              '    }\n'
              '\n'
              '    searchForm.addEventListener("reset", event => {\n'
              '\n'
              '        event.preventDefault();\n'
              '\n'
              '        resetResources();\n'
              '\n'
              '        searchInput.focus();\n'
              '\n'
              '    });\n'
              '\n'
              '    resetButton?.addEventListener("click", () => {\n'
              '\n'
              '        resetResources();\n'
              '\n'
              '        searchInput.focus();\n'
              '\n'
              '    });\n'
              '\n'
              '\n'
              '    /* =====================================\n'
              '       6. INITIALIZE RESOURCE LIBRARY\n'
              '       ===================================== */\n'
              '\n'
              '    searchForm.hidden = false;\n'
              '\n'
              '    filters.hidden = false;\n'
              '\n'
              '    filterResources();\n'
              '\n'
              '    document.addEventListener("church-language-changed", filterResources);\n'
              '\n'
              '});\n'}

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
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()
    root = args.root.resolve()
    paths = {lang: root / 'data/translations' / f'{lang}.json' for lang in LANGS}
    catalogs = {lang: json.loads(path.read_text(encoding='utf-8')) for lang,path in paths.items()}
    flat = {lang:dict(walk_strings(catalogs[lang])) for lang in LANGS}
    lookup = {}
    for key,value in sorted(flat['en'].items(),key=lambda kv:(not kv[0].startswith(('nav.','common.','footer.')),kv[0])):
        if all(flat[lang].get(key,'').strip() for lang in LANGS):
            lookup.setdefault(normalize(value),key)
    def find_key(text):
        if text in lookup: return lookup[text]
        pair = DICTIONARY.get(text)
        if not pair: return None
        key = 'text_' + hashlib.sha256(text.encode()).hexdigest()[:20]
        for lang,value in zip(LANGS,(text,*pair)):
            catalogs[lang].setdefault('batch3_ui',{})[key] = value
        lookup[text] = 'batch3_ui.' + key
        return lookup[text]
    for key,values in MESSAGES.items():
        for lang,value in zip(LANGS,values):
            catalogs[lang].setdefault('library_ui',{})[key]=value
    writes={}
    issues=[]
    # Check all JS versions before writing anything; never overwrite unrecognized local work.
    for name,updated in JS_UPDATES.items():
        path=root/'js'/f'{name}.js'
        current=path.read_text(encoding='utf-8').strip()+'\n'
        if current == updated.strip()+'\n':
            print(f'{path.name}: already updated')
        elif hashlib.sha256(current.encode()).hexdigest()==JS_ORIGINAL_HASH[name]:
            writes[path]=updated
            print(f'{path.name}: multilingual updates prepared')
        else:
            print(f'STOP: {path} differs from supplied source. No files changed.')
            return 2
    for name in PAGES:
        path=root/'pages'/f'{name}.html'
        before=path.read_text(encoding='utf-8')
        after,missing,n,a=patch_page(before,find_key)
        if before!=after: writes[path]=after
        print(f'{path.name}: {n} text markers, {a} attribute markers')
        for item in sorted(missing): issues.append(f'{path.name}: {item}')
    for lang,path in paths.items():
        writes[path]=json.dumps(catalogs[lang],ensure_ascii=False,indent=4)+'\n'
    if not args.check:
        for path,value in writes.items():
            if path.read_text(encoding='utf-8')!=value: path.write_text(value,encoding='utf-8')
    print('DRY RUN: no files changed.' if args.check else 'Batch written. Run syntax, translation and website tests.')
    if issues:
        print('REVIEW: remaining text translations:')
        for item in dict.fromkeys(issues): print(' -',item)
        return 1
    print('All detected page text mapped.')
    return 0

if __name__=='__main__':
    sys.exit(main())
