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
notesFr(s,['Une commande peut sembler correcte alors que le stock ou le montant débité est faux. La question est de savoir si les tests repèrent ces écarts.'],['Smartorder/docs/requirements.md','ai-engine/main.py',base+'generated/OrderServiceGeneratedIT.java']);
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
s=body('Que doit vérifier le test d’une commande ?');
txt(s,'Subtitle','Le test commande 3 unités à 19,99 TND dans un stock de 10.',68,129,1140,52,20,muted);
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
s=body('Les deux suites réussissent leurs 20 exécutions');
txt(s,'Subtitle','Chaque point représente une exécution complète de la suite sur la même version de SmartOrder.',68,132,1145,75,19,muted);
for(const [i,lab] of ['Tests manuels','Tests générés par IA'].entries()){
 const y=274+i*115;
 txt(s,'Suite',lab,68,y,312,48,20,ink,true);
 for(let j=0;j<20;j++)form(s,'ellipse','Exécution réussie '+(j+1),400+j*35,y+2,23,23,i?teal:ink);
 txt(s,'Total','20/20',1112,y-5,110,55,22,ink,true);
}
rect(s,68,487,1144,2,line);
txt(s,'Essais manuels','7 tests par suite manuelle',68,526,540,51,21,ink,true);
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
s=body('Les deux suites détectent les mêmes sept défauts');
txt(s,'Subtitle','Huit défauts ont été introduits séparément dans le service de commande.',68,128,1140,56,19,muted);
const faults=['Stock inchangé','Paiement d’un montant incorrect','Refus de paiement ignoré','Commande non enregistrée','Notification envoyée deux fois','Paiement avant le contrôle du stock','Diminution incorrecte du stock','Absence de protection transactionnelle'];
txt(s,'Panel heading','Défaut introduit',68,208,650,42,17,ink,true);
mid(s,'Panel heading','Tests manuels',767,199,190,53,16,ink,true);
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
txt(s,'Lecture de la matrice','Le montant du paiement fait échouer les deux suites. La cause reste à vérifier.',68,655,1142,50,16,muted);
notesFr(s,['Une coche indique que la suite détecte le défaut pour la raison attendue. Le point d’interrogation correspond à la classification REVIEW_REQUIRED.','Deux essais ultérieurs ont confirmé la détection des défauts de stock F01 et F07, initialement classés comme essais invalides.'],['experiments/mutation_runs/20261209_212433_255025/mutation_results.csv, F01 à F08','experiments/mutation_runs/20261209_214307_130040/mutation_results.csv, F01','experiments/mutation_runs/20261210_014516_670279/mutation_results.csv, F07']);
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
s=body('Ce que montre l’expérience SmartOrder');
txt(s,'Subtitle','Les deux suites repèrent des erreurs à plusieurs étapes d’une même commande.',68,131,1145,55,19,muted);
const examples=[['Paiement','Refus ignoré'],['Stock','Mauvaise quantité déduite'],['Enregistrement','Commande absente'],['Confirmation','Notification en double']];
for(let i=0;i<examples.length;i++){const x=67+i*291;
 if(i<3)arrow(s,x+215,302,65);
 form(s,'ellipse','Étape vérifiée',x+72,266,99,99,fog);
 check(s,x+94,294,53);
 mid(s,'Panel heading',examples[i][0],x,397,246,51,20,ink,true);
 mid(s,'Exemple de défaut',examples[i][1],x-3,456,255,67,16,muted);
}
rect(s,68,556,1144,2,line);
txt(s,'Portée','L’étude porte sur un seul service et huit défauts choisis. Le cas du montant payé reste à examiner.',68,588,1135,83,20,ink,true);
notesFr(s,['La stabilité sur plusieurs exécutions et la détection de fautes répondent à deux questions distinctes. Ces résultats décrivent SmartOrder et les erreurs choisies pour cette expérience.'],['Smartorder/docs/requirements.md','experiments/stability_runs/20261209_221524_297635/stability_summary.csv','experiments/mutation_runs/20261209_212433_255025/mutation_results.csv et essais complémentaires F01 et F07']);
await fs.mkdir(tmp,{recursive:true});
const out=path.join(root,'presentations'), candidate=path.join(tmp,'dix-fr.pptx');
await(await PresentationFile.exportPptx(deck)).save(candidate);
for(const [i,slide] of deck.slides.items.entries()){
 const png=await deck.export({slide,format:'png',scale:0.8});
 await fs.writeFile(path.join(tmp,'dix-'+(i+1)+'.png'),new Uint8Array(await png.arrayBuffer()));
}
const final=path.join(out,'SmartOrder - 10 diapositives.pptx');
await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:final,pythonExecutable:path.join(runtime,'python/python.exe'),integrityValidatorPath:path.join(sk,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(sk,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--require-native-table-slide','4'],explicitTotalSlideCount:10,requiredNativeTableOwnerSlides:[4],requiredNativeChartOwnerSlides:[9],materializeLiteralChartWorkbooks:true,chartSources:{'ppt/slides/charts/chart1.xml':'SmartOrder, experiments/repair_runs/repair_benchmark.csv, R01 à R05. Durées en secondes, arrondies au dixième.'},fontPolicy,verifyArtifactToolImport:true,receiptPath:path.join(tmp,'dix-validation.json')});console.log(final);







