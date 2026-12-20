from pathlib import Path
f=Path('.smartorder-deck-build')
s=(f/'build-soutenance.mjs').read_text(encoding='utf-8-sig')
def change(marker, body):
    global s
    start=s.index(marker)
    end=s.index('notesFr(s,[',start)
    s=s[:start]+body.strip()+'\n'+s[end:]
def extra_notes(key, note):
    global s
    assert key in s
    s=s.replace(key,key+"'"+note+"',",1)
change("s=body('Comment juger", """
s=body('Comment juger des tests générés par IA ?');
txt(s,'Subtitle','Deux suites JUnit testent le même service de commande',68,128,1140,52,21,muted);
const flow=[
 {x:68,title:'Générer',desc:'Le modèle transforme les règles métier et le code Java en tests JUnit.'},
 {x:478,title:'Comparer',desc:'Les suites écrite à la main et générée par IA rencontrent les mêmes défauts.'},
 {x:882,title:'Réparer',desc:'Le moteur tente de corriger les erreurs introduites dans le code des tests.'}
];
for(const [i,k] of flow.entries()){
 const x=k.x;
 if(i===0){form(s,'roundRect','Code produit',x+52,224,187,119,ink);txt(s,'JUnit','@Test',x+75,251,145,55,25,mint,true);rect(s,x+77,307,103,4,white);}
 if(i===1){mid(s,'Origine','Manuel',x+1,224,112,48,14,ink,true);mid(s,'Origine','IA',x+1,298,112,48,14,teal,true);rect(s,x+122,246,55,3,line);rect(s,x+122,320,55,3,line);rect(s,x+174,246,3,76,line);arrow(s,x+176,275,39);form(s,'ellipse','Défaut injecté',x+220,250,64,64,amber);mid(s,'Défaut injecté','!',x+220,249,64,64,26,gold,true);}
 if(i===2){form(s,'roundRect','Test en défaut',x+5,249,78,70,amber);mid(s,'Erreur de test','!',x+5,245,78,70,28,gold,true);arrow(s,x+103,275,52);form(s,'roundRect','Test corrigé',x+177,249,80,70,fog);check(s,x+197,267,39);}
 txt(s,'Panel heading',k.title,x,398,336,61,26,ink,true);txt(s,'Explication',k.desc,x,473,325,140,19,muted);
}
""")
change("s=body('Douze exigences", """
s=body('Douze exigences encadrent la commande');
const decisions=[
 ['Commande acceptée','REQ-01 à 03, 08 et 11','Paiement exact, stock réduit, commande enregistrée et une seule confirmation.','Une commande peut épuiser le stock.'],
 ['Commande refusée','REQ-04 à 07, 09 et 12','Quantité invalide, produit absent, stock insuffisant ou paiement refusé.','Un refus ne déclenche aucune confirmation.'],
 ['Échec de persistance','REQ-10','Les écritures de la transaction doivent être annulées.','Le test exerce ce mécanisme avec une erreur de notification.']
];
for(const [i,r] of decisions.entries()){
 const y=171+i*165;
 form(s,'ellipse','Issue de commande',70,y+11,76,76,i===1?amber:fog);
 if(i===0)check(s,89,y+34,39);else mid(s,'Issue',i===1?'×':'↶',70,y+8,76,76,36,i===1?gold:teal,true);
 txt(s,'Panel heading',r[0],174,y+7,363,60,21,ink,true);txt(s,'Exigences',r[1],174,y+65,359,42,15,teal,true);
 txt(s,'Comportement',r[2],554,y+3,650,76,18.5,ink);
 txt(s,'Cas particulier',r[3],554,y+82,644,61,16,muted);
 if(i<2)rect(s,68,y+142,1140,1,line);
}
""")
change("s=body('Comment une réponse", """
s=body('De la réponse du modèle au test Java');
txt(s,'Subtitle','Pydantic vérifie la structure du JSON avant que Maven exécute les tests',68,128,1140,55,20,muted);
form(s,'roundRect','Extrait JSON',69,234,435,318,ink);
txt(s,'Libellé du schéma','Réponse JSON',98,261,369,46,21,mint,true);
txt(s,'Champs du modèle','{',99,326,80,40,19,white);
txt(s,'Champ scénarios','“scenarios”',130,372,300,39,20,white,true);
txt(s,'Champ fichiers','“files”',130,426,300,39,20,white,true);
txt(s,'Fin du schéma','}',99,480,80,45,19,white);
arrow(s,533,383,68);
const gates=[['Scénarios','Exigences associées et justification des simulations.'],['Fichiers Java','Nom, paquet, classe de base et méthodes de test.'],['Exécution','Après relecture, Failsafe enregistre les résultats et JaCoCo mesure la couverture.']];
for(const [i,g] of gates.entries()){const y=232+i*125;txt(s,'Panel heading',g[0],639,y,559,48,21,ink,true);txt(s,'Contrôle',g[1],640,y+49,551,73,17.5,muted);}
""")
change("s=body('EXP-01 réussit", """
s=body('EXP-01 : exécution et qualité du code');
txt(s,'Subtitle','Le modèle a produit un fichier Java en 9,27 secondes',68,126,1135,59,20,muted);
const groups=[{x:68,n:8,total:8,h:'Tests réussis',more:'La suite passe en 18,1 s. L’exécution Maven complète dure 31,1 s.'},{x:680,n:8,total:12,h:'Critères de qualité satisfaits',more:'Les quatre écarts concernent les annotations Mockito, la relecture de la commande et la comparaison des montants.'}];
for(const g of groups){
 txt(s,'Panel heading',g.h,g.x,222,529,55,21,ink,true);
 for(let i=0;i<g.total;i++){const x=g.x+i*38;form(s,'ellipse','Critère '+(i+1),x,304,29,29,i<g.n?teal:paper,i<g.n?'none':gold,i<g.n?0:2);}
 txt(s,'Fraction',g.n+' / '+g.total,g.x,366,490,93,45,ink,true);
 txt(s,'Interprétation',g.more,g.x,478,500,130,18,muted);
}
""")
change("s=body('Les résultats varient", """
s=body('Les résultats varient entre les générations');
txt(s,'Subtitle','Le tableau de bord conserve dix sessions. Sept disposent d’un rapport d’évaluation.',68,128,1150,65,19,muted);
const sessions=[{n:3,x:68,c:teal,h:'Réussite',v:'Les huit tests passent dans chacune de ces trois sessions.'},{n:4,x:407,c:'#BB612E',h:'Échec',v:'Deux sessions passent 4 tests sur 8. Une en passe 0 sur 8 et une autre ne lance aucun test.'},{n:3,x:858,c:'#61777C',h:'Sans évaluation',v:'Aucun résultat d’exécution archivé pour ces trois sessions.'}];
for(const g of sessions){
 for(let j=0;j<g.n;j++)form(s,'roundRect','Une session de travail',g.x+j*111,245,100,87,g.c);
 txt(s,'Panel heading',g.n+'  '+g.h,g.x,383,g.n*111-5,70,22,ink,true);
 txt(s,'Détail',g.v,g.x,464,g.n*111-15,168,18,muted);
}
""")
change("s=body('Quand le moteur", """
s=body('Qui intervient lorsqu’un test échoue ?');
txt(s,'Subtitle','Le moteur classe le problème à partir du message de validation ou du journal Maven',68,128,1140,60,19,muted);
form(s,'roundRect','Point de décision',72,310,228,102,ink);mid(s,'Diagnostic','Diagnostic',80,326,211,68,23,white,true);
rect(s,300,357,91,3,teal);rect(s,389,248,3,223,teal);arrow(s,390,239,62);arrow(s,390,460,62);
txt(s,'Panel heading','Correction automatique',478,205,670,56,24,teal,true);
txt(s,'Chemin automatique','Format invalide ou erreur de compilation dans le test généré. Le modèle propose un correctif, puis Maven rejoue le test.',479,271,706,112,18.5,ink);
txt(s,'Panel heading','Examen humain',478,425,673,56,24,gold,true);
txt(s,'Chemin manuel','Assertion en échec ou incident d’infrastructure. Le moteur consigne le diagnostic et interrompt la réparation.',479,491,706,107,18.5,ink);
txt(s,'Intégrité','Avant chaque nouvel essai, le moteur vérifie les méthodes, les assertions et l’absence de tests désactivés.',68,628,1131,69,16,muted);
""")
start=s.index("s=deck.slides.add();s.background.fill=ink;",s.index("s=body('Ce que montre"))
end=s.index("notesFr(s,[",start)
s=s[:start]+"""s=deck.slides.add();s.background.fill=ink;
txt(s,'Title','Place à la démonstration',65,56,1150,90,42,white,true);
const overview=await fs.readFile(path.join(tmp,'smartorder-overview.png'));
s.images.add({blob:overview.buffer.slice(overview.byteOffset,overview.byteOffset+overview.byteLength),contentType:'image/png',name:'Capture du tableau de bord SmartOrder',alt:'Vue Overview du tableau de bord Streamlit avec les résultats EXP-01',position:pos(65,182,796,443),fit:'contain'});
const walk=[['01','Choisir la commande','Ouvrir le scénario réussi.'],['02','Lire le test Java','Repérer les vérifications du stock et du paiement.'],['03','Voir la couverture','Consulter le rapport JaCoCo de la suite EXP-01.']];
for(const [i,r] of walk.entries()){const y=194+i*152;txt(s,'Étape',r[0],901,y,52,44,15,mint,true);txt(s,'Panel heading',r[1],901,y+37,323,58,20,white,true);txt(s,'Action',r[2],901,y+86,305,67,15.5,'#D8E7E1');}
"""+s[end:]
extra_notes("notesFr(s,[", "Présentation de la démarche expérimentale.")
s=s.replace("['Dans « AI Test Generation », ouvrir", "['La capture provient du tableau de bord local SmartOrder. Le taux de réparation affiché dans l’interface porte sur les cas réparables.','Dans « AI Test Generation », ouvrir")
s=s.replace("Le modèle a produit un fichier Java en 9,27 secondes","Le modèle a produit un fichier Java en 9,27 secondes, avec 20 assertions et 7 vérifications d’appels")
s=s.replace("Le validateur refuse aussi", "Le modèle gpt-oss-120b est hébergé par Groq. Le validateur refuse aussi")
s=s.replace("Ce que montre l’expérience SmartOrder","Où les deux suites détectent-elles les régressions ?")
start=s.index(" form(s,'ellipse','Étape vérifiée'")
end=s.index(" mid(s,'Panel heading',examples",start)
s=s[:start]+""" const a=x+56, y=272;
 if(i===0){form(s,'roundRect','Carte de paiement',a,y,130,86,teal);rect(s,a,y+18,130,14,ink);rect(s,a+18,y+54,31,10,mint);}
 if(i===1){cube(s,a+20,y+2,84,mint);}
 if(i===2){form(s,'can','Base de commandes',a+17,y-5,90,99,fog,teal,3);}
 if(i===3){form(s,'rect','Enveloppe de confirmation',a,y+10,127,76,fog,teal,3);const flap=form(s,'triangle','Rabat de l’enveloppe',a+1,y+10,125,41,teal);flap.rotation=180;}
"""+s[end:]
s=s.replace("'soutenance-fr.pptx'","'edition-visuelle-fr.pptx'").replace("'soutenance-'+","'edition-visuelle-'+").replace("SmartOrder - Démarche, résultats et démonstration.pptx","SmartOrder - Soutenance illustrée.pptx").replace("soutenance-validation.json","edition-visuelle-validation.json")
(f/'edition-visuelle.mjs').write_text(s,encoding='utf-8')

