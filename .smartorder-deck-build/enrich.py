from pathlib import Path
folder = Path('.smartorder-deck-build')
s = (folder/'build-fr.mjs').read_text(encoding='utf-8-sig')
def insert(before, code):
    global s
    assert s.count(before)==1
    s=s.replace(before,code+'\n'+before)
insert("s=body('Que doit vérifier", """s=body('Que teste-t-on dans SmartOrder ?');
txt(s,'Subtitle','JUnit appelle le service de commande dans une application Spring Boot démarrée pour le test',68,131,1145,61,19,muted);
form(s,'roundRect','Test JUnit',69,302,235,107,ink);
mid(s,'Appelant','Test JUnit',76,313,221,82,24,white,true);
arrow(s,321,348,76);
form(s,'roundRect','Service réel',419,302,234,107,fog,teal,2);
mid(s,'Service','OrderService',426,314,220,81,23,ink,true);
rect(s,653,355,91,3,teal); rect(s,741,250,3,211,teal);
for(const y of [242,452])arrow(s,741,y,53);
txt(s,'Panel heading','PostgreSQL 16',824,213,356,49,22,ink,true);
txt(s,'Base de données','Testcontainers démarre la base où le service enregistre les commandes et met à jour le stock.',824,271,358,141,17,muted);
txt(s,'Panel heading','Paiement et notification',824,420,371,52,21,ink,true);
txt(s,'Clients simulés','Mockito simule les deux clients. Le test peut compter leurs appels et choisir la réponse au paiement.',824,486,370,127,17,muted);
notesFr(s,['Les dépôts de produits et de commandes utilisent la base de test. La classe de base fournit à Spring les paramètres de connexion du conteneur PostgreSQL.'],[base+'support/IntegrationTestBase.java',base+'generated/OrderServiceGeneratedIT.java, champs injectés et clients simulés']);""")
insert("s=body('Comment le moteur", """s=body('Que se passe-t-il si la commande échoue ?');
txt(s,'Subtitle','Deux tests générés vérifient à quel moment le service doit interrompre la commande',68,132,1145,56,19,muted);
dataTable(s,[['Ce que le test vérifie','Stock insuffisant','Paiement refusé'],['Situation de départ','5 unités demandées, 2 en stock','2 unités à 10 TND, 5 en stock'],['Appel au paiement','Aucun appel','1 demande de 20 TND'],['Stock après le refus','2 unités','5 unités'],['Commandes enregistrées','0','0'],['Confirmations envoyées','0','0']],[324,414,404],68,212,58);
txt(s,'Enseignement','Le test relit le stock en base et vérifie que le client de notification n’a reçu aucun appel.',68,600,1130,75,19,teal,true);
notesFr(s,['La quantité disponible détermine si le paiement peut être tenté. Quand le paiement est refusé, la suite attend une exception et contrôle que le stock conserve sa valeur initiale.'],[base+'generated/OrderServiceGeneratedIT.java, insufficientStock et rejectedPayment','Smartorder/docs/requirements.md, REQ-04, REQ-05, REQ-09 et REQ-12']);""")
insert("s=body('Les deux suites détectent", """s=body('Quelles lignes de code les tests exécutent-ils ?');
txt(s,'Subtitle','Dans l’expérience EXP-01, les huit tests générés réussissent. JaCoCo mesure les lignes qu’ils exécutent.',68,130,1140,74,19,muted);
txt(s,'Panel heading','Couverture des lignes par périmètre',68,230,712,52,21,ink,true);
const coverRows=[['Application entière','53 / 144','36,8 %'],['OrderService','23 / 28','82,1 %'],['OrderController','0 / 16','0 %']];
for(const [i,row] of coverRows.entries()){
 const y=312+i*99;
 txt(s,'Périmètre',row[0],68,y,266,46,18,ink,true);
 rect(s,344,y+8,227,20,fog);
 const fraction=[53/144,23/28,0][i];
 if(fraction) rect(s,344,y+8,227*fraction,20,teal);
 txt(s,'Taux de couverture',row[2],596,y-1,120,49,18,teal,true);
 txt(s,'Lignes exécutées',row[1]+' lignes',345,y+34,232,33,13,muted);
}
rect(s,744,222,2,365,line);
txt(s,'Panel heading','Le point d’entrée compte',792,247,407,72,23,ink,true);
txt(s,'Explication','Les tests appellent directement le service. Ils exercent la logique de commande et les dépôts de données. Les routes HTTP du contrôleur restent à tester.',792,341,397,222,19,muted);
notesFr(s,['Chaque pourcentage divise les lignes exécutées par le nombre de lignes exécutables du périmètre indiqué. Les deux classes sont incluses dans le total de l’application.','Le rapport JaCoCo compte 53 lignes couvertes et 91 manquées dans l’application. OrderService compte 23 lignes couvertes et 5 manquées.'],['experiments/EXP-01/evaluation.json, coverage.LINE','experiments/EXP-01/jacoco/jacoco.csv, OrderService et OrderController','experiments/EXP-01/failsafe-reports/tn.enis.smartorder.generated.OrderServiceGeneratedIT.txt']);""")
s=s.replace('requiredNativeChartOwnerSlides:[6]','explicitTotalSlideCount:10,requiredNativeTableOwnerSlides:[4],requiredNativeChartOwnerSlides:[9]').replace("'visual-fr.pptx'","'dix-fr.pptx'").replace("'fr-'+","'dix-'+").replace("'visual-fr-validation.json'","'dix-validation.json'").replace("'SmartOrder - Tests d’intégration.pptx'","'SmartOrder - 10 diapositives.pptx'")
(folder/'build-dix.mjs').write_text(s,encoding='utf-8')

