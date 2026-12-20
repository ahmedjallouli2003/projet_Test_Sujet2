import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const root=process.cwd(), tmp=path.join(root,'.smartorder-deck-build');
const runtime=path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies');
const sk=path.join(process.env.USERPROFILE,'.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.10127/skills/presentations');
process.env.RUNTIME_NODE_MODULES=path.join(runtime,'node/node_modules');
const mod=async f=>import(pathToFileURL(f).href);
const {Presentation,PresentationFile}=await mod(path.join(process.env.RUNTIME_NODE_MODULES,'@oai/artifact-tool/dist/artifact_tool.mjs'));
const {makeSpeakerNotesParagraphs,finalizePresentation}=await mod(path.join(sk,'container_tools/artifact_tool_utils.mjs'));
const {defineLayoutSlot,fillLayoutSlot}=await mod(path.join(sk,'container_tools/native_layout_slots.mjs'));
const deck=Presentation.create({slideSize:{width:1280,height:720}});
const ink='#102E37',muted='#38545D',teal='#007D73',paper='#F5F6F0',white='#FFFFFF',lime='#B9F4C6';
const fontPolicy={basis:'design',families:['Arial']};
const pos=(left,top,width,height)=>({left,top,width,height});
const style=(pt,color=ink,bold=false)=>({typeface:'Arial',fontSize:pt+'pt',color,bold,insets:0,verticalAlignment:'top'});
const layout=deck.layouts.add('Research results');
const master=deck.masters.add('Research master'); layout.setParentLayoutId(master.id);
const title=defineLayoutSlot(layout,{name:'Title',type:'title',index:0,position:pos(68,52,1144,65),style:style(32,ink,true)});
function txt(s,name,v,x,y,w,h,pt,color=ink,bold=false){const b=s.shapes.add({name,geometry:'textbox',position:pos(x,y,w,h),fill:'none',line:{fill:'none',width:0}});b.text=name==='Subtitle'?v.replace(/\.$/,''):v;b.text.style=style(pt,color,bold);return b}
function rect(s,x,y,w,h,fill){s.shapes.add({geometry:'rect',position:pos(x,y,w,h),fill,line:{fill:'none',width:0}})}
function body(v){const s=deck.slides.add({layoutId:layout.id});s.background.fill=paper;fillLayoutSlot(s,title,v);return s}
function notes(s,cues,sources){s.speakerNotes.text=makeSpeakerNotesParagraphs({cues,sources})}
function block(s,h,v,x,y,w){txt(s,'Panel heading',h,x,y,w,48,23,ink,true);rect(s,x,y+55,w,2,'#ACC7C3');txt(s,'Explanation',v,x,y+78,w,135,19,muted)}
function dataTable(s,rows,widths,x,y,rh){
 const w=widths.reduce((a,b)=>a+b);const t=s.tables.add({rows:rows.length,columns:widths.length,left:x,top:y,width:w,height:rh*rows.length,values:rows,columnWidths:widths});
 t.styleOptions={headerRow:false,bandedRows:false,firstColumn:false};t.borders.assign({fill:paper,width:1,style:'solid'});
 for(let i=0;i<rows.length;i++){t.rows[i].height=rh;for(let j=0;j<widths.length;j++){const c=t.getCell(i,j);c.fill=i===0?ink:i%2?'#E1EDE8':'#EFF3EE';c.text.style={...style(16,i===0?white:ink,i===0),alignment:j?'right':'left',verticalAlignment:'middle',insets:{left:12,right:12,top:8,bottom:8}};}}
}
const base='Smartorder/src/test/java/tn/enis/smartorder/';
const gold='#B9601C', amber='#FFDBAD', fog='#DDECE5', mint='#B9F4C6', line='#A8C8BD';
function form(s,geometry,name,x,y,w,h,fill,stroke='none',sw=0){
  const sh=s.shapes.add({name,geometry,position:pos(x,y,w,h),fill,line:{fill:stroke,width:sw}});return sh;
}
function mid(s,name,value,x,y,w,h,pt,fg=ink,bold=false){
  const shape=txt(s,name,value,x,y,w,h,pt,fg,bold);
  shape.text.style={...style(pt,fg,bold),alignment:'center',verticalAlignment:'middle'};return shape;
}
function arrow(s,x,y,w=48,fill=teal){form(s,'rightArrow','Sens de lecture',x,y,w,20,fill);}
function check(s,x,y,size,fill=teal){mid(s,'Vérification réussie','✓',x-size*.10,y-size*.18,size*1.2,size*1.15,Math.round(size*1.4)/2,fill,true);}
function cube(s,x,y,size,color){form(s,'cube','Unité en stock',x,y,size,size,color,ink,1.2);}
function receipt(s,x,y,w,h){
  rect(s,x+12,y+12,w,h,'#072229');rect(s,x,y,w,h,paper);
  for(let i=0;i<10;i++)form(s,'triangle','Découpe du ticket',x+i*w/10,y+h-1,w/10,15,paper).rotation=180;
  txt(s,'Commande','SmartOrder',x+24,y+22,w-48,43,21,ink,true);
  txt(s,'Quantité','3 unités à 19,99 TND',x+24,y+78,w-48,40,15,muted);
  rect(s,x+24,y+127,w-48,2,line);
  txt(s,'Montant','59,97 TND',x+24,y+144,w-48,60,31,ink,true);
  for(let i=0;i<34;i++)rect(s,x+24+i*6.3,y+228,1+(i*7%4),30,ink);
  form(s,'ellipse','Confirmation',x+w-58,y+h-72,96,96,mint,ink,4);
  check(s,x+w-36,y+h-47,52,teal);
}
function notesFr(s,cues,sources){notes(s,cues,sources)}
let s=deck.slides.add();s.background.fill=ink;
txt(s,'Projet','SmartOrder',66,92,660,52,24,mint,true);
txt(s,'Title','L’IA peut-elle écrire\ndes tests d’intégration\nfiables ?',63,195,770,250,43,white,true);
txt(s,'Subtitle','Comparaison avec des tests écrits à la main pour un service de commande Spring Boot',68,502,673,111,23,white);
receipt(s,856,210,287,304);
notesFr(s,['Présentation de la démarche expérimentale.','Une commande peut sembler correcte alors que le stock ou le montant débité est faux. La question est de savoir si les tests repèrent ces écarts.'],['Smartorder/docs/requirements.md','ai-engine/main.py',base+'generated/OrderServiceGeneratedIT.java']);
s=body('Comment juger des tests générés par IA ?');
txt(s,'Subtitle','Deux suites JUnit testent le même service de commande',68,128,1140,52,21,muted);
const flow=[
 {x:68,title:'Générer',desc:'Le modèle transforme les règles métier et le code Java en tests JUnit.'},
 {x:478,title:'Comparer',desc:'On introduit les mêmes défauts pour comparer les tests écrits à la main et ceux générés par IA.'},
 {x:882,title:'Réparer',desc:'Le moteur tente de corriger les erreurs introduites dans le code des tests.'}
];
for(const [i,k] of flow.entries()){
 const x=k.x;
 if(i===0){form(s,'roundRect','Code produit',x+52,224,187,119,ink);txt(s,'JUnit','@Test',x+75,251,145,55,25,mint,true);rect(s,x+77,307,103,4,white);}
 if(i===1){mid(s,'Origine','Manuel',x+1,224,112,48,14,ink,true);mid(s,'Origine','IA',x+1,298,112,48,14,teal,true);rect(s,x+122,246,55,3,line);rect(s,x+122,320,55,3,line);rect(s,x+174,246,3,76,line);arrow(s,x+176,275,39);form(s,'ellipse','Défaut injecté',x+220,250,64,64,amber);mid(s,'Défaut injecté','!',x+220,249,64,64,26,gold,true);}
 if(i===2){form(s,'roundRect','Test en défaut',x+5,249,78,70,amber);mid(s,'Erreur de test','!',x+5,245,78,70,28,gold,true);arrow(s,x+103,275,52);form(s,'roundRect','Test corrigé',x+177,249,80,70,fog);check(s,x+197,267,39);}
 txt(s,'Panel heading',k.title,x,398,336,61,26,ink,true);txt(s,'Explication',k.desc,x,473,325,140,19,muted);
}
notesFr(s,['Le dépôt contient trois éléments utiles pour lire le projet : Smartorder héberge le service et les deux suites Java, ai-engine orchestre les expériences et experiments conserve les résultats.'],['Smartorder/src/test/java/tn/enis/smartorder','ai-engine/main.py, mutation_evaluator.py et repair_experiment.py','experiments/']);
s=body('Que teste-t-on dans SmartOrder ?');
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
notesFr(s,['Les dépôts de produits et de commandes utilisent la base de test. La classe de base fournit à Spring les paramètres de connexion du conteneur PostgreSQL.'],[base+'support/IntegrationTestBase.java',base+'generated/OrderServiceGeneratedIT.java, champs injectés et clients simulés']);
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
notesFr(s,['La documentation formule REQ-10 autour d’une défaillance de persistance. Le test archivé déclenche une exception de notification après les écritures pour exercer le rollback transactionnel. Ce scénario laisse le cas spécifique d’une panne de persistance à vérifier séparément.'],['Smartorder/docs/requirements.md, REQ-01 à REQ-12','Smartorder/docs/interface-contracts.md','experiments/EXP-01/generated/OrderServiceGeneratedIT.java, testCreateOrderNotificationFailureRollback']);
s=body('Que doit vérifier le test d’une commande ?');
txt(s,'Subtitle','Exemple de la suite active : 3 unités à 19,99 TND dans un stock de 10',68,129,1140,52,20,muted);
txt(s,'Panel heading','Avant la commande',68,232,350,50,23,ink,true);
for(let i=0;i<10;i++)cube(s,70+(i%5)*57,305+Math.floor(i/5)*60,47,fog);
txt(s,'Stock initial','10 unités',68,462,315,60,30,ink,true);
arrow(s,415,347,70);
txt(s,'Panel heading','Après la commande',541,232,362,58,23,ink,true);
for(let i=0;i<7;i++)cube(s,542+(i%5)*57,305+Math.floor(i/5)*60,47,mint);
txt(s,'Stock final','7 unités',540,462,310,60,30,teal,true);
rect(s,862,230,2,325,line);
txt(s,'Montant','59,97 TND',909,260,306,65,30,teal,true);
txt(s,'Paiement','Un seul paiement',909,327,300,45,18,ink);
txt(s,'Confirmation','1 confirmation',909,416,302,58,23,ink,true);
txt(s,'État','La commande a un identifiant et le statut CONFIRMED.',909,473,297,120,17,muted);
notesFr(s,['Le test relit le produit dans PostgreSQL pour vérifier le stock. Mockito simule le paiement et la notification, et permet de vérifier le nombre d’appels.'],[base+'generated/OrderServiceGeneratedIT.java, successfulOrderCreation',base+'support/IntegrationTestBase.java','Smartorder/docs/interface-contracts.md']);
s=body('Que se passe-t-il si la commande échoue ?');
txt(s,'Subtitle','Deux tests générés vérifient à quel moment le service doit interrompre la commande',68,132,1145,56,19,muted);
dataTable(s,[['Ce que le test vérifie','Stock insuffisant','Paiement refusé'],['Situation de départ','5 unités demandées, 2 en stock','2 unités à 10 TND, 5 en stock'],['Appel au paiement','Aucun appel','1 demande de 20 TND'],['Stock après le refus','2 unités','5 unités'],['Commandes enregistrées','0','0'],['Confirmations envoyées','0','0']],[324,414,404],68,212,58);
txt(s,'Enseignement','Le test relit le stock en base et vérifie que le client de notification n’a reçu aucun appel.',68,600,1130,75,19,teal,true);
notesFr(s,['La quantité disponible détermine si le paiement peut être tenté. Quand le paiement est refusé, la suite attend une exception et contrôle que le stock conserve sa valeur initiale.'],[base+'generated/OrderServiceGeneratedIT.java, insufficientStock et rejectedPayment','Smartorder/docs/requirements.md, REQ-04, REQ-05, REQ-09 et REQ-12']);
s=body('Comment le moteur produit les tests');
const stages=[{x:65,h:'Analyser le projet',cap:'Code Java, 12 exigences métier et contrats d’interface.'},{x:474,h:'Générer les tests',cap:'Le modèle rédige des tests JUnit. Le moteur valide les fichiers.'},{x:884,h:'Exécuter la suite',cap:'Maven lance les tests. Le moteur vérifie les résultats et analyse les échecs.'}];
for(const [i,g] of stages.entries()){
 const x=g.x;
 if(i===0){for(let j=2;j>=0;j--){form(s,'rect','Document source',x+71+j*15,186-j*13,135,130,j===0?white:fog,teal,2);}
 for(let j=0;j<4;j++)rect(s,x+96,213+18*j,84-(j%2)*19,4,teal);}
 if(i===1){form(s,'roundRect','Fichier de tests',x+47,174,202,139,ink);rect(s,x+47,203,202,2,teal);
 txt(s,'Annotation JUnit','@Test',x+63,218,165,45,21,mint,true);rect(s,x+64,270,130,4,'#8DAEAD');}
 if(i===2){form(s,'roundRect','Résultat de test',x+63,171,177,128,white,teal,3);
 check(s,x+121,203,62,teal);rect(s,x+142,300,17,17,teal);rect(s,x+110,318,81,5,teal);}
 if(i<2)arrow(s,x+321,235,61);
 txt(s,'Panel heading',g.h,x,390,351,56,22,ink,true);txt(s,'Étape du processus',g.cap,x,466,323,130,19,muted);
}
notesFr(s,['L’analyseur Python prépare le contexte transmis au modèle. L’interface Streamlit permet de lancer les opérations et de consulter les expériences. EXP-01 utilise le modèle gpt-oss-120b hébergé par Groq.'],['ai-engine/analyzer.py, generator.py, validator.py, executor.py et repair_loop.py','ai-engine/dashboard.py','experiments/EXP-01/generation_metadata.json']);
s=body('De la réponse du modèle au test Java');
txt(s,'Subtitle','Pydantic vérifie la structure du JSON avant que Maven exécute les tests',68,128,1140,55,20,muted);
form(s,'roundRect','Extrait JSON',69,234,435,318,ink);
txt(s,'Libellé du schéma','Réponse JSON',98,261,369,46,21,mint,true);
txt(s,'Champs du modèle','{',99,326,80,40,19,white);
txt(s,'Champ scénarios','"scenarios": [ … ],',130,372,300,39,20,white,true);
txt(s,'Champ fichiers','"files": [ … ]',130,426,300,39,20,white,true);
txt(s,'Fin du schéma','}',99,480,80,45,19,white);
arrow(s,533,383,68);
const gates=[['Scénarios','Exigences associées et justification des simulations.'],['Fichiers Java','Nom, paquet, classe de base et méthodes de test.'],['Exécution','Après relecture, Failsafe enregistre les résultats et JaCoCo mesure la couverture.']];
for(const [i,g] of gates.entries()){const y=232+i*125;txt(s,'Panel heading',g[0],639,y,559,48,21,ink,true);txt(s,'Contrôle',g[1],640,y+49,551,73,17.5,muted);}
notesFr(s,['Le modèle gpt-oss-120b est hébergé par Groq. Le validateur refuse aussi les doublons et les fichiers existants. Dans le tableau de bord, la relecture du Java précède le bouton « Validate and Execute Tests ».','Le rapport de génération conserve le modèle, la durée et les jetons consommés. Les expériences archivent aussi le code et les journaux nécessaires pour relire un résultat.'],['ai-engine/generator.py et validator.py','ai-engine/executor.py et evaluator.py','Smartorder/pom.xml','ai-engine/dashboard.py, Test Execution']); 
s=body('EXP-01 : exécution et qualité du code');
txt(s,'Subtitle','Un fichier Java généré en 9,27 s contient 20 assertions et 7 vérifications d’appels',68,126,1135,59,20,muted);
const groups=[{x:68,n:8,total:8,h:'Tests réussis',more:'La suite passe en 18,1 s. L’exécution Maven complète dure 31,1 s.'},{x:680,n:8,total:12,h:'Critères de qualité satisfaits',more:'Les quatre écarts concernent les annotations Mockito, la relecture de la commande et la comparaison des montants.'}];
for(const g of groups){
 txt(s,'Panel heading',g.h,g.x,222,529,55,21,ink,true);
 for(let i=0;i<g.total;i++){const x=g.x+i*38;form(s,'ellipse','Critère '+(i+1),x,304,29,29,i<g.n?teal:paper,i<g.n?'none':gold,i<g.n?0:2);}
 txt(s,'Fraction',g.n+' / '+g.total,g.x,366,490,93,45,ink,true);
 txt(s,'Interprétation',g.more,g.x,478,500,130,18,muted);
}
notesFr(s,['Les huit scénarios archivés comprennent les quantités nulle et négative, vérifiées séparément. La suite écrite à la main comporte sept méthodes et teste une quantité négative.','La grille de douze contrôles recherche des motifs dans le texte du code. Deux contrôles concernent les annotations Mockito. Les deux autres écarts concernent la relecture de commande par ID et l’usage de BigDecimal.compareTo. Le score de 66,67 % décrit cette grille.'],['experiments/EXP-01/generation_metadata.json','experiments/EXP-01/evaluation.json et quality_evaluation.json','ai-engine/quality_evaluator.py','experiments/EXP-01/generated_tests.json','Smartorder/src/test/java/tn/enis/smartorder/manual/OrderServiceManualIT.java']);
s=body('Les résultats varient entre les générations');
txt(s,'Subtitle','Le tableau de bord conserve dix sessions. Sept disposent d’un rapport d’évaluation.',68,128,1150,65,19,muted);
const sessions=[{n:3,x:68,c:teal,h:'réussites',v:'Les huit tests passent dans chacune de ces trois sessions.'},{n:4,x:407,c:'#BB612E',h:'échecs',v:'Deux sessions passent 4 tests sur 8. Une en passe 0 sur 8 et une autre ne lance aucun test.'},{n:3,x:858,c:'#61777C',h:'sans évaluation',v:'Aucun résultat d’exécution archivé pour ces trois sessions.'}];
for(const g of sessions){
 for(let j=0;j<g.n;j++)form(s,'roundRect','Une session de travail',g.x+j*111,245,100,87,g.c);
 txt(s,'Panel heading',g.n+'  '+g.h,g.x,383,g.n*111-5,70,22,ink,true);
 txt(s,'Détail',g.v,g.x,464,g.n*111-15,168,18,muted);
}
notesFr(s,['Ce comptage porte sur les sessions sauvegardées dans dashboard_runs. Il décrit les archives, avec d’éventuelles reprises de travail, et ne permet pas d’estimer la probabilité de réussite du modèle.','Les répétitions de l’expérience de stabilité, présentées ensuite, rejouent une suite fixe.'],['experiments/dashboard_runs/, dix dossiers de session et sept fichiers evaluation.json']);
s=body('Les deux suites réussissent leurs 20 exécutions');
txt(s,'Subtitle','Chaque point représente une exécution complète de la suite sur la même version de SmartOrder.',68,132,1145,75,19,muted);
for(const [i,lab] of ['Tests écrits à la main','Tests générés par IA'].entries()){
 const y=274+i*115;
 txt(s,'Suite',lab,68,y,312,48,20,ink,true);
 for(let j=0;j<20;j++)form(s,'ellipse','Exécution réussie '+(j+1),400+j*35,y+2,23,23,i?teal:ink);
 txt(s,'Total','20/20',1112,y-5,110,55,22,ink,true);
}
rect(s,68,487,1144,2,line);
txt(s,'Essais manuels','7 tests écrits à la main',68,526,540,51,21,ink,true);
txt(s,'Résultat manuel','140 tests réussis. Durée médiane : 27,0 s.',68,583,530,88,17,muted);
txt(s,'Essais IA','8 tests par suite générée',670,526,542,51,21,teal,true);
txt(s,'Résultat IA','160 tests réussis. Durée médiane : 26,4 s.',670,583,540,88,17,muted);
notesFr(s,['Aucun test intermittent n’a été observé. L’écart entre les durées médianes est trop faible pour tirer une conclusion sur la vitesse des deux suites.'],['experiments/stability_runs/20261209_221524_297635/stability_summary.csv']);
s=body('Quelles lignes de code les tests exécutent-ils ?');
txt(s,'Subtitle','JaCoCo mesure la couverture des huit tests générés lors de l’expérience EXP-01',68,130,1140,74,19,muted);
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
notesFr(s,['Chaque pourcentage divise les lignes exécutées par le nombre de lignes exécutables du périmètre indiqué. Les deux classes sont incluses dans le total de l’application.','Le rapport JaCoCo compte 53 lignes couvertes et 91 manquées dans l’application. OrderService compte 23 lignes couvertes et 5 manquées.'],['experiments/EXP-01/evaluation.json, coverage.LINE','experiments/EXP-01/jacoco/jacoco.csv, OrderService et OrderController','experiments/EXP-01/failsafe-reports/tn.enis.smartorder.generated.OrderServiceGeneratedIT.txt']);
s=body('Comment vérifier qu’un test détecte une régression ?');
txt(s,'Subtitle','L’expérience de mutation modifie un comportement à la fois dans le code de production',68,130,1143,62,19,muted);
const mut=[['Vérifier le point de départ','Les deux suites passent sur le code d’origine.'],['Introduire le défaut','Par exemple, le service envoie deux confirmations pour une seule commande.'],['Comparer les résultats','Exécuter les deux suites sur la même modification et relever les échecs.'],['Rétablir le code','Restaurer le code puis vérifier à nouveau le point de départ en fin de campagne.']];
for(const [i,m] of mut.entries()){const x=68+i*290;
 form(s,'ellipse','Étape du protocole',x+75,240,72,72,teal);mid(s,'Étape',String(i+1),x+75,240,72,72,23,white,true);
 if(i<3)arrow(s,x+180,267,80);
 txt(s,'Panel heading',m[0],x,366,253,85,21,ink,true);
 txt(s,'Protocole',m[1],x,476,252,140,16.5,muted);
}
notesFr(s,['L’évaluateur classe un mutant comme détecté lorsqu’il observe un échec de test sans erreur d’exécution. Un test qui s’exécute avec une erreur demande un examen manuel. Le script d’injection restaure le fichier source entre les cas.'],['ai-engine/faults.json, F01 à F08','ai-engine/fault_injector.py et mutation_evaluator.py, execute_suite et main','experiments/mutation_runs/20261209_212433_255025/']);
s=body('Les deux suites détectent les sept mêmes défauts');
txt(s,'Subtitle','Huit défauts ont été introduits séparément dans le service de commande.',68,128,1140,56,19,muted);
const faults=['Stock inchangé','Paiement d’un montant incorrect','Refus de paiement ignoré','Commande non enregistrée','Notification envoyée deux fois','Paiement avant le contrôle du stock','Diminution incorrecte du stock','Absence de protection transactionnelle'];
txt(s,'Panel heading','Défaut introduit',68,208,650,42,17,ink,true);
mid(s,'Panel heading','Suite de référence',752,199,219,53,16,ink,true);
mid(s,'Panel heading','Tests IA',984,199,186,53,16,ink,true);
for(let i=0;i<faults.length;i++){
 const y=259+i*47;
 if(i===1)rect(s,66,y-4,1147,45,'#FBE6D0');
 txt(s,'Défaut',faults[i],78,y,700,44,16,ink);
 for(const xx of [859,1074]){
  if(i===1)mid(s,'Diagnostic à vérifier','?',xx-15,y-3,30,37,20,gold,true);
  else check(s,xx-14,y+4,26,teal);
 }
}
txt(s,'Lecture de la matrice','Le montant incorrect provoque des erreurs d’exécution. Le diagnostic reste à confirmer.',68,655,1142,50,16,muted);
notesFr(s,['Une coche indique que la suite détecte le défaut pour la raison attendue. Le point d’interrogation correspond à la classification REVIEW_REQUIRED.','Deux essais ultérieurs ont confirmé la détection des défauts de stock F01 et F07, initialement classés comme essais invalides.'],['experiments/mutation_runs/20261209_212433_255025/mutation_results.csv, F01 à F08','experiments/mutation_runs/20261209_214307_130040/mutation_results.csv, F01','experiments/mutation_runs/20261210_014516_670279/mutation_results.csv, F07']);
s=body('Qui intervient lorsqu’un test échoue ?');
txt(s,'Subtitle','Le moteur classe le problème à partir du message de validation ou du journal Maven',68,128,1140,60,19,muted);
form(s,'roundRect','Point de décision',72,310,228,102,ink);mid(s,'Diagnostic','Diagnostic',80,326,211,68,23,white,true);
rect(s,300,357,91,3,teal);rect(s,389,248,3,223,teal);arrow(s,390,239,62);arrow(s,390,460,62);
txt(s,'Panel heading','Correction automatique',478,205,670,56,24,teal,true);
txt(s,'Chemin automatique','Format invalide ou erreur de compilation dans le test généré. Le modèle propose un correctif, puis Maven rejoue le test.',479,271,706,112,18.5,ink);
txt(s,'Panel heading','Examen humain',478,425,673,56,24,gold,true);
txt(s,'Chemin manuel','Assertion en échec ou incident d’infrastructure. Le moteur consigne le diagnostic et interrompt la réparation.',479,491,706,107,18.5,ink);
txt(s,'Intégrité','Avant chaque nouvel essai, le moteur vérifie les méthodes, les assertions et l’absence de tests désactivés.',68,628,1131,69,16,muted);
notesFr(s,['La boucle conserve les diagnostics, les propositions et les résultats par tentative. Elle rejette notamment une correction qui supprime une méthode ou réduit le nombre d’assertions. Un nombre identique d’assertions ne garantit toutefois pas la même force de vérification.'],['ai-engine/error_analyzer.py','ai-engine/repair_agent.py et repair_loop.py, verify_repair_integrity','ai-engine/config.py, MAX_REPAIR_ATTEMPTS']);
s=body('Le moteur corrige cinq tests dès le premier essai');
txt(s,'Subtitle','Cette expérience introduit des erreurs dans le code des tests eux-mêmes.',68,132,1145,54,19,muted);
const vals=[5.8,5.4,4.7,5.2,4.7];
txt(s,'Panel heading','Durée de correction par erreur (secondes)',68,209,750,48,20,ink,true);
const chart=s.charts.add('bar',{position:pos(65,269,730,323),categories:['Classe de base','Méthode','Import Java','Accesseur','Constante'],series:[{name:'Durée (s)',values:vals,fill:teal}],barOptions:{direction:'column',grouping:'clustered',gapWidth:68},hasLegend:false,chartFill:paper,plotAreaFill:paper,xAxis:{textStyle:{typeface:'Arial',fontSize:'12pt',fill:ink}},yAxis:{min:0,max:7,majorUnit:2,textStyle:{typeface:'Arial',fontSize:'11pt',fill:muted},majorGridlines:{fill:line,width:1}},dataLabels:{showValue:false}});
rect(s,836,222,2,393,line);
txt(s,'Panel heading','Le sixième cas',889,251,315,49,24,ink,true);
form(s,'ellipse','Examen humain',892,325,62,62,amber);
mid(s,'À examiner','?',892,322,62,64,30,gold,true);
txt(s,'Interprétation','Une assertion attendait un résultat métier incorrect. Le moteur a demandé une vérification humaine.',889,410,309,172,19,muted);
txt(s,'Contrôle','Le moteur conserve les noms des tests et vérifie que le nombre d’assertions ne diminue pas.',68,640,1135,63,15,muted);
notesFr(s,['Les cinq corrections concernent la classe de base, une méthode du service, un import, un accesseur et une constante d’énumération. Les durées sont arrondies au dixième de seconde.','L’examen humain du sixième cas correspond au comportement attendu du moteur.'],['experiments/repair_runs/repair_benchmark.csv, R01 à R06','ai-engine/repair_loop.py, verify_repair_integrity']);
s=body('Où les deux suites détectent-elles les régressions ?');
txt(s,'Subtitle','Les deux suites repèrent des erreurs à plusieurs étapes d’une même commande.',68,131,1145,55,19,muted);
const examples=[['Paiement','Refus ignoré'],['Stock','Mauvaise quantité déduite'],['Enregistrement','Commande absente'],['Confirmation','Notification en double']];
for(let i=0;i<examples.length;i++){const x=67+i*291;
 if(i<3)arrow(s,x+215,302,65);
 const a=x+56, y=272;
 if(i===0){form(s,'roundRect','Carte de paiement',a,y,130,86,teal);rect(s,a,y+18,130,14,ink);rect(s,a+18,y+54,31,10,mint);}
 if(i===1){cube(s,a+20,y+2,84,mint);}
 if(i===2){form(s,'can','Base de commandes',a+17,y-5,90,99,fog,teal,3);}
 if(i===3){form(s,'rect','Enveloppe de confirmation',a,y+10,127,76,fog,teal,3);const flap=form(s,'triangle','Rabat de l’enveloppe',a+1,y+10,125,41,teal);flap.rotation=180;}
 mid(s,'Panel heading',examples[i][0],x,397,246,51,20,ink,true);
 mid(s,'Exemple de défaut',examples[i][1],x-3,456,255,67,16,muted);
}
rect(s,68,556,1144,2,line);
txt(s,'Portée','L’étude porte sur un seul service et huit défauts choisis. Le cas du montant payé reste à examiner.',68,588,1135,83,20,ink,true);
notesFr(s,['La stabilité sur plusieurs exécutions et la détection de fautes répondent à deux questions distinctes. Ces résultats décrivent SmartOrder et les erreurs choisies pour cette expérience.'],['Smartorder/docs/requirements.md','experiments/stability_runs/20261209_221524_297635/stability_summary.csv','experiments/mutation_runs/20261209_212433_255025/mutation_results.csv et essais complémentaires F01 et F07']);
s=deck.slides.add();s.background.fill=ink;
txt(s,'Title','Place à la démonstration',65,56,1150,90,42,white,true);
const overview=await fs.readFile(path.join(tmp,'smartorder-overview.png'));
s.images.add({blob:overview.buffer.slice(overview.byteOffset,overview.byteOffset+overview.byteLength),contentType:'image/png',name:'Capture du tableau de bord SmartOrder',alt:'Vue Overview du tableau de bord Streamlit avec les résultats EXP-01',position:pos(65,182,796,443),fit:'contain'});
const walk=[['01','Choisir la commande','Ouvrir le scénario réussi.'],['02','Lire le test Java','Repérer les vérifications du stock et du paiement.'],['03','Voir la couverture','Consulter le rapport JaCoCo de la suite EXP-01.']];
for(const [i,r] of walk.entries()){const y=194+i*152;txt(s,'Étape',r[0],901,y,52,44,15,mint,true);txt(s,'Panel heading',r[1],901,y+37,323,58,20,white,true);txt(s,'Action',r[2],901,y+86,305,67,15.5,'#D8E7E1');}
notesFr(s,['La capture provient du tableau de bord local SmartOrder. Le taux de réparation affiché dans l’interface porte sur les cas réparables.','Dans « AI Test Generation », ouvrir la génération archivée EXP-01. Choisir le scénario de commande réussie dans « Test Scenarios », puis retrouver la méthode correspondante sous « Generated Java Code ».','Dans « Code Coverage », sélectionner « Original EXP-01 » et commenter les résultats de couverture. Utiliser « Overview » pour afficher les huit tests réussis de la référence.','Pour une exécution en direct, générer une nouvelle suite, relire le Java dans « Test Execution », puis utiliser « Validate and Execute Tests » avec Docker disponible. Le résultat d’une nouvelle génération peut différer du résultat archivé.'],['ai-engine/dashboard.py, AI Test Generation, Code Coverage, Overview et Test Execution','ai-engine/dashboard_utils.py, BASELINE_DIR et load_baseline']);
await fs.mkdir(tmp,{recursive:true});
const out=path.join(root,'presentations'), candidate=path.join(tmp,'edition-visuelle-fr.pptx');
await(await PresentationFile.exportPptx(deck)).save(candidate);
for(const [i,slide] of deck.slides.items.entries()){
 const png=await deck.export({slide,format:'png',scale:0.8});
 await fs.writeFile(path.join(tmp,'edition-visuelle-'+(i+1)+'.png'),new Uint8Array(await png.arrayBuffer()));
}
const final=path.join(out,'SmartOrder - Soutenance visuelle.pptx');
await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:final,pythonExecutable:path.join(runtime,'python/python.exe'),integrityValidatorPath:path.join(sk,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(sk,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--require-native-table-slide','6'],requiredNativeTableOwnerSlides:[6],requiredNativeChartOwnerSlides:[16],materializeLiteralChartWorkbooks:true,chartSources:{'ppt/slides/charts/chart1.xml':'SmartOrder, experiments/repair_runs/repair_benchmark.csv, R01 à R05. Durées en secondes, arrondies au dixième.'},fontPolicy,verifyArtifactToolImport:true,receiptPath:path.join(tmp,'edition-visuelle-finale.json')});console.log(final);







