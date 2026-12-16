#!/usr/bin/env python3
"""Final multilingual batch: legal pages, thank-you, 404 and shared controls.
Run from website root. --check previews changes without writing.
Translations are drafts; legal approval remains pending.
"""
import argparse, hashlib, html, json, re, sys
from pathlib import Path
from html.parser import HTMLParser
LANGS = ('en', 'fr', 'sw')
PAGES = ('pages/privacy-policy.html','pages/terms-of-use.html','pages/thank-you.html','404.html')
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())
IGNORE = {'style','template','noscript','script'}
ATTRIBUTES = ('alt','aria-label','placeholder','title')
EXCLUDED = {'Body of Christ Church','English','Français','Kiswahili','Formspree','Zeffy','YouTube','Google Maps','Google Fonts','bodyofchristchurch7@yahoo.com','6201 S Lyncrest Ave','Sioux Falls, SD 57108','©','✓','▾','–','×','❮','❯'}

DICTIONARY = {'1. Introduction': ['1. Introduction', '1. Utangulizi'],
 '10. Data Retention': ['10. Conservation des données', '10. Uhifadhi wa Data'],
 '10. Third-Party Services': ['10. Services tiers', '10. Huduma za Wahusika Wengine'],
 '11. Data Security': ['11. Sécurité des données', '11. Usalama wa Data'],
 '11. Website Availability': ['11. Disponibilité du site', '11. Upatikanaji wa Tovuti'],
 '12. Accuracy of Information': ['12. Exactitude des informations', '12. Usahihi wa Taarifa'],
 "12. Children's Privacy": ['12. Vie privée des enfants', '12. Faragha ya Watoto'],
 '13. General Disclaimer': ['13. Avertissement général', '13. Kanusho la Jumla'],
 '13. Photography, Videos and Livestreams': ['13. Photographies, vidéos et diffusions en direct', '13. Picha, Video na Matangazo ya Moja kwa Moja'],
 '14. Limitation of Liability': ['14. Limitation de responsabilité', '14. Ukomo wa Dhima'],
 '14. Links to External Websites': ['14. Liens vers des sites externes', '14. Viungo vya Tovuti za Nje'],
 '15. Privacy and Personal Information': ['15. Confidentialité et données personnelles', '15. Faragha na Taarifa Binafsi'],
 '15. Your Privacy Choices and Requests': ['15. Vos choix et demandes en matière de confidentialité', '15. Chaguo na Maombi Yako ya Faragha'],
 '16. Changes to These Terms': ['16. Modifications de ces conditions', '16. Mabadiliko ya Masharti Haya'],
 '16. Changes to This Privacy Policy': ['16. Modifications de cette politique de confidentialité', '16. Mabadiliko ya Sera Hii ya Faragha'],
 '17. Contact Us': ['17. Nous contacter', '17. Wasiliana Nasi'],
 '2. Information We Collect': ['2. Informations que nous collectons', '2. Taarifa Tunazokusanya'],
 '2. Purpose of the Website': ['2. Objet du site', '2. Madhumuni ya Tovuti'],
 '3. Acceptable Use': ['3. Utilisation acceptable', '3. Matumizi Yanayokubalika'],
 '3. How We Use Your Information': ['3. Comment nous utilisons vos informations', '3. Jinsi Tunavyotumia Taarifa Zako'],
 '4. Membership Applications': ['4. Demandes d’adhésion', '4. Maombi ya Uanachama'],
 '4. Prohibited Activities': ['4. Activités interdites', '4. Shughuli Zilizokatazwa'],
 '404 - Page Not Found | Body of Christ Church': ['404 – Page introuvable – Body of Christ Church',
                                                  '404 – Ukurasa Haujapatikana – Body of Christ Church'],
 '5. Intellectual Property and Copyright': ['5. Propriété intellectuelle et droit d’auteur', '5. Miliki Bunifu na Hakimiliki'],
 '5. Prayer Requests and Pastoral Support': ['5. Demandes de prière et accompagnement pastoral', '5. Maombi ya Kuombewa na Msaada wa Kichungaji'],
 '6. Donations and Payment Information': ['6. Dons et informations de paiement', '6. Michango na Taarifa za Malipo'],
 '6. User Submissions': ['6. Contenus soumis par les utilisateurs', '6. Taarifa Zinazowasilishwa na Watumiaji'],
 '7. Membership Applications': ['7. Demandes d’adhésion', '7. Maombi ya Uanachama'],
 '7. Third-Party Services': ['7. Services tiers', '7. Huduma za Wahusika Wengine'],
 '8. Cookies and Similar Technologies': ['8. Cookies et technologies similaires', '8. Vidakuzi na Teknolojia Zinazofanana'],
 '8. Volunteering and Ministry Participation': ['8. Bénévolat et participation aux ministères', '8. Kujitolea na Kushiriki katika Huduma za Kanisa'],
 '9. Donations and Online Payments': ['9. Dons et paiements en ligne', '9. Michango na Malipo ya Mtandaoni'],
 '9. Information Sharing and Disclosure': ['9. Partage et divulgation des informations', '9. Kushirikisha na Kufichua Taarifa'],
 'About Our Church': ['À propos de notre église', 'Kuhusu Kanisa Letu'],
 'About Us': ['À propos de nous', 'Kuhusu Sisi'],
 'Acceptable Use': ['Utilisation acceptable', 'Matumizi Yanayokubalika'],
 'Access dates and times.': ['Dates et heures d’accès.', 'Tarehe na saa za ufikiaji.'],
 'Announcements': ['Annonces', 'Matangazo'],
 'Appropriate individuals or authorities when necessary to address serious safety concerns.': ['Les personnes ou autorités compétentes lorsque cela '
                                                                                               'est nécessaire pour répondre à de graves problèmes '
                                                                                               'de sécurité.',
                                                                                               'Watu au mamlaka zinazofaa inapohitajika '
                                                                                               'kushughulikia masuala makubwa ya usalama.'],
 'Attempting unauthorized access to website systems or accounts.': ['Tenter d’accéder sans autorisation aux systèmes ou comptes du site.',
                                                                    'Kujaribu kufikia mifumo au akaunti za tovuti bila ruhusa.'],
 'Authorities when disclosure is required by applicable law.': ['Les autorités lorsque la loi applicable exige la divulgation.',
                                                                'Mamlaka wakati ufichuaji unahitajika kwa mujibu wa sheria inayotumika.'],
 'Back to Top': ['Retour en haut', 'Rudi Juu'],
 'Bible study materials and spiritual resources.': ['Supports d’étude biblique et ressources spirituelles.',
                                                    'Nyenzo za kujifunza Biblia na nyenzo za kiroho.'],
 'Billing information.': ['Informations de facturation.', 'Taarifa za bili.'],
 'Blocking certain cookies may affect the availability or functionality of some website features.': ['Le blocage de certains cookies peut affecter '
                                                                                                     'la disponibilité ou le fonctionnement de '
                                                                                                     'certaines fonctionnalités du site.',
                                                                                                     'Kuzuia baadhi ya vidakuzi kunaweza kuathiri '
                                                                                                     'upatikanaji au utendaji wa baadhi ya vipengele '
                                                                                                     'vya tovuti.'],
 'Blog': ['Blog', 'Blogu'],
 'Body of Christ Church Logo': ['Logo de Body of Christ Church', 'Nembo ya Body of Christ Church'],
 'Body of Christ Church does not control the privacy practices of independently operated websites.': ['Body of Christ Church ne contrôle pas les '
                                                                                                      'pratiques de confidentialité des sites gérés '
                                                                                                      'indépendamment.',
                                                                                                      'Body of Christ Church haidhibiti taratibu za '
                                                                                                      'faragha za tovuti zinazoendeshwa kwa '
                                                                                                      'kujitegemea.'],
 'Body of Christ Church recognizes the importance of protecting personal information.': ['Body of Christ Church reconnaît l’importance de protéger '
                                                                                         'les données personnelles.',
                                                                                         'Body of Christ Church inatambua umuhimu wa kulinda taarifa '
                                                                                         'binafsi.'],
 'Breadcrumb': ['Fil d’Ariane', 'Njia ya Urambazaji'],
 'Browser type and version.': ['Type et version du navigateur.', 'Aina na toleo la kivinjari.'],
 'By using this website, you agree to follow these terms to the extent they are applicable to your use.': ['En utilisant ce site, vous acceptez de '
                                                                                                           'respecter ces conditions dans la mesure '
                                                                                                           'où elles s’appliquent à votre '
                                                                                                           'utilisation.',
                                                                                                           'Kwa kutumia tovuti hii, unakubali '
                                                                                                           'kufuata masharti haya kwa kiwango '
                                                                                                           'ambacho yanahusu matumizi yako.'],
 'Certain activities may require additional training, screening or approval from church leadership.': ['Certaines activités peuvent nécessiter une '
                                                                                                       'formation, une vérification ou une '
                                                                                                       'approbation supplémentaire des responsables '
                                                                                                       'de l’église.',
                                                                                                       'Baadhi ya shughuli zinaweza kuhitaji mafunzo '
                                                                                                       'ya ziada, uchunguzi au idhini kutoka kwa '
                                                                                                       'viongozi wa kanisa.'],
 'Changes to Terms': ['Modifications des conditions', 'Mabadiliko ya Masharti'],
 'Changes to communication preferences.': ['La modification de vos préférences de communication.', 'Mabadiliko ya mapendeleo ya mawasiliano.'],
 'Children under the age of 13 should not independently submit personal information through our website.': ['Les enfants de moins de 13 ans ne '
                                                                                                            'doivent pas transmettre seuls des '
                                                                                                            'données personnelles sur notre site.',
                                                                                                            'Watoto walio chini ya umri wa miaka 13 '
                                                                                                            'hawapaswi kuwasilisha taarifa binafsi '
                                                                                                            'wenyewe kupitia tovuti yetu.'],
 "Children's Privacy": ['Vie privée des enfants', 'Faragha ya Watoto'],
 'Choose one of the following pages to continue exploring our church.': ['Choisissez l’une des pages suivantes pour continuer à découvrir notre '
                                                                         'église.',
                                                                         'Chagua mojawapo ya kurasa zifuatazo ili kuendelea kulifahamu kanisa letu.'],
 'Church Announcements': ["Annonces de l'église", 'Matangazo ya Kanisa'],
 'Church Ministries': ['Ministères de l’église', 'Huduma za Kanisa'],
 'Church communication platforms.': ['Les plateformes de communication de l’église.', 'Majukwaa ya mawasiliano ya kanisa.'],
 'Church communications.': ['Les communications de l’église.', 'Mawasiliano ya kanisa.'],
 'Church event announcements.': ['Les annonces d’événements de l’église.', 'Matangazo ya matukio ya kanisa.'],
 'Church information and announcements.': ['Informations et annonces de l’église.', 'Taarifa na matangazo ya kanisa.'],
 'Church leaders and team members responsible for responding to your inquiry.': ['Les responsables et membres de l’équipe de l’église chargés de '
                                                                                 'répondre à votre demande.',
                                                                                 'Viongozi na washiriki wa timu ya kanisa wanaowajibika kujibu ombi '
                                                                                 'lako.'],
 'Church logos and branding.': ['Logos et identité visuelle de l’église.', 'Nembo na utambulisho wa chapa ya kanisa.'],
 'Church photographs and videos.': ['Photographies et vidéos de l’église.', 'Picha na video za kanisa.'],
 'Church worship services, celebrations and community activities may involve photography or video recording.': ['Les cultes, célébrations et '
                                                                                                                'activités communautaires de '
                                                                                                                'l’église peuvent faire l’objet de '
                                                                                                                'photographies ou d’enregistrements '
                                                                                                                'vidéo.',
                                                                                                                'Ibada, sherehe na shughuli za '
                                                                                                                'kijamii za kanisa zinaweza '
                                                                                                                'kuhusisha upigaji picha au kurekodi '
                                                                                                                'video.'],
 'Collecting personal information without appropriate authorization.': ['Collecter des données personnelles sans autorisation appropriée.',
                                                                        'Kukusanya taarifa binafsi bila idhini inayofaa.'],
 'Communicate information about the membership process.': ['Communiquer des informations sur le processus d’adhésion.',
                                                           'Kutoa taarifa kuhusu mchakato wa uanachama.'],
 'Communicating with church members and visitors.': ['Communiquer avec les membres et visiteurs de l’église.',
                                                     'Kuwasiliana na washiriki na wageni wa kanisa.'],
 'Complying with applicable legal obligations.': ['Respecter les obligations légales applicables.', 'Kuzingatia wajibu wa kisheria unaotumika.'],
 'Contact': ['Contact', 'Mawasiliano'],
 'Contact & Visit': ['Contact et visite', 'Mawasiliano na Ziara'],
 'Contact Our Church': ['Contactez notre église', 'Wasiliana na Kanisa Letu'],
 'Contact Our Church Team': ['Contacter notre équipe', 'Wasiliana na Timu ya Kanisa Letu'],
 'Contact Us': ['Contactez-nous', 'Wasiliana Nasi'],
 'Contact and prayer request services.': ['Services de contact et de demandes de prière.', 'Huduma za mawasiliano na maombi ya kuombewa.'],
 'Contact our church team if you have questions about retained information or wish to request its deletion.': ['Contactez notre équipe si vous avez '
                                                                                                               'des questions sur les informations '
                                                                                                               'conservées ou souhaitez demander '
                                                                                                               'leur suppression.',
                                                                                                               'Wasiliana na timu ya kanisa letu '
                                                                                                               'ikiwa una maswali kuhusu taarifa '
                                                                                                               'zilizohifadhiwa au unataka kuomba '
                                                                                                               'zifutwe.'],
 'Contact our church team regarding incorrect donations, duplicate transactions, recurring contributions or refund requests.': ['Contactez notre '
                                                                                                                                'équipe au sujet de '
                                                                                                                                'dons erronés, de '
                                                                                                                                'transactions en '
                                                                                                                                'double, de '
                                                                                                                                'contributions '
                                                                                                                                'récurrentes ou de '
                                                                                                                                'demandes de '
                                                                                                                                'remboursement.',
                                                                                                                                'Wasiliana na timu '
                                                                                                                                'ya kanisa letu '
                                                                                                                                'kuhusu michango '
                                                                                                                                'isiyo sahihi, '
                                                                                                                                'miamala '
                                                                                                                                'iliyorudiwa, '
                                                                                                                                'michango ya mara '
                                                                                                                                'kwa mara au maombi '
                                                                                                                                'ya kurejeshewa '
                                                                                                                                'fedha.'],
 'Contact preferences.': ['Préférences de contact.', 'Mapendeleo ya mawasiliano.'],
 'Contact prospective members.': ['Contacter les futurs membres potentiels.', 'Kuwasiliana na wanaotaka kuwa washiriki.'],
 'Continuous or uninterrupted availability is not guaranteed.': ['Une disponibilité continue ou sans interruption n’est pas garantie.',
                                                                 'Upatikanaji endelevu au usiokatizwa hauhakikishwi.'],
 'Cookie and browser identifiers.': ['Identifiants de cookies et de navigateur.', 'Vitambulishi vya vidakuzi na kivinjari.'],
 'Cookies and Technologies': ['Cookies et technologies', 'Vidakuzi na Teknolojia'],
 'Cookies are small pieces of information that websites and online services may store on your device.': ['Les cookies sont de petits éléments '
                                                                                                         'd’information que les sites et services en '
                                                                                                         'ligne peuvent stocker sur votre appareil.',
                                                                                                         'Vidakuzi ni vipande vidogo vya taarifa '
                                                                                                         'ambavyo tovuti na huduma za mtandaoni '
                                                                                                         'zinaweza kuhifadhi kwenye kifaa chako.'],
 'Coordinate membership meetings.': ['Coordonner les réunions relatives à l’adhésion.', 'Kuratibu mikutano ya uanachama.'],
 'Coordinating requested pastoral appointments.': ['Coordonner les rendez-vous pastoraux demandés.', 'Kuratibu miadi iliyoombwa na wachungaji.'],
 'Correction of inaccurate personal information.': ['La correction de données personnelles inexactes.',
                                                    'Marekebisho ya taarifa binafsi zisizo sahihi.'],
 'Data Retention': ['Conservation des données', 'Uhifadhi wa Data'],
 'Data Security': ['Sécurité des données', 'Usalama wa Data'],
 'Deletion of certain personal information.': ['La suppression de certaines données personnelles.', 'Kufutwa kwa baadhi ya taarifa binafsi.'],
 'Depending on applicable law and the circumstances, you may request:': ['Selon la loi applicable et les circonstances, vous pouvez demander :',
                                                                         'Kulingana na sheria inayotumika na hali husika, unaweza kuomba:'],
 'Depending on the purpose, information may be shared with:': ['Selon la finalité, les informations peuvent être partagées avec :',
                                                               'Kulingana na madhumuni, taarifa zinaweza kushirikishwa na:'],
 'Device and operating system information.': ['Informations sur l’appareil et le système d’exploitation.',
                                              'Taarifa za kifaa na mfumo wa uendeshaji.'],
 'Disclaimer': ['Avertissement', 'Kanusho'],
 'Discover our worship schedule and church location.': ['Découvrez nos horaires de culte et l’emplacement de notre église.',
                                                        'Fahamu ratiba yetu ya ibada na mahali kanisa letu lilipo.'],
 'Disrupting website functionality or attempting to bypass security controls.': ['Perturber le fonctionnement du site ou tenter de contourner les '
                                                                                 'contrôles de sécurité.',
                                                                                 'Kuvuruga utendaji wa tovuti au kujaribu kukwepa vidhibiti vya '
                                                                                 'usalama.'],
 'Do not submit passwords, financial account details, medical records, identification documents or other sensitive personal information through general website forms.': ['Ne '
                                                                                                                                                                          'transmettez '
                                                                                                                                                                          'pas '
                                                                                                                                                                          'de '
                                                                                                                                                                          'mots '
                                                                                                                                                                          'de '
                                                                                                                                                                          'passe, '
                                                                                                                                                                          'de '
                                                                                                                                                                          'données '
                                                                                                                                                                          'de '
                                                                                                                                                                          'comptes '
                                                                                                                                                                          'financiers, '
                                                                                                                                                                          'de '
                                                                                                                                                                          'dossiers '
                                                                                                                                                                          'médicaux, '
                                                                                                                                                                          'de '
                                                                                                                                                                          'pièces '
                                                                                                                                                                          'd’identité '
                                                                                                                                                                          'ou '
                                                                                                                                                                          'd’autres '
                                                                                                                                                                          'données '
                                                                                                                                                                          'personnelles '
                                                                                                                                                                          'sensibles '
                                                                                                                                                                          'via '
                                                                                                                                                                          'les '
                                                                                                                                                                          'formulaires '
                                                                                                                                                                          'généraux '
                                                                                                                                                                          'du '
                                                                                                                                                                          'site.',
                                                                                                                                                                          'Usiwasilishe '
                                                                                                                                                                          'nywila, '
                                                                                                                                                                          'taarifa '
                                                                                                                                                                          'za '
                                                                                                                                                                          'akaunti '
                                                                                                                                                                          'za '
                                                                                                                                                                          'fedha, '
                                                                                                                                                                          'rekodi '
                                                                                                                                                                          'za '
                                                                                                                                                                          'matibabu, '
                                                                                                                                                                          'hati '
                                                                                                                                                                          'za '
                                                                                                                                                                          'utambulisho '
                                                                                                                                                                          'au '
                                                                                                                                                                          'taarifa '
                                                                                                                                                                          'nyingine '
                                                                                                                                                                          'binafsi '
                                                                                                                                                                          'nyeti '
                                                                                                                                                                          'kupitia '
                                                                                                                                                                          'fomu '
                                                                                                                                                                          'za '
                                                                                                                                                                          'jumla '
                                                                                                                                                                          'za '
                                                                                                                                                                          'tovuti.'],
 'Do not worry. You can return to our homepage or explore other sections of our church website.': ['Ne vous inquiétez pas. Vous pouvez retourner à '
                                                                                                   'l’accueil ou explorer d’autres sections du site '
                                                                                                   'de notre église.',
                                                                                                   'Usijali. Unaweza kurudi kwenye ukurasa wa mwanzo '
                                                                                                   'au kuchunguza sehemu nyingine za tovuti ya '
                                                                                                   'kanisa letu.'],
 'Donation Questions and Refund Requests': ['Questions sur les dons et demandes de remboursement',
                                            'Maswali Kuhusu Michango na Maombi ya Kurejeshewa Fedha'],
 'Donation amount.': ['Montant du don.', 'Kiasi cha mchango.'],
 'Donation and financial records.': ['Les dossiers de dons et financiers.', 'Kumbukumbu za michango na fedha.'],
 'Donation and payment service providers.': ['Les prestataires de dons et de paiement.', 'Watoa huduma za michango na malipo.'],
 'Donation-related information may include:': ['Les informations relatives aux dons peuvent inclure :',
                                               'Taarifa zinazohusu michango zinaweza kujumuisha:'],
 'Donations and Payments': ['Dons et paiements', 'Michango na Malipo'],
 'Donor name.': ['Nom du donateur.', 'Jina la mtoaji.'],
 'Donors should review the donation amount, payment frequency and applicable checkout information before completing a transaction.': ['Les donateurs '
                                                                                                                                      'doivent '
                                                                                                                                      'vérifier le '
                                                                                                                                      'montant du '
                                                                                                                                      'don, la '
                                                                                                                                      'fréquence des '
                                                                                                                                      'paiements et '
                                                                                                                                      'les '
                                                                                                                                      'informations '
                                                                                                                                      'applicables '
                                                                                                                                      'au règlement '
                                                                                                                                      'avant de '
                                                                                                                                      'terminer une '
                                                                                                                                      'transaction.',
                                                                                                                                      'Watoaji '
                                                                                                                                      'wanapaswa '
                                                                                                                                      'kuhakiki '
                                                                                                                                      'kiasi cha '
                                                                                                                                      'mchango, '
                                                                                                                                      'marudio ya '
                                                                                                                                      'malipo na '
                                                                                                                                      'taarifa '
                                                                                                                                      'husika za '
                                                                                                                                      'kukamilisha '
                                                                                                                                      'malipo kabla '
                                                                                                                                      'ya '
                                                                                                                                      'kukamilisha '
                                                                                                                                      'muamala.'],
 'Downloadable educational materials.': ['Supports éducatifs téléchargeables.', 'Nyenzo za elimu zinazoweza kupakuliwa.'],
 'Email Address': ['Adresse électronique', 'Anwani ya Barua Pepe'],
 'Email Us': ['Écrivez-nous', 'Tutumie Barua Pepe'],
 'Email address.': ['Adresse électronique.', 'Anwani ya barua pepe.'],
 'Embedded video playback.': ['La lecture des vidéos intégrées.', 'Uchezaji wa video zilizopachikwa.'],
 'Events & Media': ['Événements et médias', 'Matukio na Vyombo vya Habari'],
 'Events Calendar': ['Calendrier des événements', 'Kalenda ya Matukio'],
 'Explore Bible study materials and Christian resources.': ['Explorez les supports d’étude biblique et les ressources chrétiennes.',
                                                            'Chunguza nyenzo za kujifunza Biblia na nyenzo za Kikristo.'],
 'Explore Ministries': ['Découvrez les ministères', 'Fahamu Huduma Zetu'],
 'Explore Our Website': ['Explorer notre site', 'Chunguza Tovuti Yetu'],
 'Explore available church services and recorded sermons.': ['Découvrez les cultes disponibles et les prédications enregistrées.',
                                                             'Chunguza ibada zinazopatikana na mahubiri yaliyorekodiwa.'],
 'Explore opportunities to grow spiritually and serve others.': ['Découvrez les possibilités de grandir spirituellement et de servir les autres.',
                                                                 'Chunguza fursa za kukua kiroho na kuwatumikia wengine.'],
 'External Links': ['Liens externes', 'Viungo vya Nje'],
 'External services operate under their own terms, policies and technical requirements.': ['Les services externes fonctionnent selon leurs propres '
                                                                                           'conditions, politiques et exigences techniques.',
                                                                                           'Huduma za nje zinaendeshwa kulingana na masharti, sera '
                                                                                           'na matakwa yake ya kiufundi.'],
 'Financial contributions to Body of Christ Church are voluntary.': ['Les contributions financières à Body of Christ Church sont volontaires.',
                                                                     'Michango ya fedha kwa Body of Christ Church ni ya hiari.'],
 'Find Your Way': ['Trouvez votre chemin', 'Pata Njia Yako'],
 'First and last name.': ['Prénom et nom.', 'Jina la kwanza na la mwisho.'],
 'Follow applicable laws and regulations.': ['Respecter les lois et règlements applicables.', 'Fuata sheria na kanuni zinazotumika.'],
 'Footer navigation': ['Navigation de pied de page', 'Urambazaji wa chini ya ukurasa'],
 'Formspree processes information submitted through our contact and membership application forms.': ['Formspree traite les informations transmises '
                                                                                                     'via nos formulaires de contact et de demande '
                                                                                                     'd’adhésion.',
                                                                                                     'Formspree huchakata taarifa zilizowasilishwa '
                                                                                                     'kupitia fomu zetu za mawasiliano na maombi ya '
                                                                                                     'uanachama.'],
 'Gallery': ['Galerie', 'Matunzio'],
 'General inquiries and messages.': ['Demandes générales et messages.', 'Maulizo ya jumla na ujumbe.'],
 'Get Involved': ['Impliquez-vous', 'Shiriki'],
 'Give': ['Faire un don', 'Toa Mchango'],
 'Giving Information': ['Informations sur les dons', 'Taarifa Kuhusu Kutoa'],
 'Google Maps provides location information and directions to our church.': ['Google Maps fournit des informations de localisation et des '
                                                                             'itinéraires vers notre église.',
                                                                             'Google Maps hutoa taarifa za mahali na maelekezo ya kufika kanisani '
                                                                             'kwetu.'],
 'Google Terms of Service': ['Conditions d’utilisation de Google', 'Masharti ya Huduma ya Google'],
 'Google may process technical or location-related information, depending on your settings and interaction with the service.': ['Google peut traiter '
                                                                                                                                'des informations '
                                                                                                                                'techniques ou de '
                                                                                                                                'localisation selon '
                                                                                                                                'vos paramètres et '
                                                                                                                                'votre interaction '
                                                                                                                                'avec le service.',
                                                                                                                                'Google inaweza '
                                                                                                                                'kuchakata taarifa '
                                                                                                                                'za kiufundi au za '
                                                                                                                                'mahali kulingana na '
                                                                                                                                'mipangilio yako na '
                                                                                                                                'jinsi unavyotumia '
                                                                                                                                'huduma hiyo.'],
 'Help Us Improve Our Website': ['Aidez-nous à améliorer notre site', 'Tusaidie Kuboresha Tovuti Yetu'],
 'Home': ['Accueil', 'Mwanzo'],
 'Hosts church videos, sermons and livestreams.': ['Héberge les vidéos, prédications et diffusions en direct de l’église.',
                                                   'Huhifadhi video, mahubiri na matangazo ya moja kwa moja ya kanisa.'],
 'How We Use Information': ['Utilisation des informations', 'Jinsi Tunavyotumia Taarifa'],
 'However, no website, electronic communication system or online storage method can guarantee complete security.': ['Toutefois, aucun site, système '
                                                                                                                    'de communication électronique '
                                                                                                                    'ou mode de stockage en ligne ne '
                                                                                                                    'peut garantir une sécurité '
                                                                                                                    'totale.',
                                                                                                                    'Hata hivyo, hakuna tovuti, '
                                                                                                                    'mfumo wa mawasiliano ya '
                                                                                                                    'kielektroniki au njia ya '
                                                                                                                    'uhifadhi mtandaoni inayoweza '
                                                                                                                    'kuhakikisha usalama kamili.'],
 'However, website services may occasionally be unavailable due to maintenance, technical issues, hosting problems or external service interruptions.': ['Toutefois, '
                                                                                                                                                         'les '
                                                                                                                                                         'services '
                                                                                                                                                         'du '
                                                                                                                                                         'site '
                                                                                                                                                         'peuvent '
                                                                                                                                                         'être '
                                                                                                                                                         'temporairement '
                                                                                                                                                         'indisponibles '
                                                                                                                                                         'en '
                                                                                                                                                         'raison '
                                                                                                                                                         'de '
                                                                                                                                                         'travaux '
                                                                                                                                                         'de '
                                                                                                                                                         'maintenance, '
                                                                                                                                                         'de '
                                                                                                                                                         'problèmes '
                                                                                                                                                         'techniques, '
                                                                                                                                                         'de '
                                                                                                                                                         'problèmes '
                                                                                                                                                         'd’hébergement '
                                                                                                                                                         'ou '
                                                                                                                                                         'd’interruptions '
                                                                                                                                                         'des '
                                                                                                                                                         'services '
                                                                                                                                                         'externes.',
                                                                                                                                                         'Hata '
                                                                                                                                                         'hivyo, '
                                                                                                                                                         'huduma '
                                                                                                                                                         'za '
                                                                                                                                                         'tovuti '
                                                                                                                                                         'zinaweza '
                                                                                                                                                         'kukosekana '
                                                                                                                                                         'mara '
                                                                                                                                                         'kwa '
                                                                                                                                                         'mara '
                                                                                                                                                         'kutokana '
                                                                                                                                                         'na '
                                                                                                                                                         'matengenezo, '
                                                                                                                                                         'matatizo '
                                                                                                                                                         'ya '
                                                                                                                                                         'kiufundi, '
                                                                                                                                                         'matatizo '
                                                                                                                                                         'ya '
                                                                                                                                                         'upangishaji '
                                                                                                                                                         'au '
                                                                                                                                                         'kukatika '
                                                                                                                                                         'kwa '
                                                                                                                                                         'huduma '
                                                                                                                                                         'za '
                                                                                                                                                         'nje.'],
 'If a photograph or video featuring you or your child appears on our website and you have privacy concerns, you may contact us to request a review.': ['Si '
                                                                                                                                                        'une '
                                                                                                                                                        'photo '
                                                                                                                                                        'ou '
                                                                                                                                                        'vidéo '
                                                                                                                                                        'de '
                                                                                                                                                        'vous '
                                                                                                                                                        'ou '
                                                                                                                                                        'de '
                                                                                                                                                        'votre '
                                                                                                                                                        'enfant '
                                                                                                                                                        'figure '
                                                                                                                                                        'sur '
                                                                                                                                                        'notre '
                                                                                                                                                        'site '
                                                                                                                                                        'et '
                                                                                                                                                        'soulève '
                                                                                                                                                        'des '
                                                                                                                                                        'préoccupations '
                                                                                                                                                        'de '
                                                                                                                                                        'confidentialité, '
                                                                                                                                                        'vous '
                                                                                                                                                        'pouvez '
                                                                                                                                                        'nous '
                                                                                                                                                        'contacter '
                                                                                                                                                        'pour '
                                                                                                                                                        'demander '
                                                                                                                                                        'un '
                                                                                                                                                        'examen.',
                                                                                                                                                        'Ikiwa '
                                                                                                                                                        'picha '
                                                                                                                                                        'au '
                                                                                                                                                        'video '
                                                                                                                                                        'inayokuonyesha '
                                                                                                                                                        'wewe '
                                                                                                                                                        'au '
                                                                                                                                                        'mtoto '
                                                                                                                                                        'wako '
                                                                                                                                                        'ipo '
                                                                                                                                                        'kwenye '
                                                                                                                                                        'tovuti '
                                                                                                                                                        'yetu '
                                                                                                                                                        'na '
                                                                                                                                                        'una '
                                                                                                                                                        'wasiwasi '
                                                                                                                                                        'kuhusu '
                                                                                                                                                        'faragha, '
                                                                                                                                                        'unaweza '
                                                                                                                                                        'kuwasiliana '
                                                                                                                                                        'nasi '
                                                                                                                                                        'kuomba '
                                                                                                                                                        'ipitiwe.'],
 "If fonts are loaded from Google's servers, technical information such as your IP address may be transmitted to provide the requested fonts.": ['Si '
                                                                                                                                                 'les '
                                                                                                                                                 'polices '
                                                                                                                                                 'sont '
                                                                                                                                                 'chargées '
                                                                                                                                                 'depuis '
                                                                                                                                                 'les '
                                                                                                                                                 'serveurs '
                                                                                                                                                 'de '
                                                                                                                                                 'Google, '
                                                                                                                                                 'des '
                                                                                                                                                 'informations '
                                                                                                                                                 'techniques '
                                                                                                                                                 'telles '
                                                                                                                                                 'que '
                                                                                                                                                 'votre '
                                                                                                                                                 'adresse '
                                                                                                                                                 'IP '
                                                                                                                                                 'peuvent '
                                                                                                                                                 'être '
                                                                                                                                                 'transmises '
                                                                                                                                                 'pour '
                                                                                                                                                 'fournir '
                                                                                                                                                 'les '
                                                                                                                                                 'polices '
                                                                                                                                                 'demandées.',
                                                                                                                                                 'Fonti '
                                                                                                                                                 'zikipakiwa '
                                                                                                                                                 'kutoka '
                                                                                                                                                 'seva '
                                                                                                                                                 'za '
                                                                                                                                                 'Google, '
                                                                                                                                                 'taarifa '
                                                                                                                                                 'za '
                                                                                                                                                 'kiufundi '
                                                                                                                                                 'kama '
                                                                                                                                                 'anwani '
                                                                                                                                                 'yako '
                                                                                                                                                 'ya '
                                                                                                                                                 'IP '
                                                                                                                                                 'zinaweza '
                                                                                                                                                 'kutumwa '
                                                                                                                                                 'ili '
                                                                                                                                                 'kutoa '
                                                                                                                                                 'fonti '
                                                                                                                                                 'zilizoombwa.'],
 'If you believe a child has submitted personal information through our website without appropriate permission, please contact our church team.': ['Si '
                                                                                                                                                   'vous '
                                                                                                                                                   'pensez '
                                                                                                                                                   'qu’un '
                                                                                                                                                   'enfant '
                                                                                                                                                   'a '
                                                                                                                                                   'transmis '
                                                                                                                                                   'des '
                                                                                                                                                   'données '
                                                                                                                                                   'personnelles '
                                                                                                                                                   'sur '
                                                                                                                                                   'notre '
                                                                                                                                                   'site '
                                                                                                                                                   'sans '
                                                                                                                                                   'autorisation '
                                                                                                                                                   'appropriée, '
                                                                                                                                                   'contactez '
                                                                                                                                                   'notre '
                                                                                                                                                   'équipe.',
                                                                                                                                                   'Ikiwa '
                                                                                                                                                   'unaamini '
                                                                                                                                                   'mtoto '
                                                                                                                                                   'amewasilisha '
                                                                                                                                                   'taarifa '
                                                                                                                                                   'binafsi '
                                                                                                                                                   'kupitia '
                                                                                                                                                   'tovuti '
                                                                                                                                                   'yetu '
                                                                                                                                                   'bila '
                                                                                                                                                   'ruhusa '
                                                                                                                                                   'inayofaa, '
                                                                                                                                                   'wasiliana '
                                                                                                                                                   'na '
                                                                                                                                                   'timu '
                                                                                                                                                   'ya '
                                                                                                                                                   'kanisa '
                                                                                                                                                   'letu.'],
 'If you believe you have encountered a broken link or website issue, please let us know.': ['Si vous pensez avoir rencontré un lien rompu ou un '
                                                                                             'problème sur le site, veuillez nous le signaler.',
                                                                                             'Ikiwa unaamini umekutana na kiungo kisichofanya kazi '
                                                                                             'au tatizo la tovuti, tafadhali tujulishe.'],
 'If you believe your personal information has been exposed or improperly handled, please contact our church team.': ['Si vous pensez que vos '
                                                                                                                      'données personnelles ont été '
                                                                                                                      'exposées ou traitées de '
                                                                                                                      'manière inappropriée, '
                                                                                                                      'contactez notre équipe.',
                                                                                                                      'Ikiwa unaamini taarifa zako '
                                                                                                                      'binafsi zimefichuliwa au '
                                                                                                                      'zimeshughulikiwa isivyofaa, '
                                                                                                                      'wasiliana na timu ya kanisa '
                                                                                                                      'letu.'],
 'If you have concerns about being photographed or recorded during a church activity, please speak with the church team.': ['Si vous avez des '
                                                                                                                            'préoccupations '
                                                                                                                            'concernant les '
                                                                                                                            'photographies ou '
                                                                                                                            'enregistrements de vous '
                                                                                                                            'pendant une activité de '
                                                                                                                            'l’église, parlez-en à '
                                                                                                                            'notre équipe.',
                                                                                                                            'Ikiwa una wasiwasi '
                                                                                                                            'kuhusu kupigwa picha au '
                                                                                                                            'kurekodiwa wakati wa '
                                                                                                                            'shughuli ya kanisa, '
                                                                                                                            'zungumza na timu ya '
                                                                                                                            'kanisa.'],
 'If you have questions about our privacy practices, please contact our church team.': ['Si vous avez des questions sur nos pratiques de '
                                                                                        'confidentialité, contactez notre équipe.',
                                                                                        'Ikiwa una maswali kuhusu taratibu zetu za faragha, '
                                                                                        'wasiliana na timu ya kanisa letu.'],
 'If you have questions or concerns about these Terms of Use, please contact our church team.': ['Si vous avez des questions ou des préoccupations '
                                                                                                 'concernant ces conditions, contactez notre équipe.',
                                                                                                 'Ikiwa una maswali au wasiwasi kuhusu masharti haya '
                                                                                                 'ya matumizi, wasiliana na timu ya kanisa letu.'],
 'If you have questions, concerns or requests regarding this Privacy Policy or the handling of personal information, please contact our church team.': ['Pour '
                                                                                                                                                        'toute '
                                                                                                                                                        'question, '
                                                                                                                                                        'préoccupation '
                                                                                                                                                        'ou '
                                                                                                                                                        'demande '
                                                                                                                                                        'concernant '
                                                                                                                                                        'cette '
                                                                                                                                                        'politique '
                                                                                                                                                        'ou '
                                                                                                                                                        'le '
                                                                                                                                                        'traitement '
                                                                                                                                                        'des '
                                                                                                                                                        'données '
                                                                                                                                                        'personnelles, '
                                                                                                                                                        'contactez '
                                                                                                                                                        'notre '
                                                                                                                                                        'équipe.',
                                                                                                                                                        'Ikiwa '
                                                                                                                                                        'una '
                                                                                                                                                        'maswali, '
                                                                                                                                                        'wasiwasi '
                                                                                                                                                        'au '
                                                                                                                                                        'maombi '
                                                                                                                                                        'kuhusu '
                                                                                                                                                        'sera '
                                                                                                                                                        'hii '
                                                                                                                                                        'ya '
                                                                                                                                                        'faragha '
                                                                                                                                                        'au '
                                                                                                                                                        'jinsi '
                                                                                                                                                        'taarifa '
                                                                                                                                                        'binafsi '
                                                                                                                                                        'zinavyoshughulikiwa, '
                                                                                                                                                        'wasiliana '
                                                                                                                                                        'na '
                                                                                                                                                        'timu '
                                                                                                                                                        'ya '
                                                                                                                                                        'kanisa '
                                                                                                                                                        'letu.'],
 'If you have submitted a request, our church team will review it and respond when appropriate.': ['Si vous avez soumis une demande, notre équipe '
                                                                                                   'l’examinera et y répondra lorsque cela sera '
                                                                                                   'approprié.',
                                                                                                   'Ikiwa umewasilisha ombi, timu ya kanisa letu '
                                                                                                   'italipitia na kujibu inapofaa.'],
 'If your prayer request or pastoral concern involves private information, request an appointment to discuss the matter directly with a pastor.': ['Si '
                                                                                                                                                   'votre '
                                                                                                                                                   'demande '
                                                                                                                                                   'de '
                                                                                                                                                   'prière '
                                                                                                                                                   'ou '
                                                                                                                                                   'votre '
                                                                                                                                                   'préoccupation '
                                                                                                                                                   'pastorale '
                                                                                                                                                   'concerne '
                                                                                                                                                   'des '
                                                                                                                                                   'informations '
                                                                                                                                                   'privées, '
                                                                                                                                                   'demandez '
                                                                                                                                                   'un '
                                                                                                                                                   'rendez-vous '
                                                                                                                                                   'pour '
                                                                                                                                                   'en '
                                                                                                                                                   'parler '
                                                                                                                                                   'directement '
                                                                                                                                                   'avec '
                                                                                                                                                   'un '
                                                                                                                                                   'pasteur.',
                                                                                                                                                   'Ikiwa '
                                                                                                                                                   'ombi '
                                                                                                                                                   'lako '
                                                                                                                                                   'la '
                                                                                                                                                   'kuombewa '
                                                                                                                                                   'au '
                                                                                                                                                   'jambo '
                                                                                                                                                   'la '
                                                                                                                                                   'kichungaji '
                                                                                                                                                   'linahusu '
                                                                                                                                                   'taarifa '
                                                                                                                                                   'za '
                                                                                                                                                   'siri, '
                                                                                                                                                   'omba '
                                                                                                                                                   'miadi '
                                                                                                                                                   'ili '
                                                                                                                                                   'kulizungumzia '
                                                                                                                                                   'moja '
                                                                                                                                                   'kwa '
                                                                                                                                                   'moja '
                                                                                                                                                   'na '
                                                                                                                                                   'mchungaji.'],
 'Impersonating church leadership, staff or other individuals.': ['Usurper l’identité des responsables de l’église, du personnel ou d’autres '
                                                                  'personnes.',
                                                                  'Kujifanya kuwa kiongozi wa kanisa, mfanyakazi au mtu mwingine.'],
 'Important Privacy Notice': ['Avis important de confidentialité', 'Taarifa Muhimu ya Faragha'],
 'In an immediate emergency within the United States, call 911.': ['En cas d’urgence immédiate aux États-Unis, appelez le 911.',
                                                                   'Ikiwa kuna dharura ya haraka nchini Marekani, piga 911.'],
 'Incorrect Address': ['Adresse incorrecte', 'Anwani Isiyo Sahihi'],
 'Information Accuracy': ['Exactitude des informations', 'Usahihi wa Taarifa'],
 'Information Sharing': ['Partage des informations', 'Ushirikishaji wa Taarifa'],
 'Information We Collect': ['Informations que nous collectons', 'Taarifa Tunazokusanya'],
 'Information You Provide': ['Informations que vous fournissez', 'Taarifa Unazotoa'],
 'Information about personal information we maintain.': ['Des renseignements sur les données personnelles que nous conservons.',
                                                         'Maelezo kuhusu taarifa binafsi tunazohifadhi.'],
 'Information submitted through our website is handled as described in our Privacy Policy.': ['Les informations transmises via notre site sont '
                                                                                              'traitées comme indiqué dans notre politique de '
                                                                                              'confidentialité.',
                                                                                              'Taarifa zinazowasilishwa kupitia tovuti yetu '
                                                                                              'hushughulikiwa kama ilivyoelezwa katika sera yetu ya '
                                                                                              'faragha.'],
 'Information submitted through the membership application may be used to:': ['Les informations transmises dans la demande d’adhésion peuvent servir '
                                                                              'à :',
                                                                              'Taarifa zilizowasilishwa katika ombi la uanachama zinaweza kutumiwa:'],
 'Intellectual Property': ['Propriété intellectuelle', 'Haki Miliki'],
 'Interactive maps.': ['Les cartes interactives.', 'Ramani shirikishi.'],
 'Internet Protocol (IP) address.': ['Adresse de protocole Internet (IP).', 'Anwani ya Itifaki ya Intaneti (IP).'],
 'Introduction': ['Introduction', 'Utangulizi'],
 'It Looks Like You Have Lost Your Way': ['Il semble que vous ayez perdu votre chemin', 'Inaonekana Umepoteza Njia'],
 'Last Updated: Pending Approval': ['Dernière mise à jour : en attente d’approbation', 'Ilisasishwa mara ya mwisho: Inasubiri Idhini'],
 'Leadership': ['Responsables', 'Uongozi'],
 'Learn more about Body of Christ Church and our mission.': ['En savoir plus sur Body of Christ Church et notre mission.',
                                                             'Jifunze zaidi kuhusu Body of Christ Church na misheni yetu.'],
 'Legal and recordkeeping obligations.': ['Les obligations légales et de tenue des dossiers.', 'Wajibu wa kisheria na utunzaji wa kumbukumbu.'],
 'Limitation of Liability': ['Limitation de responsabilité', 'Ukomo wa Dhima'],
 'Livestreams and recorded sermons.': ['Diffusions en direct et prédications enregistrées.',
                                       'Matangazo ya moja kwa moja na mahubiri yaliyorekodiwa.'],
 'Main navigation': ['Navigation principale', 'Urambazaji mkuu'],
 'Maintaining website functionality and security.': ['Maintenir le fonctionnement et la sécurité du site.',
                                                     'Kudumisha utendaji na usalama wa tovuti.'],
 'Manage Google Privacy Settings': ['Gérer les paramètres de confidentialité de Google', 'Simamia Mipangilio ya Faragha ya Google'],
 'Managing Cookies': ['Gestion des cookies', 'Kusimamia Vidakuzi'],
 'Managing donation-related communications and records.': ['Gérer les communications et dossiers relatifs aux dons.',
                                                           'Kusimamia mawasiliano na kumbukumbu zinazohusu michango.'],
 'Meeting Location': ['Lieu de réunion', 'Mahali pa Kukutania'],
 'Membership': ['Adhésion', 'Uanachama'],
 'Membership Applications': ['Demandes d’adhésion', 'Maombi ya Uanachama'],
 'Membership Information': ["Informations sur l'adhésion", 'Taarifa za Uanachama'],
 'Membership administration.': ['La gestion des adhésions.', 'Usimamizi wa uanachama.'],
 'Membership application information.': ['Informations de demande d’adhésion.', 'Taarifa za ombi la uanachama.'],
 'Membership applications may be processed through Formspree and delivered to the church team.': ['Les demandes d’adhésion peuvent être traitées via '
                                                                                                  'Formspree et transmises à l’équipe de l’église.',
                                                                                                  'Maombi ya uanachama yanaweza kuchakatwa kupitia '
                                                                                                  'Formspree na kutumwa kwa timu ya kanisa.'],
 'Membership inquiries and applications.': ['Renseignements et demandes d’adhésion.', 'Maulizo na maombi ya uanachama.'],
 "Membership is subject to the church's applicable membership procedures and leadership review.": ['L’adhésion est soumise aux procédures '
                                                                                                   'applicables de l’église et à l’examen de ses '
                                                                                                   'responsables.',
                                                                                                   'Uanachama unategemea taratibu husika za kanisa '
                                                                                                   'na mapitio ya viongozi wake.'],
 'Messages submitted electronically may be processed by third-party services and should not be considered guaranteed confidential communications.': ['Les '
                                                                                                                                                     'messages '
                                                                                                                                                     'transmis '
                                                                                                                                                     'par '
                                                                                                                                                     'voie '
                                                                                                                                                     'électronique '
                                                                                                                                                     'peuvent '
                                                                                                                                                     'être '
                                                                                                                                                     'traités '
                                                                                                                                                     'par '
                                                                                                                                                     'des '
                                                                                                                                                     'services '
                                                                                                                                                     'tiers '
                                                                                                                                                     'et '
                                                                                                                                                     'leur '
                                                                                                                                                     'confidentialité '
                                                                                                                                                     'ne '
                                                                                                                                                     'doit '
                                                                                                                                                     'pas '
                                                                                                                                                     'être '
                                                                                                                                                     'considérée '
                                                                                                                                                     'comme '
                                                                                                                                                     'garantie.',
                                                                                                                                                     'Ujumbe '
                                                                                                                                                     'unaowasilishwa '
                                                                                                                                                     'kielektroniki '
                                                                                                                                                     'unaweza '
                                                                                                                                                     'kuchakatwa '
                                                                                                                                                     'na '
                                                                                                                                                     'huduma '
                                                                                                                                                     'za '
                                                                                                                                                     'wahusika '
                                                                                                                                                     'wengine, '
                                                                                                                                                     'na '
                                                                                                                                                     'haupaswi '
                                                                                                                                                     'kuchukuliwa '
                                                                                                                                                     'kuwa '
                                                                                                                                                     'na '
                                                                                                                                                     'uhakika '
                                                                                                                                                     'wa '
                                                                                                                                                     'usiri.'],
 'Ministries': ['Ministères', 'Huduma'],
 'Nothing in these terms is intended to exclude responsibilities or rights that cannot lawfully be excluded.': ['Aucune disposition de ces '
                                                                                                                'conditions ne vise à exclure des '
                                                                                                                'responsabilités ou des droits qui '
                                                                                                                'ne peuvent légalement être exclus.',
                                                                                                                'Hakuna sehemu ya masharti haya '
                                                                                                                'inayokusudiwa kuondoa wajibu au '
                                                                                                                'haki ambazo haziwezi kuondolewa '
                                                                                                                'kisheria.'],
 'Online contact forms are not intended to collect sensitive or confidential personal information.': ['Les formulaires de contact en ligne ne sont '
                                                                                                      'pas destinés à recueillir des données '
                                                                                                      'personnelles sensibles ou confidentielles.',
                                                                                                      'Fomu za mawasiliano mtandaoni hazikusudiwi '
                                                                                                      'kukusanya taarifa binafsi nyeti au za siri.'],
 'Online donations are processed through Zeffy, an external fundraising platform.': ['Les dons en ligne sont traités via Zeffy, une plateforme '
                                                                                     'externe de collecte de fonds.',
                                                                                     'Michango ya mtandaoni huchakatwa kupitia Zeffy, jukwaa la nje '
                                                                                     'la ukusanyaji wa fedha.'],
 'Online donations to Body of Christ Church are processed through Zeffy, a third-party fundraising platform.': ['Les dons en ligne à Body of Christ '
                                                                                                                'Church sont traités via Zeffy, une '
                                                                                                                'plateforme tierce de collecte de '
                                                                                                                'fonds.',
                                                                                                                'Michango ya mtandaoni kwa Body of '
                                                                                                                'Christ Church huchakatwa kupitia '
                                                                                                                'Zeffy, jukwaa la ukusanyaji wa '
                                                                                                                'fedha la mhusika mwingine.'],
 'Online giving and donations.': ['Offrandes et dons en ligne.', 'Sadaka na michango mtandaoni.'],
 'Online payment processing.': ['Le traitement des paiements en ligne.', 'Uchakataji wa malipo mtandaoni.'],
 'Other information you voluntarily provide when communicating with us.': ['Autres informations que vous fournissez volontairement en communiquant '
                                                                           'avec nous.',
                                                                           'Taarifa nyingine unazotoa kwa hiari unapowasiliana nasi.'],
 'Our Beliefs': ['Nos croyances', 'Imani Yetu'],
 'Our Church': ['Notre église', 'Kanisa Letu'],
 'Our Privacy Policy describes how personal information may be collected, used and handled through our website.': ['Notre politique de '
                                                                                                                   'confidentialité décrit comment '
                                                                                                                   'les données personnelles peuvent '
                                                                                                                   'être collectées, utilisées et '
                                                                                                                   'traitées via notre site.',
                                                                                                                   'Sera yetu ya faragha inaeleza '
                                                                                                                   'jinsi taarifa binafsi '
                                                                                                                   'zinavyoweza kukusanywa, kutumiwa '
                                                                                                                   'na kushughulikiwa kupitia tovuti '
                                                                                                                   'yetu.'],
 'Our membership page allows individuals to submit an application expressing interest in joining Body of Christ Church.': ['Notre page d’adhésion '
                                                                                                                           'permet de soumettre une '
                                                                                                                           'demande exprimant le '
                                                                                                                           'souhait de rejoindre '
                                                                                                                           'Body of Christ Church.',
                                                                                                                           'Ukurasa wetu wa '
                                                                                                                           'uanachama unaruhusu watu '
                                                                                                                           'kuwasilisha ombi la '
                                                                                                                           'kuonyesha nia ya '
                                                                                                                           'kujiunga na Body of '
                                                                                                                           'Christ Church.'],
 'Our online contact and membership forms are intended for adults or parents and guardians acting on behalf of children.': ['Nos formulaires de '
                                                                                                                            'contact et d’adhésion '
                                                                                                                            'en ligne sont destinés '
                                                                                                                            'aux adultes ou aux '
                                                                                                                            'parents et tuteurs '
                                                                                                                            'agissant au nom des '
                                                                                                                            'enfants.',
                                                                                                                            'Fomu zetu za '
                                                                                                                            'mawasiliano na '
                                                                                                                            'uanachama mtandaoni '
                                                                                                                            'zinakusudiwa watu '
                                                                                                                            'wazima au wazazi na '
                                                                                                                            'walezi wanaowakilisha '
                                                                                                                            'watoto.'],
 'Our website and integrated third-party services may use cookies or similar technologies to support:': ['Notre site et les services tiers intégrés '
                                                                                                         'peuvent utiliser des cookies ou des '
                                                                                                         'technologies similaires pour faciliter :',
                                                                                                         'Tovuti yetu na huduma zilizounganishwa za '
                                                                                                         'wahusika wengine zinaweza kutumia vidakuzi '
                                                                                                         'au teknolojia zinazofanana kusaidia:'],
 'Our website and online contact services are not emergency response services.': ['Notre site et nos services de contact en ligne ne sont pas des '
                                                                                  'services d’intervention d’urgence.',
                                                                                  'Tovuti yetu na huduma zetu za mawasiliano mtandaoni si huduma za '
                                                                                  'kukabiliana na dharura.'],
 'Our website does not directly request or process full payment card details through its own donation page.': ['Notre site ne demande ni ne traite '
                                                                                                               'directement les données complètes '
                                                                                                               'des cartes de paiement sur sa propre '
                                                                                                               'page de dons.',
                                                                                                               'Tovuti yetu haiombi wala kuchakata '
                                                                                                               'moja kwa moja taarifa kamili za kadi '
                                                                                                               'za malipo kupitia ukurasa wake wa '
                                                                                                               'michango.'],
 'Our website is not an emergency response or crisis counseling service. In an immediate emergency within the United States, call 911.': ['Notre '
                                                                                                                                          'site '
                                                                                                                                          'n’est pas '
                                                                                                                                          'un '
                                                                                                                                          'service '
                                                                                                                                          'd’intervention '
                                                                                                                                          'd’urgence '
                                                                                                                                          'ni de '
                                                                                                                                          'conseil '
                                                                                                                                          'en '
                                                                                                                                          'situation '
                                                                                                                                          'de crise. '
                                                                                                                                          'En cas '
                                                                                                                                          'd’urgence '
                                                                                                                                          'immédiate '
                                                                                                                                          'aux '
                                                                                                                                          'États-Unis, '
                                                                                                                                          'appelez '
                                                                                                                                          'le 911.',
                                                                                                                                          'Tovuti '
                                                                                                                                          'yetu si '
                                                                                                                                          'huduma ya '
                                                                                                                                          'dharura '
                                                                                                                                          'wala ya '
                                                                                                                                          'ushauri '
                                                                                                                                          'wakati wa '
                                                                                                                                          'mgogoro. '
                                                                                                                                          'Ikiwa '
                                                                                                                                          'kuna '
                                                                                                                                          'dharura '
                                                                                                                                          'ya haraka '
                                                                                                                                          'nchini '
                                                                                                                                          'Marekani, '
                                                                                                                                          'piga '
                                                                                                                                          '911.'],
 'Our website may contain links to external websites, online resources, social media platforms and third-party services.': ['Notre site peut '
                                                                                                                            'contenir des liens vers '
                                                                                                                            'des sites externes, des '
                                                                                                                            'ressources en ligne, '
                                                                                                                            'des réseaux sociaux et '
                                                                                                                            'des services tiers.',
                                                                                                                            'Tovuti yetu inaweza '
                                                                                                                            'kuwa na viungo vya '
                                                                                                                            'tovuti za nje, nyenzo '
                                                                                                                            'za mtandaoni, majukwaa '
                                                                                                                            'ya mitandao ya kijamii '
                                                                                                                            'na huduma za wahusika '
                                                                                                                            'wengine.'],
 'Our website may display embedded videos, recorded sermons and livestreams hosted by YouTube.': ['Notre site peut afficher des vidéos intégrées, '
                                                                                                  'des prédications enregistrées et des diffusions '
                                                                                                  'en direct hébergées par YouTube.',
                                                                                                  'Tovuti yetu inaweza kuonyesha video '
                                                                                                  'zilizopachikwa, mahubiri yaliyorekodiwa na '
                                                                                                  'matangazo ya moja kwa moja yanayohifadhiwa na '
                                                                                                  'YouTube.'],
 'Our website may rely on external services to provide certain features.': ['Notre site peut s’appuyer sur des services externes pour fournir '
                                                                            'certaines fonctionnalités.',
                                                                            'Tovuti yetu inaweza kutegemea huduma za nje kutoa baadhi ya vipengele.'],
 'Our website photo gallery.': ['La galerie de photos de notre site.', 'Matunzio ya picha kwenye tovuti yetu.'],
 'Our website provides an opportunity to express interest in becoming a church member.': ['Notre site offre la possibilité d’exprimer votre intérêt '
                                                                                          'pour devenir membre de l’église.',
                                                                                          'Tovuti yetu inatoa nafasi ya kuonyesha nia ya kuwa '
                                                                                          'mshiriki wa kanisa.'],
 'Our website provides general information about church activities, worship services and ministries.': ['Notre site fournit des informations '
                                                                                                        'générales sur les activités, les cultes et '
                                                                                                        'les ministères de l’église.',
                                                                                                        'Tovuti yetu hutoa taarifa za jumla kuhusu '
                                                                                                        'shughuli, ibada na huduma za kanisa.'],
 'Our website uses third-party platforms to provide certain features and online services.': ['Notre site utilise des plateformes tierces pour '
                                                                                             'fournir certaines fonctionnalités et certains services '
                                                                                             'en ligne.',
                                                                                             'Tovuti yetu hutumia majukwaa ya wahusika wengine kutoa '
                                                                                             'baadhi ya vipengele na huduma za mtandaoni.'],
 'Outdated Link': ['Lien obsolète', 'Kiungo Kilichopitwa na Wakati'],
 'Page Not Found': ['Page introuvable', 'Ukurasa Haujapatikana'],
 "Parents and legal guardians should contact the church directly when requesting information about children's or youth ministries.": ['Les parents '
                                                                                                                                      'et tuteurs '
                                                                                                                                      'légaux '
                                                                                                                                      'doivent '
                                                                                                                                      'contacter '
                                                                                                                                      'directement '
                                                                                                                                      'l’église pour '
                                                                                                                                      'obtenir des '
                                                                                                                                      'informations '
                                                                                                                                      'sur les '
                                                                                                                                      'ministères '
                                                                                                                                      'des enfants '
                                                                                                                                      'ou des '
                                                                                                                                      'jeunes.',
                                                                                                                                      'Wazazi na '
                                                                                                                                      'walezi wa '
                                                                                                                                      'kisheria '
                                                                                                                                      'wanapaswa '
                                                                                                                                      'kuwasiliana '
                                                                                                                                      'moja kwa moja '
                                                                                                                                      'na kanisa '
                                                                                                                                      'wanapoomba '
                                                                                                                                      'taarifa '
                                                                                                                                      'kuhusu huduma '
                                                                                                                                      'za watoto au '
                                                                                                                                      'vijana.'],
 'Payment information entered during checkout is handled by Zeffy and its payment service providers.': ['Les informations de paiement saisies lors '
                                                                                                        'du règlement sont traitées par Zeffy et ses '
                                                                                                        'prestataires de paiement.',
                                                                                                        'Taarifa za malipo zinazoingizwa wakati wa '
                                                                                                        'kulipa hushughulikiwa na Zeffy na watoa '
                                                                                                        'huduma wake wa malipo.'],
 'Payment method information.': ['Informations sur le moyen de paiement.', 'Taarifa za njia ya malipo.'],
 'Payment processing is subject to the applicable terms of the donation platform and its payment service providers.': ['Le traitement des paiements '
                                                                                                                       'est soumis aux conditions '
                                                                                                                       'applicables de la plateforme '
                                                                                                                       'de dons et de ses '
                                                                                                                       'prestataires de paiement.',
                                                                                                                       'Uchakataji wa malipo '
                                                                                                                       'unategemea masharti '
                                                                                                                       'yanayotumika ya jukwaa la '
                                                                                                                       'michango na watoa huduma '
                                                                                                                       'wake wa malipo.'],
 'Permission may be required before reproducing, modifying or distributing protected materials.': ['Une autorisation peut être nécessaire avant de '
                                                                                                   'reproduire, modifier ou distribuer des contenus '
                                                                                                   'protégés.',
                                                                                                   'Ruhusa inaweza kuhitajika kabla ya kunakili, '
                                                                                                   'kurekebisha au kusambaza maudhui yaliyolindwa.'],
 'Personal information may be shared when necessary to provide church services, respond to your requests or meet applicable obligations.': ['Des '
                                                                                                                                            'données '
                                                                                                                                            'personnelles '
                                                                                                                                            'peuvent '
                                                                                                                                            'être '
                                                                                                                                            'partagées '
                                                                                                                                            'lorsque '
                                                                                                                                            'cela '
                                                                                                                                            'est '
                                                                                                                                            'nécessaire '
                                                                                                                                            'pour '
                                                                                                                                            'fournir '
                                                                                                                                            'les '
                                                                                                                                            'services '
                                                                                                                                            'de '
                                                                                                                                            'l’église, '
                                                                                                                                            'répondre '
                                                                                                                                            'à vos '
                                                                                                                                            'demandes '
                                                                                                                                            'ou '
                                                                                                                                            'satisfaire '
                                                                                                                                            'aux '
                                                                                                                                            'obligations '
                                                                                                                                            'applicables.',
                                                                                                                                            'Taarifa '
                                                                                                                                            'binafsi '
                                                                                                                                            'zinaweza '
                                                                                                                                            'kushirikishwa '
                                                                                                                                            'inapohitajika '
                                                                                                                                            'ili '
                                                                                                                                            'kutoa '
                                                                                                                                            'huduma '
                                                                                                                                            'za '
                                                                                                                                            'kanisa, '
                                                                                                                                            'kujibu '
                                                                                                                                            'maombi '
                                                                                                                                            'yako au '
                                                                                                                                            'kutimiza '
                                                                                                                                            'wajibu '
                                                                                                                                            'unaotumika.'],
 'Personal information may be used for purposes related to our church activities and website services.': ['Les données personnelles peuvent être '
                                                                                                          'utilisées à des fins liées aux activités '
                                                                                                          'de notre église et aux services du site.',
                                                                                                          'Taarifa binafsi zinaweza kutumiwa kwa '
                                                                                                          'madhumuni yanayohusiana na shughuli za '
                                                                                                          'kanisa letu na huduma za tovuti.'],
 'Photographs and recordings may be displayed through:': ['Les photographies et enregistrements peuvent être présentés via :',
                                                          'Picha na rekodi zinaweza kuonyeshwa kupitia:'],
 'Photographs and videos.': ['Photographies et vidéos.', 'Picha na video.'],
 'Photography and Videos': ['Photographies et vidéos', 'Picha na Video'],
 'Plan Your Visit': ['Planifiez votre visite', 'Panga Ziara Yako'],
 'Please do not include sensitive religious, financial, medical or other confidential personal information in the online membership form.': ['Veuillez '
                                                                                                                                             'ne pas '
                                                                                                                                             'inclure '
                                                                                                                                             'd’informations '
                                                                                                                                             'personnelles '
                                                                                                                                             'sensibles '
                                                                                                                                             'ou '
                                                                                                                                             'confidentielles, '
                                                                                                                                             'notamment '
                                                                                                                                             'religieuses, '
                                                                                                                                             'financières '
                                                                                                                                             'ou '
                                                                                                                                             'médicales, '
                                                                                                                                             'dans '
                                                                                                                                             'le '
                                                                                                                                             'formulaire '
                                                                                                                                             'd’adhésion '
                                                                                                                                             'en '
                                                                                                                                             'ligne.',
                                                                                                                                             'Tafadhali '
                                                                                                                                             'usijumuishe '
                                                                                                                                             'taarifa '
                                                                                                                                             'binafsi '
                                                                                                                                             'nyeti '
                                                                                                                                             'au za '
                                                                                                                                             'siri, '
                                                                                                                                             'zikiwemo '
                                                                                                                                             'za '
                                                                                                                                             'kidini, '
                                                                                                                                             'kifedha '
                                                                                                                                             'au '
                                                                                                                                             'kimatibabu, '
                                                                                                                                             'katika '
                                                                                                                                             'fomu '
                                                                                                                                             'ya '
                                                                                                                                             'uanachama '
                                                                                                                                             'mtandaoni.'],
 'Please do not submit medical records, detailed health information, financial account information, government-issued identification numbers or other sensitive information through our online forms.': ['Ne '
                                                                                                                                                                                                         'transmettez '
                                                                                                                                                                                                         'pas '
                                                                                                                                                                                                         'de '
                                                                                                                                                                                                         'dossiers '
                                                                                                                                                                                                         'médicaux, '
                                                                                                                                                                                                         'd’informations '
                                                                                                                                                                                                         'détaillées '
                                                                                                                                                                                                         'sur '
                                                                                                                                                                                                         'la '
                                                                                                                                                                                                         'santé, '
                                                                                                                                                                                                         'de '
                                                                                                                                                                                                         'données '
                                                                                                                                                                                                         'de '
                                                                                                                                                                                                         'comptes '
                                                                                                                                                                                                         'financiers, '
                                                                                                                                                                                                         'de '
                                                                                                                                                                                                         'numéros '
                                                                                                                                                                                                         'd’identification '
                                                                                                                                                                                                         'délivrés '
                                                                                                                                                                                                         'par '
                                                                                                                                                                                                         'l’État '
                                                                                                                                                                                                         'ou '
                                                                                                                                                                                                         'd’autres '
                                                                                                                                                                                                         'informations '
                                                                                                                                                                                                         'sensibles '
                                                                                                                                                                                                         'dans '
                                                                                                                                                                                                         'nos '
                                                                                                                                                                                                         'formulaires '
                                                                                                                                                                                                         'en '
                                                                                                                                                                                                         'ligne.',
                                                                                                                                                                                                         'Usiwasilishe '
                                                                                                                                                                                                         'rekodi '
                                                                                                                                                                                                         'za '
                                                                                                                                                                                                         'matibabu, '
                                                                                                                                                                                                         'taarifa '
                                                                                                                                                                                                         'za '
                                                                                                                                                                                                         'kina '
                                                                                                                                                                                                         'za '
                                                                                                                                                                                                         'afya, '
                                                                                                                                                                                                         'taarifa '
                                                                                                                                                                                                         'za '
                                                                                                                                                                                                         'akaunti '
                                                                                                                                                                                                         'za '
                                                                                                                                                                                                         'fedha, '
                                                                                                                                                                                                         'nambari '
                                                                                                                                                                                                         'za '
                                                                                                                                                                                                         'vitambulisho '
                                                                                                                                                                                                         'vya '
                                                                                                                                                                                                         'serikali '
                                                                                                                                                                                                         'au '
                                                                                                                                                                                                         'taarifa '
                                                                                                                                                                                                         'nyingine '
                                                                                                                                                                                                         'nyeti '
                                                                                                                                                                                                         'kupitia '
                                                                                                                                                                                                         'fomu '
                                                                                                                                                                                                         'zetu '
                                                                                                                                                                                                         'za '
                                                                                                                                                                                                         'mtandaoni.'],
 "Please review Zeffy's privacy policy before completing an online donation.": ['Veuillez consulter la politique de confidentialité de Zeffy avant '
                                                                                'd’effectuer un don en ligne.',
                                                                                'Tafadhali soma sera ya faragha ya Zeffy kabla ya kukamilisha '
                                                                                'mchango wa mtandaoni.'],
 'Please review the Privacy Policy before submitting personal information through online services.': ['Veuillez consulter la politique de '
                                                                                                      'confidentialité avant de transmettre des '
                                                                                                      'données personnelles via les services en '
                                                                                                      'ligne.',
                                                                                                      'Tafadhali soma sera ya faragha kabla ya '
                                                                                                      'kuwasilisha taarifa binafsi kupitia huduma za '
                                                                                                      'mtandaoni.'],
 'Please review the terms and conditions associated with using the Body of Christ Church website and online services.': ['Veuillez consulter les '
                                                                                                                         'conditions relatives à '
                                                                                                                         'l’utilisation du site et '
                                                                                                                         'des services en ligne de '
                                                                                                                         'Body of Christ Church.',
                                                                                                                         'Tafadhali soma masharti '
                                                                                                                         'yanayohusiana na matumizi '
                                                                                                                         'ya tovuti na huduma za '
                                                                                                                         'mtandaoni za Body of '
                                                                                                                         'Christ Church.'],
 'Policy Changes': ['Modifications de la politique', 'Mabadiliko ya Sera'],
 'Prayer Requests': ['Demandes de prière', 'Maombi ya Maombezi'],
 'Privacy': ['Confidentialité', 'Faragha'],
 'Privacy Policy': ['Politique de confidentialité', 'Sera ya Faragha'],
 'Privacy Policy | Body of Christ Church': ['Politique de confidentialité – Body of Christ Church', 'Sera ya Faragha – Body of Christ Church'],
 'Processes contact and membership form submissions.': ['Traite les formulaires de contact et d’adhésion soumis.',
                                                        'Huchakata fomu zilizowasilishwa za mawasiliano na uanachama.'],
 'Prohibited Activities': ['Activités interdites', 'Shughuli Zilizokatazwa'],
 'Prohibited activities include:': ['Les activités interdites comprennent :', 'Shughuli zilizokatazwa ni pamoja na:'],
 'Protect Your Personal Information': ['Protégez vos données personnelles', 'Linda Taarifa Zako Binafsi'],
 'Provide accurate information when submitting forms.': ['Fournir des informations exactes lors de la soumission de formulaires.',
                                                         'Toa taarifa sahihi unapowasilisha fomu.'],
 'Provides church location and direction information.': ['Fournit des informations sur l’emplacement de l’église et les itinéraires.',
                                                         'Hutoa taarifa za mahali kanisa lilipo na maelekezo ya kufika huko.'],
 'Provides online donation and fundraising services.': ['Fournit des services de dons et de collecte de fonds en ligne.',
                                                        'Hutoa huduma za michango na ukusanyaji wa fedha mtandaoni.'],
 'Providing information about church services and events.': ['Fournir des informations sur les cultes et événements de l’église.',
                                                             'Kutoa taarifa kuhusu ibada na matukio ya kanisa.'],
 'Psalm 119:105 (KJV)': ['Psaume 119:105 (traduction du KJV)', 'Zaburi 119:105 (tafsiri ya KJV)'],
 'Read Our Privacy Policy': ['Lire notre politique de confidentialité', 'Soma Sera Yetu ya Faragha'],
 'Recorded sermons.': ['Prédications enregistrées.', 'Mahubiri yaliyorekodiwa.'],
 'Recorded worship services.': ['Les cultes enregistrés.', 'Ibada zilizorekodiwa.'],
 'Removal requests involving content on external platforms may be subject to the capabilities and policies of those platforms.': ['Les demandes de '
                                                                                                                                  'retrait '
                                                                                                                                  'concernant des '
                                                                                                                                  'contenus sur des '
                                                                                                                                  'plateformes '
                                                                                                                                  'externes peuvent '
                                                                                                                                  'être soumises aux '
                                                                                                                                  'capacités et '
                                                                                                                                  'politiques de ces '
                                                                                                                                  'plateformes.',
                                                                                                                                  'Maombi ya kuondoa '
                                                                                                                                  'maudhui kwenye '
                                                                                                                                  'majukwaa ya nje '
                                                                                                                                  'yanaweza '
                                                                                                                                  'kutegemea uwezo '
                                                                                                                                  'na sera za '
                                                                                                                                  'majukwaa hayo.'],
 'Removed Page': ['Page supprimée', 'Ukurasa Ulioondolewa'],
 'Report a Website Issue': ['Signaler un problème sur le site', 'Ripoti Tatizo la Tovuti'],
 'Request Content Removal': ['Demander le retrait de contenu', 'Omba Kuondolewa kwa Maudhui'],
 'Requesting Photo or Video Removal': ['Demander le retrait d’une photo ou vidéo', 'Kuomba Kuondolewa kwa Picha au Video'],
 'Requests involving information controlled by third-party services may need to be directed to the appropriate service provider.': ['Les demandes '
                                                                                                                                    'concernant des '
                                                                                                                                    'informations '
                                                                                                                                    'contrôlées par '
                                                                                                                                    'des services '
                                                                                                                                    'tiers peuvent '
                                                                                                                                    'devoir être '
                                                                                                                                    'adressées au '
                                                                                                                                    'prestataire '
                                                                                                                                    'concerné.',
                                                                                                                                    'Maombi '
                                                                                                                                    'yanayohusu '
                                                                                                                                    'taarifa '
                                                                                                                                    'zinazodhibitiwa '
                                                                                                                                    'na huduma za '
                                                                                                                                    'wahusika '
                                                                                                                                    'wengine '
                                                                                                                                    'yanaweza '
                                                                                                                                    'kuhitaji '
                                                                                                                                    'kuelekezwa kwa '
                                                                                                                                    'mtoa huduma '
                                                                                                                                    'husika.'],
 'Requests will be considered according to applicable requirements and donation platform procedures.': ['Les demandes seront examinées conformément '
                                                                                                        'aux exigences applicables et aux procédures '
                                                                                                        'de la plateforme de dons.',
                                                                                                        'Maombi yatazingatiwa kulingana na matakwa '
                                                                                                        'yanayotumika na taratibu za jukwaa la '
                                                                                                        'michango.'],
 'Resources': ['Ressources', 'Nyenzo'],
 'Respect copyright and intellectual property.': ['Respecter le droit d’auteur et la propriété intellectuelle.',
                                                  'Heshimu hakimiliki na haki za miliki bunifu.'],
 'Respect the privacy and dignity of others.': ['Respecter la vie privée et la dignité d’autrui.', 'Heshimu faragha na utu wa wengine.'],
 'Respond to membership inquiries.': ['Répondre aux demandes d’adhésion.', 'Kujibu maulizo kuhusu uanachama.'],
 'Responding to questions and general inquiries.': ['Répondre aux questions et demandes générales.', 'Kujibu maswali na maulizo ya jumla.'],
 'Responding to submitted inquiries.': ['La réponse aux demandes transmises.', 'Kujibu maulizo yaliyowasilishwa.'],
 'Responding to volunteering and ministry inquiries.': ['Répondre aux demandes concernant le bénévolat et les ministères.',
                                                        'Kujibu maulizo kuhusu kujitolea na huduma za kanisa.'],
 'Responsible Website Usage': ['Utilisation responsable du site', 'Matumizi ya Tovuti kwa Uwajibikaji'],
 'Retention considerations may include:': ['Les considérations relatives à la conservation peuvent inclure :',
                                           'Sababu za uhifadhi zinaweza kujumuisha:'],
 'Return to Homepage': ['Retour à l’accueil', 'Rudi Ukurasa wa Mwanzo'],
 'Review of a photograph or video involving your privacy.': ['L’examen d’une photo ou vidéo concernant votre vie privée.',
                                                             'Mapitio ya picha au video inayohusu faragha yako.'],
 'Reviewing membership applications.': ['Examiner les demandes d’adhésion.', 'Kupitia maombi ya uanachama.'],
 'Security and fraud prevention.': ['La sécurité et la prévention de la fraude.', 'Usalama na kuzuia udanganyifu.'],
 'Send Privacy Inquiry': ['Envoyer une demande de confidentialité', 'Tuma Ombi Kuhusu Faragha'],
 'Sending unsolicited advertisements, spam or unauthorized promotions.': ['Envoyer des publicités non sollicitées, des pourriels ou des promotions '
                                                                          'non autorisées.',
                                                                          'Kutuma matangazo yasiyoombwa, ujumbe taka au promosheni '
                                                                          'zisizoidhinishwa.'],
 'Service preferences.': ['Les préférences de service.', 'Mapendeleo ya huduma.'],
 'Service providers that support website operations.': ['Les prestataires qui assurent le fonctionnement du site.',
                                                        'Watoa huduma wanaosaidia uendeshaji wa tovuti.'],
 'Service schedules, event dates, ministry activities and other information may change.': ['Les horaires des cultes, dates d’événements, activités '
                                                                                           'des ministères et autres informations peuvent changer.',
                                                                                           'Ratiba za ibada, tarehe za matukio, shughuli za huduma '
                                                                                           'za kanisa na taarifa nyingine zinaweza kubadilika.'],
 'Sioux Falls, South Dakota, United States': ['Sioux Falls, Dakota du Sud, États-Unis', 'Sioux Falls, South Dakota, Marekani'],
 'Skip to main content': ['Aller au contenu principal', 'Nenda kwenye maudhui makuu'],
 'Some information may need to be retained because of applicable legal, financial or administrative obligations.': ['Certaines informations peuvent '
                                                                                                                    'devoir être conservées en '
                                                                                                                    'raison d’obligations légales, '
                                                                                                                    'financières ou administratives '
                                                                                                                    'applicables.',
                                                                                                                    'Huenda baadhi ya taarifa '
                                                                                                                    'zikahitaji kuhifadhiwa kutokana '
                                                                                                                    'na wajibu wa kisheria, kifedha '
                                                                                                                    'au kiutawala unaotumika.'],
 'Some website pages may use fonts provided by Google.': ['Certaines pages du site peuvent utiliser des polices fournies par Google.',
                                                          'Baadhi ya kurasa za tovuti zinaweza kutumia fonti zinazotolewa na Google.'],
 'Spiritual Resources': ['Ressources spirituelles', 'Nyenzo za Kiroho'],
 'Spiritual encouragement and religious materials are not substitutes for professional medical, legal, financial or mental health advice.': ['Les '
                                                                                                                                             'encouragements '
                                                                                                                                             'spirituels '
                                                                                                                                             'et les '
                                                                                                                                             'contenus '
                                                                                                                                             'religieux '
                                                                                                                                             'ne '
                                                                                                                                             'remplacent '
                                                                                                                                             'pas '
                                                                                                                                             'les '
                                                                                                                                             'conseils '
                                                                                                                                             'professionnels '
                                                                                                                                             'en '
                                                                                                                                             'matière '
                                                                                                                                             'médicale, '
                                                                                                                                             'juridique, '
                                                                                                                                             'financière '
                                                                                                                                             'ou de '
                                                                                                                                             'santé '
                                                                                                                                             'mentale.',
                                                                                                                                             'Mawaidha '
                                                                                                                                             'ya '
                                                                                                                                             'kiroho '
                                                                                                                                             'na '
                                                                                                                                             'nyenzo '
                                                                                                                                             'za '
                                                                                                                                             'kidini '
                                                                                                                                             'si '
                                                                                                                                             'mbadala '
                                                                                                                                             'wa '
                                                                                                                                             'ushauri '
                                                                                                                                             'wa '
                                                                                                                                             'kitaalamu '
                                                                                                                                             'wa '
                                                                                                                                             'matibabu, '
                                                                                                                                             'sheria, '
                                                                                                                                             'fedha '
                                                                                                                                             'au '
                                                                                                                                             'afya '
                                                                                                                                             'ya '
                                                                                                                                             'akili.'],
 'Stay informed about upcoming church activities.': ['Restez informé des prochaines activités de l’église.',
                                                     'Pata taarifa kuhusu shughuli zijazo za kanisa.'],
 'Submit a Privacy Inquiry': ['Soumettre une demande de confidentialité', 'Wasilisha Ombi Kuhusu Faragha'],
 'Submitting an online application does not automatically establish church membership.': ['La soumission d’une demande en ligne ne confère pas '
                                                                                          'automatiquement la qualité de membre de l’église.',
                                                                                          'Kuwasilisha ombi mtandaoni hakumpi mtu uanachama wa '
                                                                                          'kanisa moja kwa moja.'],
 'Submitting fraudulent, abusive, threatening or misleading information.': ['Soumettre des informations frauduleuses, abusives, menaçantes ou '
                                                                            'trompeuses.',
                                                                            'Kuwasilisha taarifa za udanganyifu, matusi, vitisho au zinazopotosha.'],
 'Table of Contents': ['Table des matières', 'Yaliyomo'],
 'Technical Information': ['Informations techniques', 'Taarifa za Kiufundi'],
 'Telephone number.': ['Numéro de téléphone.', 'Nambari ya simu.'],
 'Terms of Use': ['Conditions d’utilisation', 'Masharti ya Matumizi'],
 'Terms of Use | Body of Christ Church': ['Conditions d’utilisation – Body of Christ Church', 'Masharti ya Matumizi – Body of Christ Church'],
 'Thank You for Connecting With Us!': ['Merci d’avoir pris contact avec nous !', 'Asante kwa Kuwasiliana Nasi!'],
 'Thank You | Body of Christ Church': ['Merci – Body of Christ Church', 'Asante – Body of Christ Church'],
 'Thank you for taking the time to review our Privacy Policy.': ['Merci d’avoir pris le temps de consulter notre politique de confidentialité.',
                                                                 'Asante kwa kutumia muda kusoma sera yetu ya faragha.'],
 'Thank you for visiting the Body of Christ Church website.': ['Merci d’avoir visité le site de Body of Christ Church.',
                                                               'Asante kwa kutembelea tovuti ya Body of Christ Church.'],
 'The church may receive donation-related information necessary for recordkeeping, donor communications and financial administration.': ['L’église '
                                                                                                                                         'peut '
                                                                                                                                         'recevoir '
                                                                                                                                         'les '
                                                                                                                                         'informations '
                                                                                                                                         'relatives '
                                                                                                                                         'aux dons '
                                                                                                                                         'nécessaires '
                                                                                                                                         'à la tenue '
                                                                                                                                         'des '
                                                                                                                                         'dossiers, '
                                                                                                                                         'aux '
                                                                                                                                         'communications '
                                                                                                                                         'avec les '
                                                                                                                                         'donateurs '
                                                                                                                                         'et à la '
                                                                                                                                         'gestion '
                                                                                                                                         'financière.',
                                                                                                                                         'Kanisa '
                                                                                                                                         'linaweza '
                                                                                                                                         'kupokea '
                                                                                                                                         'taarifa za '
                                                                                                                                         'michango '
                                                                                                                                         'zinazohitajika '
                                                                                                                                         'kwa '
                                                                                                                                         'utunzaji '
                                                                                                                                         'wa '
                                                                                                                                         'kumbukumbu, '
                                                                                                                                         'mawasiliano '
                                                                                                                                         'na watoaji '
                                                                                                                                         'na '
                                                                                                                                         'usimamizi '
                                                                                                                                         'wa fedha.'],
 'The collection of technical information depends on the services being used and their configuration.': ['La collecte d’informations techniques '
                                                                                                         'dépend des services utilisés et de leur '
                                                                                                         'configuration.',
                                                                                                         'Ukusanyaji wa taarifa za kiufundi '
                                                                                                         'hutegemea huduma zinazotumika na '
                                                                                                         'mipangilio yake.'],
 'The information collected depends on how you interact with our website and church services.': ['Les informations recueillies dépendent de votre '
                                                                                                 'utilisation de notre site et des services de '
                                                                                                 'l’église.',
                                                                                                 'Taarifa zinazokusanywa hutegemea jinsi unavyotumia '
                                                                                                 'tovuti yetu na huduma za kanisa.'],
 'The length of time personal information is retained may depend on the reason it was collected, operational needs and applicable legal requirements.': ['La '
                                                                                                                                                         'durée '
                                                                                                                                                         'de '
                                                                                                                                                         'conservation '
                                                                                                                                                         'des '
                                                                                                                                                         'données '
                                                                                                                                                         'personnelles '
                                                                                                                                                         'peut '
                                                                                                                                                         'dépendre '
                                                                                                                                                         'du '
                                                                                                                                                         'motif '
                                                                                                                                                         'de '
                                                                                                                                                         'leur '
                                                                                                                                                         'collecte, '
                                                                                                                                                         'des '
                                                                                                                                                         'besoins '
                                                                                                                                                         'opérationnels '
                                                                                                                                                         'et '
                                                                                                                                                         'des '
                                                                                                                                                         'exigences '
                                                                                                                                                         'légales '
                                                                                                                                                         'applicables.',
                                                                                                                                                         'Muda '
                                                                                                                                                         'wa '
                                                                                                                                                         'kuhifadhi '
                                                                                                                                                         'taarifa '
                                                                                                                                                         'binafsi '
                                                                                                                                                         'unaweza '
                                                                                                                                                         'kutegemea '
                                                                                                                                                         'sababu '
                                                                                                                                                         'ya '
                                                                                                                                                         'kukusanywa '
                                                                                                                                                         'kwake, '
                                                                                                                                                         'mahitaji '
                                                                                                                                                         'ya '
                                                                                                                                                         'uendeshaji '
                                                                                                                                                         'na '
                                                                                                                                                         'matakwa '
                                                                                                                                                         'ya '
                                                                                                                                                         'kisheria '
                                                                                                                                                         'yanayotumika.'],
 'The link you followed may point to a page that has been moved or renamed.': ['Le lien suivi peut pointer vers une page qui a été déplacée ou '
                                                                               'renommée.',
                                                                               'Kiungo ulichofuata huenda kinaelekeza kwenye ukurasa uliohamishwa au '
                                                                               'uliobadilishwa jina.'],
 'The requested content may no longer be available on our website.': ['Le contenu demandé n’est peut-être plus disponible sur notre site.',
                                                                      'Huenda maudhui yaliyoombwa hayapatikani tena kwenye tovuti yetu.'],
 'The website address may have been entered incorrectly. Check the URL for typing errors.': ['L’adresse du site a peut-être été saisie '
                                                                                             'incorrectement. Vérifiez que l’URL ne comporte pas de '
                                                                                             'faute de frappe.',
                                                                                             'Huenda anwani ya tovuti imeingizwa vibaya. Hakikisha '
                                                                                             'URL haina makosa ya kuandika.'],
 'These Terms of Use describe the conditions associated with accessing and using our website, resources and related online services.': ['Ces '
                                                                                                                                        'conditions '
                                                                                                                                        'décrivent '
                                                                                                                                        'les '
                                                                                                                                        'modalités '
                                                                                                                                        'd’accès et '
                                                                                                                                        'd’utilisation '
                                                                                                                                        'de notre '
                                                                                                                                        'site, de '
                                                                                                                                        'ses '
                                                                                                                                        'ressources '
                                                                                                                                        'et des '
                                                                                                                                        'services en '
                                                                                                                                        'ligne '
                                                                                                                                        'associés.',
                                                                                                                                        'Masharti '
                                                                                                                                        'haya '
                                                                                                                                        'yanaeleza '
                                                                                                                                        'hali '
                                                                                                                                        'zinazohusiana '
                                                                                                                                        'na kufikia '
                                                                                                                                        'na kutumia '
                                                                                                                                        'tovuti '
                                                                                                                                        'yetu, '
                                                                                                                                        'nyenzo zake '
                                                                                                                                        'na huduma '
                                                                                                                                        'husika za '
                                                                                                                                        'mtandaoni.'],
 'These Terms of Use may be updated to reflect changes in website functionality, church operations, external services or applicable requirements.': ['Ces '
                                                                                                                                                     'conditions '
                                                                                                                                                     'peuvent '
                                                                                                                                                     'être '
                                                                                                                                                     'mises '
                                                                                                                                                     'à '
                                                                                                                                                     'jour '
                                                                                                                                                     'pour '
                                                                                                                                                     'refléter '
                                                                                                                                                     'les '
                                                                                                                                                     'changements '
                                                                                                                                                     'de '
                                                                                                                                                     'fonctionnalités '
                                                                                                                                                     'du '
                                                                                                                                                     'site, '
                                                                                                                                                     'des '
                                                                                                                                                     'activités '
                                                                                                                                                     'de '
                                                                                                                                                     'l’église, '
                                                                                                                                                     'des '
                                                                                                                                                     'services '
                                                                                                                                                     'externes '
                                                                                                                                                     'ou '
                                                                                                                                                     'des '
                                                                                                                                                     'exigences '
                                                                                                                                                     'applicables.',
                                                                                                                                                     'Masharti '
                                                                                                                                                     'haya '
                                                                                                                                                     'ya '
                                                                                                                                                     'matumizi '
                                                                                                                                                     'yanaweza '
                                                                                                                                                     'kusasishwa '
                                                                                                                                                     'ili '
                                                                                                                                                     'kuonyesha '
                                                                                                                                                     'mabadiliko '
                                                                                                                                                     'ya '
                                                                                                                                                     'utendaji '
                                                                                                                                                     'wa '
                                                                                                                                                     'tovuti, '
                                                                                                                                                     'shughuli '
                                                                                                                                                     'za '
                                                                                                                                                     'kanisa, '
                                                                                                                                                     'huduma '
                                                                                                                                                     'za '
                                                                                                                                                     'nje '
                                                                                                                                                     'au '
                                                                                                                                                     'matakwa '
                                                                                                                                                     'yanayotumika.'],
 'These materials may include:': ['Ces contenus peuvent inclure :', 'Maudhui haya yanaweza kujumuisha:'],
 'These providers may process information according to their own privacy policies.': ['Ces prestataires peuvent traiter les informations selon leurs '
                                                                                      'propres politiques de confidentialité.',
                                                                                      'Watoa huduma hawa wanaweza kuchakata taarifa kulingana na '
                                                                                      'sera zao za faragha.'],
 'These purposes may include:': ['Ces finalités peuvent inclure :', 'Madhumuni hayo yanaweza kujumuisha:'],
 'These websites operate independently and may have different privacy and security practices.': ['Ces sites fonctionnent indépendamment et peuvent '
                                                                                                 'avoir des pratiques de confidentialité et de '
                                                                                                 'sécurité différentes.',
                                                                                                 'Tovuti hizi zinaendeshwa kwa kujitegemea na '
                                                                                                 'zinaweza kuwa na taratibu tofauti za faragha na '
                                                                                                 'usalama.'],
 'Third-Party Services': ['Services tiers', 'Huduma za Wahusika Wengine'],
 'Third-party providers may process information in the United States or other locations where they operate.': ['Les prestataires tiers peuvent '
                                                                                                               'traiter les informations aux '
                                                                                                               'États-Unis ou dans d’autres lieux où '
                                                                                                               'ils exercent leurs activités.',
                                                                                                               'Watoa huduma wa nje wanaweza '
                                                                                                               'kuchakata taarifa nchini Marekani au '
                                                                                                               'katika maeneo mengine wanakofanya '
                                                                                                               'kazi.'],
 'Third-party services may also use cookies for analytics, personalization or advertising according to their own policies and your privacy settings.': ['Les '
                                                                                                                                                        'services '
                                                                                                                                                        'tiers '
                                                                                                                                                        'peuvent '
                                                                                                                                                        'aussi '
                                                                                                                                                        'utiliser '
                                                                                                                                                        'des '
                                                                                                                                                        'cookies '
                                                                                                                                                        'à '
                                                                                                                                                        'des '
                                                                                                                                                        'fins '
                                                                                                                                                        'd’analyse, '
                                                                                                                                                        'de '
                                                                                                                                                        'personnalisation '
                                                                                                                                                        'ou '
                                                                                                                                                        'de '
                                                                                                                                                        'publicité '
                                                                                                                                                        'selon '
                                                                                                                                                        'leurs '
                                                                                                                                                        'politiques '
                                                                                                                                                        'et '
                                                                                                                                                        'vos '
                                                                                                                                                        'paramètres '
                                                                                                                                                        'de '
                                                                                                                                                        'confidentialité.',
                                                                                                                                                        'Huduma '
                                                                                                                                                        'za '
                                                                                                                                                        'wahusika '
                                                                                                                                                        'wengine '
                                                                                                                                                        'pia '
                                                                                                                                                        'zinaweza '
                                                                                                                                                        'kutumia '
                                                                                                                                                        'vidakuzi '
                                                                                                                                                        'kwa '
                                                                                                                                                        'uchanganuzi, '
                                                                                                                                                        'ubinafsishaji '
                                                                                                                                                        'au '
                                                                                                                                                        'matangazo '
                                                                                                                                                        'ya '
                                                                                                                                                        'biashara '
                                                                                                                                                        'kulingana '
                                                                                                                                                        'na '
                                                                                                                                                        'sera '
                                                                                                                                                        'zao '
                                                                                                                                                        'na '
                                                                                                                                                        'mipangilio '
                                                                                                                                                        'yako '
                                                                                                                                                        'ya '
                                                                                                                                                        'faragha.'],
 'Third-party services may maintain their own retention schedules.': ['Les services tiers peuvent appliquer leurs propres durées de conservation.',
                                                                      'Huduma za wahusika wengine zinaweza kuwa na ratiba zao za uhifadhi.'],
 'This Privacy Policy explains what personal information may be collected, how that information may be used, and the choices available to you when interacting with our website.': ['Cette '
                                                                                                                                                                                    'politique '
                                                                                                                                                                                    'explique '
                                                                                                                                                                                    'quelles '
                                                                                                                                                                                    'données '
                                                                                                                                                                                    'personnelles '
                                                                                                                                                                                    'peuvent '
                                                                                                                                                                                    'être '
                                                                                                                                                                                    'collectées, '
                                                                                                                                                                                    'comment '
                                                                                                                                                                                    'elles '
                                                                                                                                                                                    'peuvent '
                                                                                                                                                                                    'être '
                                                                                                                                                                                    'utilisées '
                                                                                                                                                                                    'et '
                                                                                                                                                                                    'quels '
                                                                                                                                                                                    'choix '
                                                                                                                                                                                    's’offrent '
                                                                                                                                                                                    'à '
                                                                                                                                                                                    'vous '
                                                                                                                                                                                    'lorsque '
                                                                                                                                                                                    'vous '
                                                                                                                                                                                    'utilisez '
                                                                                                                                                                                    'notre '
                                                                                                                                                                                    'site.',
                                                                                                                                                                                    'Sera '
                                                                                                                                                                                    'hii '
                                                                                                                                                                                    'inaeleza '
                                                                                                                                                                                    'taarifa '
                                                                                                                                                                                    'binafsi '
                                                                                                                                                                                    'zinazoweza '
                                                                                                                                                                                    'kukusanywa, '
                                                                                                                                                                                    'jinsi '
                                                                                                                                                                                    'zinavyoweza '
                                                                                                                                                                                    'kutumiwa '
                                                                                                                                                                                    'na '
                                                                                                                                                                                    'chaguo '
                                                                                                                                                                                    'ulizo '
                                                                                                                                                                                    'nazo '
                                                                                                                                                                                    'unapotumia '
                                                                                                                                                                                    'tovuti '
                                                                                                                                                                                    'yetu.'],
 'This Privacy Policy may be updated from time to time to reflect changes to our website, church services, third-party providers or applicable requirements.': ['Cette '
                                                                                                                                                                'politique '
                                                                                                                                                                'peut '
                                                                                                                                                                'être '
                                                                                                                                                                'mise '
                                                                                                                                                                'à '
                                                                                                                                                                'jour '
                                                                                                                                                                'de '
                                                                                                                                                                'temps '
                                                                                                                                                                'à '
                                                                                                                                                                'autre '
                                                                                                                                                                'pour '
                                                                                                                                                                'refléter '
                                                                                                                                                                'les '
                                                                                                                                                                'changements '
                                                                                                                                                                'de '
                                                                                                                                                                'notre '
                                                                                                                                                                'site, '
                                                                                                                                                                'des '
                                                                                                                                                                'services '
                                                                                                                                                                'de '
                                                                                                                                                                'l’église, '
                                                                                                                                                                'des '
                                                                                                                                                                'prestataires '
                                                                                                                                                                'tiers '
                                                                                                                                                                'ou '
                                                                                                                                                                'des '
                                                                                                                                                                'exigences '
                                                                                                                                                                'applicables.',
                                                                                                                                                                'Sera '
                                                                                                                                                                'hii '
                                                                                                                                                                'ya '
                                                                                                                                                                'faragha '
                                                                                                                                                                'inaweza '
                                                                                                                                                                'kusasishwa '
                                                                                                                                                                'mara '
                                                                                                                                                                'kwa '
                                                                                                                                                                'mara '
                                                                                                                                                                'ili '
                                                                                                                                                                'kuonyesha '
                                                                                                                                                                'mabadiliko '
                                                                                                                                                                'ya '
                                                                                                                                                                'tovuti '
                                                                                                                                                                'yetu, '
                                                                                                                                                                'huduma '
                                                                                                                                                                'za '
                                                                                                                                                                'kanisa, '
                                                                                                                                                                'watoa '
                                                                                                                                                                'huduma '
                                                                                                                                                                'wa '
                                                                                                                                                                'nje '
                                                                                                                                                                'au '
                                                                                                                                                                'matakwa '
                                                                                                                                                                'yanayotumika.'],
 'This policy applies to information associated with our website, online forms and related online church services.': ['Cette politique s’applique '
                                                                                                                      'aux informations liées à '
                                                                                                                      'notre site, à nos formulaires '
                                                                                                                      'en ligne et aux services en '
                                                                                                                      'ligne connexes de l’église.',
                                                                                                                      'Sera hii inahusu taarifa '
                                                                                                                      'zinazohusiana na tovuti yetu, '
                                                                                                                      'fomu za mtandaoni na huduma '
                                                                                                                      'husika za kanisa za '
                                                                                                                      'mtandaoni.'],
 'This website provides information about Body of Christ Church and supports communication with our church community.': ['Ce site fournit des '
                                                                                                                         'informations sur Body of '
                                                                                                                         'Christ Church et facilite '
                                                                                                                         'la communication avec '
                                                                                                                         'notre communauté '
                                                                                                                         'ecclésiale.',
                                                                                                                         'Tovuti hii hutoa taarifa '
                                                                                                                         'kuhusu Body of Christ '
                                                                                                                         'Church na kusaidia '
                                                                                                                         'mawasiliano na jamii ya '
                                                                                                                         'kanisa letu.'],
 'To the extent permitted by applicable law, Body of Christ Church does not guarantee that website information or online services will always be complete, accurate or uninterrupted.': ['Dans '
                                                                                                                                                                                         'la '
                                                                                                                                                                                         'mesure '
                                                                                                                                                                                         'permise '
                                                                                                                                                                                         'par '
                                                                                                                                                                                         'la '
                                                                                                                                                                                         'loi '
                                                                                                                                                                                         'applicable, '
                                                                                                                                                                                         'Body '
                                                                                                                                                                                         'of '
                                                                                                                                                                                         'Christ '
                                                                                                                                                                                         'Church '
                                                                                                                                                                                         'ne '
                                                                                                                                                                                         'garantit '
                                                                                                                                                                                         'pas '
                                                                                                                                                                                         'que '
                                                                                                                                                                                         'les '
                                                                                                                                                                                         'informations '
                                                                                                                                                                                         'du '
                                                                                                                                                                                         'site '
                                                                                                                                                                                         'ou '
                                                                                                                                                                                         'les '
                                                                                                                                                                                         'services '
                                                                                                                                                                                         'en '
                                                                                                                                                                                         'ligne '
                                                                                                                                                                                         'seront '
                                                                                                                                                                                         'toujours '
                                                                                                                                                                                         'complets, '
                                                                                                                                                                                         'exacts '
                                                                                                                                                                                         'ou '
                                                                                                                                                                                         'ininterrompus.',
                                                                                                                                                                                         'Kwa '
                                                                                                                                                                                         'kiwango '
                                                                                                                                                                                         'kinachoruhusiwa '
                                                                                                                                                                                         'na '
                                                                                                                                                                                         'sheria '
                                                                                                                                                                                         'inayotumika, '
                                                                                                                                                                                         'Body '
                                                                                                                                                                                         'of '
                                                                                                                                                                                         'Christ '
                                                                                                                                                                                         'Church '
                                                                                                                                                                                         'haihakikishi '
                                                                                                                                                                                         'kwamba '
                                                                                                                                                                                         'taarifa '
                                                                                                                                                                                         'za '
                                                                                                                                                                                         'tovuti '
                                                                                                                                                                                         'au '
                                                                                                                                                                                         'huduma '
                                                                                                                                                                                         'za '
                                                                                                                                                                                         'mtandaoni '
                                                                                                                                                                                         'zitakuwa '
                                                                                                                                                                                         'kamili, '
                                                                                                                                                                                         'sahihi '
                                                                                                                                                                                         'au '
                                                                                                                                                                                         'zisizokatizwa '
                                                                                                                                                                                         'wakati '
                                                                                                                                                                                         'wote.'],
 'Transaction date.': ['Date de la transaction.', 'Tarehe ya muamala.'],
 'Transparency, Trust and Responsibility': ['Transparence, confiance et responsabilité', 'Uwazi, Uaminifu na Uwajibikaji'],
 'United States': ['États-Unis', 'Marekani'],
 'Upcoming Events': ['Événements à venir', 'Matukio Yajayo'],
 'Updated terms and their revision date will be published on this page.': ['Les conditions mises à jour et leur date de révision seront publiées sur '
                                                                           'cette page.',
                                                                           'Masharti yaliyosasishwa na tarehe ya marekebisho yake yatachapishwa '
                                                                           'kwenye ukurasa huu.'],
 'Uploading malicious software or harmful content.': ['Téléverser des logiciels malveillants ou du contenu nuisible.',
                                                      'Kupakia programu hasidi au maudhui yenye madhara.'],
 'Use website resources for appropriate purposes.': ['Utiliser les ressources du site à des fins appropriées.',
                                                     'Tumia nyenzo za tovuti kwa madhumuni yanayofaa.'],
 'User Submissions': ['Contenus soumis par les utilisateurs', 'Taarifa Zinazowasilishwa na Watumiaji'],
 'Users must not misuse the website or interfere with its operation.': ['Les utilisateurs ne doivent pas faire un usage abusif du site ni perturber '
                                                                        'son fonctionnement.',
                                                                        'Watumiaji hawapaswi kutumia tovuti vibaya au kuingilia utendaji wake.'],
 'View Events': ['Voir les événements', 'Tazama Matukio'],
 'View Formspree Privacy Policy': ['Voir la politique de confidentialité de Formspree', 'Soma Sera ya Faragha ya Formspree'],
 'View Gallery': ['Voir la galerie', 'Tazama Matunzio'],
 'View Google Privacy Policy': ['Voir la politique de confidentialité de Google', 'Soma Sera ya Faragha ya Google'],
 'View Privacy Policy': ['Voir la politique de confidentialité', 'Soma Sera ya Faragha'],
 'View Resources': ['Voir les ressources', 'Tazama Nyenzo'],
 'View Zeffy Privacy Policy': ['Voir la politique de confidentialité de Zeffy', 'Soma Sera ya Faragha ya Zeffy'],
 'Visit Formspree': ['Visiter Formspree', 'Tembelea Formspree'],
 'Visit Membership Page': ['Consulter la page d’adhésion', 'Tembelea Ukurasa wa Uanachama'],
 'Visit Us': ['Rendez-nous visite', 'Tutembelee'],
 'Visit Zeffy': ['Visiter Zeffy', 'Tembelea Zeffy'],
 'Visitors are encouraged to exercise appropriate judgment when using information and external services.': ['Les visiteurs sont encouragés à faire '
                                                                                                            'preuve de discernement lorsqu’ils '
                                                                                                            'utilisent les informations et les '
                                                                                                            'services externes.',
                                                                                                            'Wageni wanahimizwa kutumia busara '
                                                                                                            'wanapotumia taarifa na huduma za nje.'],
 'Visitors are expected to use this website lawfully, respectfully and responsibly.': ['Les visiteurs sont tenus d’utiliser ce site de manière '
                                                                                       'légale, respectueuse et responsable.',
                                                                                       'Wageni wanatarajiwa kutumia tovuti hii kwa kufuata sheria, '
                                                                                       'kwa heshima na kwa uwajibikaji.'],
 'Visitors may access publicly available resources for personal and lawful use, subject to applicable copyright requirements and license conditions.': ['Les '
                                                                                                                                                        'visiteurs '
                                                                                                                                                        'peuvent '
                                                                                                                                                        'accéder '
                                                                                                                                                        'aux '
                                                                                                                                                        'ressources '
                                                                                                                                                        'publiques '
                                                                                                                                                        'pour '
                                                                                                                                                        'un '
                                                                                                                                                        'usage '
                                                                                                                                                        'personnel '
                                                                                                                                                        'et '
                                                                                                                                                        'légal, '
                                                                                                                                                        'sous '
                                                                                                                                                        'réserve '
                                                                                                                                                        'des '
                                                                                                                                                        'exigences '
                                                                                                                                                        'de '
                                                                                                                                                        'droit '
                                                                                                                                                        'd’auteur '
                                                                                                                                                        'et '
                                                                                                                                                        'des '
                                                                                                                                                        'conditions '
                                                                                                                                                        'de '
                                                                                                                                                        'licence '
                                                                                                                                                        'applicables.',
                                                                                                                                                        'Wageni '
                                                                                                                                                        'wanaweza '
                                                                                                                                                        'kufikia '
                                                                                                                                                        'nyenzo '
                                                                                                                                                        'zinazopatikana '
                                                                                                                                                        'kwa '
                                                                                                                                                        'umma '
                                                                                                                                                        'kwa '
                                                                                                                                                        'matumizi '
                                                                                                                                                        'binafsi '
                                                                                                                                                        'na '
                                                                                                                                                        'halali, '
                                                                                                                                                        'kwa '
                                                                                                                                                        'kuzingatia '
                                                                                                                                                        'matakwa '
                                                                                                                                                        'ya '
                                                                                                                                                        'hakimiliki '
                                                                                                                                                        'na '
                                                                                                                                                        'masharti '
                                                                                                                                                        'ya '
                                                                                                                                                        'leseni '
                                                                                                                                                        'yanayotumika.'],
 'Visitors may communicate with our church through online forms, email and other available services.': ['Les visiteurs peuvent communiquer avec '
                                                                                                        'notre église par les formulaires en ligne, '
                                                                                                        'le courrier électronique et d’autres '
                                                                                                        'services disponibles.',
                                                                                                        'Wageni wanaweza kuwasiliana na kanisa letu '
                                                                                                        'kupitia fomu za mtandaoni, barua pepe na '
                                                                                                        'huduma nyingine zinazopatikana.'],
 'Visitors should confirm important information with our church team when necessary.': ['Les visiteurs doivent confirmer les informations '
                                                                                        'importantes auprès de notre équipe lorsque nécessaire.',
                                                                                        'Wageni wanapaswa kuthibitisha taarifa muhimu na timu ya '
                                                                                        'kanisa letu inapohitajika.'],
 'Volunteer': ['Bénévolat', 'Kujitolea'],
 'Volunteer Opportunities': ['Possibilités de bénévolat', 'Nafasi za Kujitolea'],
 'Volunteer inquiries submitted through our website are expressions of interest and do not guarantee placement in a volunteer position.': ['Les '
                                                                                                                                           'demandes '
                                                                                                                                           'de '
                                                                                                                                           'bénévolat '
                                                                                                                                           'transmises '
                                                                                                                                           'via '
                                                                                                                                           'notre '
                                                                                                                                           'site '
                                                                                                                                           'expriment '
                                                                                                                                           'un '
                                                                                                                                           'intérêt '
                                                                                                                                           'et ne '
                                                                                                                                           'garantissent '
                                                                                                                                           'pas '
                                                                                                                                           'l’attribution '
                                                                                                                                           'd’un '
                                                                                                                                           'poste de '
                                                                                                                                           'bénévole.',
                                                                                                                                           'Maulizo '
                                                                                                                                           'kuhusu '
                                                                                                                                           'kujitolea '
                                                                                                                                           'yanayowasilishwa '
                                                                                                                                           'kupitia '
                                                                                                                                           'tovuti '
                                                                                                                                           'yetu ni '
                                                                                                                                           'ishara '
                                                                                                                                           'ya nia '
                                                                                                                                           'na '
                                                                                                                                           'hayahakikishi '
                                                                                                                                           'kupatikana '
                                                                                                                                           'kwa '
                                                                                                                                           'nafasi '
                                                                                                                                           'ya '
                                                                                                                                           'kujitolea.'],
 'Volunteering': ['Bénévolat', 'Kujitolea'],
 'Watch Live': ['Regarder en direct', 'Tazama Mubashara'],
 'Watch Online': ['Regarder en ligne', 'Tazama Mtandaoni'],
 'We Appreciate You': ['Nous vous apprécions', 'Tunakuthamini'],
 'We aim to handle personal information responsibly and limit unnecessary access and disclosure.': ['Nous cherchons à traiter les données '
                                                                                                    'personnelles de manière responsable et à '
                                                                                                    'limiter les accès et divulgations inutiles.',
                                                                                                    'Tunalenga kushughulikia taarifa binafsi kwa '
                                                                                                    'uwajibikaji na kupunguza ufikiaji na ufichuaji '
                                                                                                    'usio wa lazima.'],
 'We aim to maintain an accessible and functional website.': ['Nous cherchons à maintenir un site accessible et fonctionnel.',
                                                              'Tunalenga kudumisha tovuti inayofikika na inayofanya kazi.'],
 'We aim to provide accurate and helpful church information.': ['Nous cherchons à fournir des informations exactes et utiles sur l’église.',
                                                                'Tunalenga kutoa taarifa sahihi na zenye manufaa kuhusu kanisa.'],
 'We appreciate your interest in Body of Christ Church and look forward to connecting with you.': ['Nous apprécions votre intérêt pour Body of '
                                                                                                   'Christ Church et nous réjouissons d’échanger '
                                                                                                   'avec vous.',
                                                                                                   'Tunathamini nia yako kuhusu Body of Christ '
                                                                                                   'Church na tunatarajia kuwasiliana nawe.'],
 'We are sorry, but the page you are looking for may have been moved, renamed, removed or is temporarily unavailable.': ['Nous sommes désolés, mais '
                                                                                                                         'la page recherchée a '
                                                                                                                         'peut-être été déplacée, '
                                                                                                                         'renommée, supprimée ou est '
                                                                                                                         'temporairement '
                                                                                                                         'indisponible.',
                                                                                                                         'Samahani, huenda ukurasa '
                                                                                                                         'unaoutafuta umehamishwa, '
                                                                                                                         'umebadilishwa jina, '
                                                                                                                         'umeondolewa au haupatikani '
                                                                                                                         'kwa muda.'],
 'We encourage visitors to avoid submitting confidential information through ordinary website forms or unencrypted communications.': ['Nous '
                                                                                                                                      'encourageons '
                                                                                                                                      'les visiteurs '
                                                                                                                                      'à éviter de '
                                                                                                                                      'transmettre '
                                                                                                                                      'des '
                                                                                                                                      'informations '
                                                                                                                                      'confidentielles '
                                                                                                                                      'via des '
                                                                                                                                      'formulaires '
                                                                                                                                      'ordinaires ou '
                                                                                                                                      'des '
                                                                                                                                      'communications '
                                                                                                                                      'non '
                                                                                                                                      'chiffrées.',
                                                                                                                                      'Tunawahimiza '
                                                                                                                                      'wageni '
                                                                                                                                      'kuepuka '
                                                                                                                                      'kuwasilisha '
                                                                                                                                      'taarifa za '
                                                                                                                                      'siri kupitia '
                                                                                                                                      'fomu za '
                                                                                                                                      'kawaida za '
                                                                                                                                      'tovuti au '
                                                                                                                                      'mawasiliano '
                                                                                                                                      'yasiyosimbwa '
                                                                                                                                      'kwa njia '
                                                                                                                                      'fiche.'],
 'We encourage visitors to review the applicable privacy policies before providing personal information to external websites.': ['Nous encourageons '
                                                                                                                                 'les visiteurs à '
                                                                                                                                 'consulter les '
                                                                                                                                 'politiques de '
                                                                                                                                 'confidentialité '
                                                                                                                                 'applicables avant '
                                                                                                                                 'de fournir des '
                                                                                                                                 'données '
                                                                                                                                 'personnelles à des '
                                                                                                                                 'sites externes.',
                                                                                                                                 'Tunawahimiza '
                                                                                                                                 'wageni kusoma sera '
                                                                                                                                 'husika za faragha '
                                                                                                                                 'kabla ya kutoa '
                                                                                                                                 'taarifa binafsi '
                                                                                                                                 'kwenye tovuti za '
                                                                                                                                 'nje.'],
 'We encourage visitors to review this policy periodically.': ['Nous encourageons les visiteurs à consulter régulièrement cette politique.',
                                                               'Tunawahimiza wageni kusoma sera hii mara kwa mara.'],
 'We may need to verify your identity before responding to certain requests.': ['Nous pouvons avoir besoin de vérifier votre identité avant de '
                                                                                'répondre à certaines demandes.',
                                                                                'Huenda tukahitaji kuthibitisha utambulisho wako kabla ya kujibu '
                                                                                'baadhi ya maombi.'],
 'We recognize the importance of respecting the privacy of individuals and families, particularly children.': ['Nous reconnaissons l’importance de '
                                                                                                               'respecter la vie privée des '
                                                                                                               'personnes et des familles, '
                                                                                                               'particulièrement des enfants.',
                                                                                                               'Tunatambua umuhimu wa kuheshimu '
                                                                                                               'faragha ya watu binafsi na familia, '
                                                                                                               'hasa watoto.'],
 'We welcome individuals who wish to request prayer, spiritual encouragement or pastoral support.': ['Nous accueillons les personnes souhaitant '
                                                                                                     'demander une prière, un encouragement '
                                                                                                     'spirituel ou un accompagnement pastoral.',
                                                                                                     'Tunawakaribisha wanaotaka kuombewa, kutiwa '
                                                                                                     'moyo kiroho au kupata msaada wa kichungaji.'],
 'Website Availability': ['Disponibilité du site', 'Upatikanaji wa Tovuti'],
 'Website Purpose': ['Objet du site', 'Madhumuni ya Tovuti'],
 'Website content is provided primarily for informational, educational and spiritual purposes.': ['Le contenu du site est fourni principalement à '
                                                                                                  'des fins d’information, d’éducation et '
                                                                                                  'd’encouragement spirituel.',
                                                                                                  'Maudhui ya tovuti hutolewa hasa kwa madhumuni ya '
                                                                                                  'taarifa, elimu na ya kiroho.'],
 'Website features may include:': ['Les fonctionnalités du site peuvent inclure :', 'Vipengele vya tovuti vinaweza kujumuisha:'],
 'Website functionality.': ['Le fonctionnement du site.', 'Utendaji wa tovuti.'],
 'Website graphics and design elements.': ['Graphismes et éléments de conception du site.', 'Michoro na vipengele vya muundo wa tovuti.'],
 'Website hosting providers and third-party services may automatically process technical information, including:': ['Les hébergeurs du site et les '
                                                                                                                    'services tiers peuvent traiter '
                                                                                                                    'automatiquement des '
                                                                                                                    'informations techniques, '
                                                                                                                    'notamment :',
                                                                                                                    'Watoa huduma za upangishaji wa '
                                                                                                                    'tovuti na huduma za wahusika '
                                                                                                                    'wengine wanaweza kuchakata '
                                                                                                                    'taarifa za kiufundi '
                                                                                                                    'kiotomatiki, zikiwemo:'],
 'Website language': ['Langue du site web', 'Lugha ya tovuti'],
 'Website materials may belong to Body of Christ Church or their respective copyright owners.': ['Les contenus du site peuvent appartenir à Body of '
                                                                                                 'Christ Church ou à leurs titulaires respectifs de '
                                                                                                 'droits d’auteur.',
                                                                                                 'Maudhui ya tovuti yanaweza kumilikiwa na Body of '
                                                                                                 'Christ Church au wenye hakimiliki husika.'],
 'Website requests and referring pages.': ['Requêtes adressées au site et pages de provenance.', 'Maombi kwa tovuti na kurasa zilizokuelekeza hapa.'],
 'Welcome to the Body of Christ Church website. We respect the privacy and dignity of our members, visitors, donors and community.': ['Bienvenue sur '
                                                                                                                                      'le site de '
                                                                                                                                      'Body of '
                                                                                                                                      'Christ '
                                                                                                                                      'Church. Nous '
                                                                                                                                      'respectons la '
                                                                                                                                      'vie privée et '
                                                                                                                                      'la dignité de '
                                                                                                                                      'nos membres, '
                                                                                                                                      'visiteurs, '
                                                                                                                                      'donateurs et '
                                                                                                                                      'de notre '
                                                                                                                                      'communauté.',
                                                                                                                                      'Karibu kwenye '
                                                                                                                                      'tovuti ya '
                                                                                                                                      'Body of '
                                                                                                                                      'Christ '
                                                                                                                                      'Church. '
                                                                                                                                      'Tunaheshimu '
                                                                                                                                      'faragha na '
                                                                                                                                      'utu wa '
                                                                                                                                      'washiriki, '
                                                                                                                                      'wageni, '
                                                                                                                                      'watoaji na '
                                                                                                                                      'jamii yetu.'],
 'Welcome to the official website of Body of Christ Church.': ['Bienvenue sur le site officiel de Body of Christ Church.',
                                                               'Karibu kwenye tovuti rasmi ya Body of Christ Church.'],
 'When changes are published, the updated policy and its revision date will be displayed on this page.': ['Lorsque des modifications sont publiées, '
                                                                                                          'la politique mise à jour et sa date de '
                                                                                                          'révision seront affichées sur cette page.',
                                                                                                          'Mabadiliko yakichapishwa, sera '
                                                                                                          'iliyosasishwa na tarehe ya marekebisho '
                                                                                                          'yake zitaonyeshwa kwenye ukurasa huu.'],
 'When making a donation, you may be asked to provide information required to complete the transaction.': ['Lors d’un don, il peut vous être demandé '
                                                                                                           'de fournir les informations nécessaires '
                                                                                                           'à la transaction.',
                                                                                                           'Unapotoa mchango, unaweza kuombwa kutoa '
                                                                                                           'taarifa zinazohitajika kukamilisha '
                                                                                                           'muamala.'],
 'When reporting an issue, include the page address and a brief description of the problem. Do not include sensitive personal information.': ['Lorsque '
                                                                                                                                              'vous '
                                                                                                                                              'signalez '
                                                                                                                                              'un '
                                                                                                                                              'problème, '
                                                                                                                                              'indiquez '
                                                                                                                                              'l’adresse '
                                                                                                                                              'de la '
                                                                                                                                              'page '
                                                                                                                                              'et '
                                                                                                                                              'une '
                                                                                                                                              'brève '
                                                                                                                                              'description '
                                                                                                                                              'du '
                                                                                                                                              'problème. '
                                                                                                                                              'N’incluez '
                                                                                                                                              'pas '
                                                                                                                                              'de '
                                                                                                                                              'données '
                                                                                                                                              'personnelles '
                                                                                                                                              'sensibles.',
                                                                                                                                              'Unaporipoti '
                                                                                                                                              'tatizo, '
                                                                                                                                              'jumuisha '
                                                                                                                                              'anwani '
                                                                                                                                              'ya '
                                                                                                                                              'ukurasa '
                                                                                                                                              'na '
                                                                                                                                              'maelezo '
                                                                                                                                              'mafupi '
                                                                                                                                              'ya '
                                                                                                                                              'tatizo. '
                                                                                                                                              'Usijumuishe '
                                                                                                                                              'taarifa '
                                                                                                                                              'binafsi '
                                                                                                                                              'nyeti.'],
 'When you complete a form, contact our church or use our online services, you may provide information such as:': ['Lorsque vous remplissez un '
                                                                                                                   'formulaire, contactez notre '
                                                                                                                   'église ou utilisez nos services '
                                                                                                                   'en ligne, vous pouvez fournir '
                                                                                                                   'notamment :',
                                                                                                                   'Unapojaza fomu, kuwasiliana na '
                                                                                                                   'kanisa letu au kutumia huduma '
                                                                                                                   'zetu za mtandaoni, unaweza kutoa '
                                                                                                                   'taarifa kama vile:'],
 'Why Am I Seeing This Page?': ['Pourquoi cette page s’affiche-t-elle ?', 'Kwa Nini Ninaona Ukurasa Huu?'],
 'Worship schedules and upcoming events.': ['Horaires des cultes et événements à venir.', 'Ratiba za ibada na matukio yajayo.'],
 'Written articles and publications.': ['Articles écrits et publications.', 'Makala zilizoandikwa na machapisho.'],
 'You are responsible for the information you choose to submit.': ['Vous êtes responsable des informations que vous choisissez de transmettre.',
                                                                   'Unawajibika kwa taarifa unazochagua kuwasilisha.'],
 'You can manage or restrict cookies through your web browser settings.': ['Vous pouvez gérer ou limiter les cookies dans les paramètres de votre '
                                                                           'navigateur.',
                                                                           'Unaweza kusimamia au kuzuia vidakuzi kupitia mipangilio ya kivinjari '
                                                                           'chako.'],
 'You may contact Body of Christ Church regarding personal information you have provided through our website.': ['Vous pouvez contacter Body of '
                                                                                                                 'Christ Church au sujet des données '
                                                                                                                 'personnelles que vous avez '
                                                                                                                 'fournies sur notre site.',
                                                                                                                 'Unaweza kuwasiliana na Body of '
                                                                                                                 'Christ Church kuhusu taarifa '
                                                                                                                 'binafsi ulizotoa kupitia tovuti '
                                                                                                                 'yetu.'],
 'YouTube Terms of Service': ['Conditions d’utilisation de YouTube', 'Masharti ya Huduma ya YouTube'],
 'YouTube livestreams.': ['Les diffusions en direct sur YouTube.', 'Matangazo ya moja kwa moja kwenye YouTube.'],
 'YouTube may receive information about your device, browser and interaction with videos.': ['YouTube peut recevoir des informations sur votre '
                                                                                             'appareil, votre navigateur et votre interaction avec '
                                                                                             'les vidéos.',
                                                                                             'YouTube inaweza kupokea taarifa kuhusu kifaa chako, '
                                                                                             'kivinjari chako na jinsi unavyotumia video.'],
 'Your Privacy Choices': ['Vos choix en matière de confidentialité', 'Chaguo Zako za Faragha'],
 'Your privacy matters to us. Learn how Body of Christ Church handles personal information collected through our website and online services.': ['Votre '
                                                                                                                                                 'vie '
                                                                                                                                                 'privée '
                                                                                                                                                 'compte '
                                                                                                                                                 'pour '
                                                                                                                                                 'nous. '
                                                                                                                                                 'Découvrez '
                                                                                                                                                 'comment '
                                                                                                                                                 'Body '
                                                                                                                                                 'of '
                                                                                                                                                 'Christ '
                                                                                                                                                 'Church '
                                                                                                                                                 'traite '
                                                                                                                                                 'les '
                                                                                                                                                 'données '
                                                                                                                                                 'personnelles '
                                                                                                                                                 'recueillies '
                                                                                                                                                 'par '
                                                                                                                                                 'son '
                                                                                                                                                 'site '
                                                                                                                                                 'et '
                                                                                                                                                 'ses '
                                                                                                                                                 'services '
                                                                                                                                                 'en '
                                                                                                                                                 'ligne.',
                                                                                                                                                 'Faragha '
                                                                                                                                                 'yako '
                                                                                                                                                 'ni '
                                                                                                                                                 'muhimu '
                                                                                                                                                 'kwetu. '
                                                                                                                                                 'Fahamu '
                                                                                                                                                 'jinsi '
                                                                                                                                                 'Body '
                                                                                                                                                 'of '
                                                                                                                                                 'Christ '
                                                                                                                                                 'Church '
                                                                                                                                                 'inavyoshughulikia '
                                                                                                                                                 'taarifa '
                                                                                                                                                 'binafsi '
                                                                                                                                                 'zinazokusanywa '
                                                                                                                                                 'kupitia '
                                                                                                                                                 'tovuti '
                                                                                                                                                 'na '
                                                                                                                                                 'huduma '
                                                                                                                                                 'zake '
                                                                                                                                                 'za '
                                                                                                                                                 'mtandaoni.'],
 'Zeffy Privacy Policy': ['Politique de confidentialité de Zeffy', 'Sera ya Faragha ya Zeffy'],
 'Zeffy provides our online donation and fundraising functionality.': ['Zeffy fournit nos fonctionnalités de dons et de collecte de fonds en ligne.',
                                                                       'Zeffy hutoa huduma zetu za michango na ukusanyaji wa fedha mtandaoni.'],
 '“Thy word is a lamp unto my feet, and a light unto my path.”': ['« Ta parole est une lampe à mes pieds et une lumière sur mon sentier. »',
                                                                  '“Neno lako ni taa ya miguu yangu na nuru ya njia yangu.”']}
MESSAGES = {'open_navigation': ['Open navigation', 'Ouvrir la navigation', 'Fungua menyu'], 'close_navigation': ['Close navigation', 'Fermer la navigation', 'Funga menyu'], 'back_to_top': ['Back to top', 'Retour en haut', 'Rudi juu'], 'pause': ['Pause', 'Pause', 'Sitisha'], 'play': ['Play', 'Lecture', 'Endelea'], 'next': ['Next', 'Suivant', 'Ifuatayo']}
FORM_MESSAGES = {'contact_loading': ['Sending Message...', 'Envoi du message...', 'Ujumbe unatumwa...'], 'contact_success': ['Thank you! Your message has been sent successfully.', 'Merci ! Votre message a bien été envoyé.', 'Asante! Ujumbe wako umetumwa kwa mafanikio.']}
JS_ORIGINAL_HASH = {'contact': '0ebe22edf372fab2b495ce1a37c58d9eb9b0a1961db7746da2464103dd810a89', 'navigation': '57a020819ad13fbc9e9221919b1ffaf16e95b52150e76204cadbd735dee929a4', 'script': '6ed7c457c2089746070d78ccdf5e3097c870582f30588132b6c85f8d224931ee', 'hero': '814365f4168636c9d94bb15fb3ef66d45709c874f5b664aae91d6b5795b19ca6'}
JS_UPDATES = {'contact': '/* =========================================\n'
            '   BODY OF CHRIST CHURCH\n'
            '   Contact Form\n'
            '   ========================================= */\n'
            '\n'
            '"use strict";\n'
            '\n'
            'document.addEventListener("DOMContentLoaded", () => {\n'
            '\n'
            '    initializeChurchForm({\n'
            '\n'
            '        formId: "church-contact-form",\n'
            '\n'
            '        buttonId: "submit-button",\n'
            '\n'
            '        statusId: "form-status",\n'
            '\n'
            '        loadingKey: "forms.contact_loading",\n'
            '        successKey: "forms.contact_success",\n'
            '\n'
            '        loadingText: "Sending Message...",\n'
            '\n'
            '        successText:\n'
            '            "Thank you! Your message has been sent successfully."\n'
            '\n'
            '    });\n'
            '\n'
            '});\n',
 'hero': '/* =========================================\n'
         '   BODY OF CHRIST CHURCH\n'
         '   Homepage Image Slideshow\n'
         '   ========================================= */\n'
         '\n'
         'document.addEventListener("DOMContentLoaded", () => {\n'
         '\n'
         '    const gallery = document.querySelector(".hero-images");\n'
         '\n'
         '    if (!gallery) return;\n'
         '\n'
         '    const hero = gallery.closest(\n'
         '        ".hero, .hero-section, .home-hero"\n'
         '    ) || gallery.closest("section");\n'
         '\n'
         '    if (!hero) return;\n'
         '\n'
         '    const slides = Array.from(gallery.children).filter(\n'
         '        element =>\n'
         '            element.matches("img") ||\n'
         '            element.querySelector("img")\n'
         '    );\n'
         '\n'
         '    if (!slides.length) return;\n'
         '\n'
         '    const interval = 5000;\n'
         '\n'
         '    let currentIndex = 0;\n'
         '    let timer = null;\n'
         '\n'
         '    hero.classList.add("hero-slideshow");\n'
         '\n'
         '    slides.forEach(slide => {\n'
         '        slide.classList.add("hero-slide");\n'
         '    });\n'
         '\n'
         '    function showSlide(index) {\n'
         '\n'
         '        currentIndex = (\n'
         '            index + slides.length\n'
         '        ) % slides.length;\n'
         '\n'
         '        slides.forEach((slide, position) => {\n'
         '\n'
         '            const active = position === currentIndex;\n'
         '\n'
         '            slide.classList.toggle("is-active", active);\n'
         '\n'
         '            slide.setAttribute(\n'
         '                "aria-hidden",\n'
         '                String(!active)\n'
         '            );\n'
         '        });\n'
         '    }\n'
         '\n'
         '    function nextSlide() {\n'
         '        showSlide(currentIndex + 1);\n'
         '    }\n'
         '\n'
         '    function stopSlideshow() {\n'
         '        clearInterval(timer);\n'
         '        timer = null;\n'
         '    }\n'
         '\n'
         '    function startSlideshow() {\n'
         '        stopSlideshow();\n'
         '\n'
         '        if (slides.length > 1) {\n'
         '            timer = setInterval(nextSlide, interval);\n'
         '        }\n'
         '    }\n'
         '\n'
         '    showSlide(0);\n'
         '\n'
         '    if (slides.length < 2) return;\n'
         '\n'
         '    // Create slideshow controls.\n'
         '\n'
         '    function setPauseLabel(playing) {\n'
         '        const key = playing ? "shared_ui.pause" : "shared_ui.play";\n'
         '        const fallback = playing ? "Pause" : "Play";\n'
         '        pauseButton.dataset.i18n = key;\n'
         '        pauseButton.textContent = window.churchI18n?.t(key, fallback) ?? fallback;\n'
         '    }\n'
         '\n'
         '    const controls = document.createElement("div");\n'
         '    controls.className = "slideshow-controls";\n'
         '\n'
         '    const pauseButton = document.createElement("button");\n'
         '    pauseButton.type = "button";\n'
         '    setPauseLabel(true);\n'
         '\n'
         '    const nextButton = document.createElement("button");\n'
         '    nextButton.type = "button";\n'
         '    nextButton.textContent = "Next";\n'
         '    nextButton.dataset.i18n = "shared_ui.next";\n'
         '\n'
         '    controls.append(pauseButton, nextButton);\n'
         '    hero.appendChild(controls);\n'
         '\n'
         '    pauseButton.addEventListener("click", () => {\n'
         '\n'
         '        if (timer !== null) {\n'
         '            stopSlideshow();\n'
         '            setPauseLabel(false);\n'
         '        } else {\n'
         '            startSlideshow();\n'
         '            setPauseLabel(true);\n'
         '        }\n'
         '    });\n'
         '\n'
         '    nextButton.addEventListener("click", nextSlide);\n'
         '\n'
         '    const reducedMotion = window.matchMedia(\n'
         '        "(prefers-reduced-motion: reduce)"\n'
         '    );\n'
         '\n'
         '    if (!reducedMotion.matches) {\n'
         '        startSlideshow();\n'
         '    } else {\n'
         '        setPauseLabel(false);\n'
         '    }\n'
         '\n'
         '});\n',
 'navigation': '/* =========================================\n'
               '   BODY OF CHRIST CHURCH\n'
               '   Shared Navigation\n'
               '   ========================================= */\n'
               '\n'
               'document.addEventListener("DOMContentLoaded", () => {\n'
               '\n'
               '    const header = document.querySelector(".site-header");\n'
               '    const navigation = document.querySelector(".main-navigation");\n'
               '\n'
               '    if (!header || !navigation) return;\n'
               '\n'
               '    const dropdowns = navigation.querySelectorAll(".nav-dropdown");\n'
               '\n'
               '    let menuToggle = header.querySelector(\n'
               '        ".menu-toggle, .mobile-menu-toggle, .nav-toggle"\n'
               '    );\n'
               '\n'
               '    navigation.id = navigation.id || "main-navigation";\n'
               '\n'
               '    if (!menuToggle) {\n'
               '        menuToggle = document.createElement("button");\n'
               '        menuToggle.type = "button";\n'
               '        menuToggle.className = "menu-toggle";\n'
               '\n'
               '        navigation.before(menuToggle);\n'
               '    }\n'
               '\n'
               '    menuToggle.setAttribute("aria-controls", navigation.id);\n'
               '\n'
               '\n'
               '    /* Dropdown controls */\n'
               '\n'
               '    function setDropdown(dropdown, open) {\n'
               '\n'
               '        dropdown.classList.toggle("is-open", open);\n'
               '\n'
               '        const button = dropdown.querySelector(".nav-dropdown-toggle");\n'
               '\n'
               '        button.setAttribute("aria-expanded", String(open));\n'
               '    }\n'
               '\n'
               '    function closeDropdowns(except = null) {\n'
               '\n'
               '        dropdowns.forEach(dropdown => {\n'
               '\n'
               '            if (dropdown !== except) {\n'
               '                setDropdown(dropdown, false);\n'
               '            }\n'
               '\n'
               '        });\n'
               '    }\n'
               '\n'
               '    dropdowns.forEach(dropdown => {\n'
               '\n'
               '        const button = dropdown.querySelector(".nav-dropdown-toggle");\n'
               '\n'
               '        setDropdown(dropdown, false);\n'
               '\n'
               '        button.addEventListener("click", () => {\n'
               '\n'
               '            const open = dropdown.classList.contains("is-open");\n'
               '\n'
               '            closeDropdowns(dropdown);\n'
               '            setDropdown(dropdown, !open);\n'
               '\n'
               '        });\n'
               '\n'
               '    });\n'
               '\n'
               '\n'
               '    /* Mobile menu */\n'
               '\n'
               '    function updateMenuLabel(open) {\n'
               '        const key = open ? "shared_ui.close_navigation" : "shared_ui.open_navigation";\n'
               '        const fallback = open ? "Close navigation" : "Open navigation";\n'
               '        menuToggle.setAttribute("aria-label", window.churchI18n?.t(key, fallback) ?? fallback);\n'
               '    }\n'
               '\n'
               '    document.addEventListener("church-language-changed", () => {\n'
               '        updateMenuLabel(navigation.classList.contains("is-open"));\n'
               '    });\n'
               '\n'
               '    function setMenu(open) {\n'
               '\n'
               '        navigation.classList.toggle("is-open", open);\n'
               '\n'
               '        menuToggle.setAttribute("aria-expanded", String(open));\n'
               '\n'
               '        updateMenuLabel(open);\n'
               '\n'
               '        menuToggle.textContent = open ? "✕" : "☰";\n'
               '\n'
               '        if (!open) {\n'
               '            closeDropdowns();\n'
               '        }\n'
               '    }\n'
               '\n'
               '    setMenu(false);\n'
               '\n'
               '    menuToggle.addEventListener("click", () => {\n'
               '\n'
               '        setMenu(!navigation.classList.contains("is-open"));\n'
               '\n'
               '    });\n'
               '\n'
               '\n'
               '    /* Close after selecting a link */\n'
               '\n'
               '    const links = navigation.querySelectorAll("a");\n'
               '\n'
               '    links.forEach(link => {\n'
               '\n'
               '        link.addEventListener("click", () => {\n'
               '            setMenu(false);\n'
               '        });\n'
               '\n'
               '    });\n'
               '\n'
               '\n'
               '    /* Outside click */\n'
               '\n'
               '    document.addEventListener("click", event => {\n'
               '\n'
               '        if (!header.contains(event.target)) {\n'
               '            setMenu(false);\n'
               '        } else if (!event.target.closest(".nav-dropdown")) {\n'
               '            closeDropdowns();\n'
               '        }\n'
               '\n'
               '    });\n'
               '\n'
               '\n'
               '    /* Keyboard accessibility */\n'
               '\n'
               '    document.addEventListener("keydown", event => {\n'
               '\n'
               '        if (event.key !== "Escape") return;\n'
               '\n'
               '        const openDropdown = navigation.querySelector(\n'
               '            ".nav-dropdown.is-open"\n'
               '        );\n'
               '\n'
               '        if (openDropdown) {\n'
               '\n'
               '            setDropdown(openDropdown, false);\n'
               '\n'
               '            openDropdown.querySelector(\n'
               '                ".nav-dropdown-toggle"\n'
               '            ).focus();\n'
               '\n'
               '        } else if (navigation.classList.contains("is-open")) {\n'
               '\n'
               '            setMenu(false);\n'
               '            menuToggle.focus();\n'
               '\n'
               '        }\n'
               '\n'
               '    });\n'
               '\n'
               '\n'
               '    /* Highlight current page */\n'
               '\n'
               '    function normalizePath(path) {\n'
               '        return path.replace(/\\/index\\.html$/, "/");\n'
               '    }\n'
               '\n'
               '    const currentPath = normalizePath(window.location.pathname);\n'
               '\n'
               '    links.forEach(link => {\n'
               '\n'
               '        const destination = new URL(link.href, window.location.href);\n'
               '\n'
               '        const isCurrent = (\n'
               '            destination.origin === window.location.origin &&\n'
               '            normalizePath(destination.pathname) === currentPath &&\n'
               '            !destination.hash\n'
               '        );\n'
               '\n'
               '        if (isCurrent) {\n'
               '\n'
               '            link.setAttribute("aria-current", "page");\n'
               '\n'
               '            const dropdown = link.closest(".nav-dropdown");\n'
               '\n'
               '            if (dropdown) {\n'
               '                dropdown.classList.add("has-current-page");\n'
               '            }\n'
               '\n'
               '        } else {\n'
               '\n'
               '            link.removeAttribute("aria-current");\n'
               '\n'
               '        }\n'
               '\n'
               '    });\n'
               '\n'
               '\n'
               '    /* Reset when switching screen sizes */\n'
               '\n'
               '    let previousMobile = (\n'
               '        window.getComputedStyle(menuToggle).display !== "none"\n'
               '    );\n'
               '\n'
               '    window.addEventListener("resize", () => {\n'
               '\n'
               '        const mobile = (\n'
               '            window.getComputedStyle(menuToggle).display !== "none"\n'
               '        );\n'
               '\n'
               '        if (mobile !== previousMobile) {\n'
               '\n'
               '            setMenu(false);\n'
               '            previousMobile = mobile;\n'
               '\n'
               '        }\n'
               '\n'
               '    });\n'
               '\n'
               '    document.documentElement.classList.add("navigation-ready");\n'
               '\n'
               '});\n',
 'script': '/* =========================================\n'
           '   BODY OF CHRIST CHURCH\n'
           '   Shared Website Functionality\n'
           '   ========================================= */\n'
           '\n'
           '"use strict";\n'
           '\n'
           'document.addEventListener("DOMContentLoaded", () => {\n'
           '\n'
           '    initializeBackToTop();\n'
           '    initializeExternalLinks();\n'
           '    initializeCopyright();\n'
           '\n'
           '});\n'
           '\n'
           '\n'
           '/* =========================================\n'
           '   1. BACK TO TOP BUTTON\n'
           '   ========================================= */\n'
           '\n'
           'function initializeBackToTop() {\n'
           '\n'
           '    if (document.querySelector(\n'
           '        ".site-back-to-top, .back-to-top, #back-to-top"\n'
           '    )) return;\n'
           '\n'
           '    const button = document.createElement("button");\n'
           '\n'
           '    button.type = "button";\n'
           '    button.className = "site-back-to-top";\n'
           '    button.textContent = "↑";\n'
           '    button.hidden = true;\n'
           '\n'
           '    button.setAttribute(\n'
           '        "aria-label",\n'
           '        "Back to top"\n'
           '    );\n'
           '\n'
           '    button.dataset.i18nAriaLabel = "shared_ui.back_to_top";\n'
           '    document.body.appendChild(button);\n'
           '\n'
           '    function updateVisibility() {\n'
           '\n'
           '        button.hidden = window.scrollY < 600;\n'
           '\n'
           '    }\n'
           '\n'
           '    window.addEventListener(\n'
           '        "scroll",\n'
           '        updateVisibility,\n'
           '        { passive: true }\n'
           '    );\n'
           '\n'
           '    button.addEventListener("click", () => {\n'
           '\n'
           '        const reducedMotion = window.matchMedia(\n'
           '            "(prefers-reduced-motion: reduce)"\n'
           '        ).matches;\n'
           '\n'
           '        const brand = document.querySelector(".church-brand");\n'
           '\n'
           '        if (brand) {\n'
           '            brand.focus({ preventScroll: true });\n'
           '        }\n'
           '\n'
           '        window.scrollTo({\n'
           '            top: 0,\n'
           '            behavior: reducedMotion ? "instant" : "smooth"\n'
           '        });\n'
           '\n'
           '    });\n'
           '\n'
           '    updateVisibility();\n'
           '\n'
           '}\n'
           '\n'
           '\n'
           '/* =========================================\n'
           '   2. EXTERNAL LINK SAFETY\n'
           '   ========================================= */\n'
           '\n'
           'function initializeExternalLinks() {\n'
           '\n'
           '    const links = document.querySelectorAll(\n'
           '        \'a[target="_blank"]\'\n'
           '    );\n'
           '\n'
           '    links.forEach(link => {\n'
           '\n'
           '        link.relList.add("noopener");\n'
           '\n'
           '    });\n'
           '\n'
           '}\n'
           '\n'
           '\n'
           '/* =========================================\n'
           '   3. AUTOMATIC COPYRIGHT YEAR\n'
           '   ========================================= */\n'
           '\n'
           'function initializeCopyright() {\n'
           '\n'
           '    const year = new Date().getFullYear();\n'
           '\n'
           '    document.querySelectorAll(\n'
           '        "[data-current-year]"\n'
           '    ).forEach(element => {\n'
           '\n'
           '        element.textContent = year;\n'
           '\n'
           '    });\n'
           '\n'
           '}\n'}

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
            catalogs[lang].setdefault('batch4_ui',{})[key] = value
        lookup[text] = 'batch4_ui.' + key
        return lookup[text]
    for key,values in MESSAGES.items():
        for lang,value in zip(LANGS,values):
            catalogs[lang].setdefault('shared_ui',{})[key]=value
    for key,values in FORM_MESSAGES.items():
        for lang,value in zip(LANGS,values):
            catalogs[lang].setdefault('forms',{})[key]=value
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
        path=root/name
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
