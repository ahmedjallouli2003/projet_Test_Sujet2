from pathlib import Path
import re
folder=Path('.smartorder-deck-build')
s=(folder/'build-dix.mjs').read_text(encoding='utf-8-sig')
def before(marker,code):
    global s
    assert s.count(marker)==1,marker
    s=s.replace(marker,code+'\n'+marker)
s=s.replace('Le test commande 3 unités à 19,99 TND dans un stock de 10.', 'Exemple de la suite active : 3 unités à 19,99 TND dans un stock de 10')
s=s.replace('Tests manuels','Tests écrits à la main').replace("'7 tests par suite manuelle'","'7 tests écrits à la main'").replace("mid(s,'Panel heading','Tests écrits à la main',767,199,190,53,16","mid(s,'Panel heading','Suite de référence',752,199,219,53,16")
s=s.replace('les mêmes sept défauts','les sept mêmes défauts')
s=s.replace('Le montant du paiement fait échouer les deux suites. La cause reste à vérifier.','Le montant incorrect provoque des erreurs d’exécution. Le diagnostic reste à confirmer.')
before("s=body('Que teste-t-on", """s=body('Comment juger une suite de tests générée par IA ?');
txt(s,'Subtitle','Le projet compare des tests JUnit écrits à la main à ceux que le modèle produit pour le même service',68,129,1145,74,19,muted);
const components=[
 ['Génération','Le moteur Python fournit au modèle le code et les règles de commande, puis valide les fichiers Java reçus.'],
 ['Comparaison','Les deux suites passent sur la même application. Des défauts introduits un à un révèlent ce que chaque suite détecte.'],
 ['Réparation','Un second banc d’essai introduit des erreurs dans les tests générés et observe comment le moteur les traite.']
];
for(const [i,entry] of components.entries()){
 const x=68+391*i;
 txt(s,'Numéro de phase','0'+(i+1),x,237,110,67,39,teal,true);
 txt(s,'Panel heading',entry[0],x,333,372,55,24,ink,true);
 rect(s,x,401,340,2,line);txt(s,'Description',entry[1],x,431,335,176,18,muted);
}
notesFr(s,['Le dépôt contient trois éléments utiles pour lire le projet : Smartorder héberge le service et les deux suites Java, ai-engine orchestre les expériences et experiments conserve les résultats.'],['Smartorder/src/test/java/tn/enis/smartorder','ai-engine/main.py, mutation_evaluator.py et repair_experiment.py','experiments/']);""")
before("s=body('Que doit vérifier", """s=body('Douze exigences définissent une commande correcte');
txt(s,'Subtitle','Les cas de test suivent le cycle de la commande, y compris les refus et les limites de stock',68,128,1150,65,19,muted);
const req=[
 ['Commande acceptée','REQ-01 à 03, 08 et 11','Enregistrer une commande confirmée, débiter le montant exact et réduire le stock. Une commande qui épuise le stock doit réussir et déclencher une seule confirmation.'],
 ['Commande refusée','REQ-04 à 07, 09 et 12','Contrôler le produit, la quantité et le stock avant le paiement. En cas de refus de paiement, conserver le stock et ne créer ni commande ni confirmation.'],
 ['Annulation en base','REQ-10','Une erreur de persistance doit annuler les écritures. Le scénario de test associé provoque une erreur de notification pour observer le retour à l’état initial.']
];
for (const [i,r] of req.entries()){const y=219+i*144;
 txt(s,'Panel heading',r[0],68,y,380,50,22,ink,true);
 txt(s,'Exigences',r[1],68,y+53,366,37,14,teal,true);
 txt(s,'Comportement attendu',r[2],464,y,736,108,18,muted);
 if(i<2)rect(s,68,y+113,1140,1,line);
}
notesFr(s,['La documentation formule REQ-10 autour d’une défaillance de persistance. Le test archivé déclenche une exception de notification après les écritures pour exercer le rollback transactionnel. Ce scénario laisse le cas spécifique d’une panne de persistance à vérifier séparément.'],['Smartorder/docs/requirements.md, REQ-01 à REQ-12','Smartorder/docs/interface-contracts.md','experiments/EXP-01/generated/OrderServiceGeneratedIT.java, testCreateOrderNotificationFailureRollback']);""")
before("s=body('Les deux suites réussissent", """s=body('Comment une réponse du modèle devient un test Java');
txt(s,'Subtitle','Le modèle gpt-oss-120b, hébergé par Groq, reçoit le contexte du projet et renvoie du JSON',68,128,1144,72,19,muted);
const gates=[
 ['Scénarios et code','Chaque scénario cite ses exigences et justifie les dépendances simulées. La réponse contient aussi le code source Java.'],
 ['Validation des fichiers','Pydantic vérifie la structure. Le validateur contrôle le nom du fichier, le paquet Java, la classe de base et la présence de méthodes de test.'],
 ['Exécution et archivage','Après relecture du code, Maven lance la suite. Failsafe consigne les résultats et JaCoCo mesure la couverture.']
];
for(const [i,r] of gates.entries()){const y=231+i*135;
 form(s,'ellipse','Étape',70,y,56,56,teal);mid(s,'Indice',String(i+1),70,y,56,54,18,white,true);
 txt(s,'Panel heading',r[0],155,y+4,368,61,21,ink,true);
 txt(s,'Détail',r[1],548,y,648,105,17.5,muted);
 if(i<2)rect(s,96,y+61,4,67,line);
}
notesFr(s,['Le validateur refuse aussi les doublons et les fichiers existants. Dans le tableau de bord, la relecture du Java précède le bouton « Validate and Execute Tests ».','Le rapport de génération conserve le modèle, la durée et les jetons consommés. Les expériences archivent aussi le code et les journaux nécessaires pour relire un résultat.'],['ai-engine/generator.py et validator.py','ai-engine/executor.py et evaluator.py','Smartorder/pom.xml','ai-engine/dashboard.py, Test Execution']); 
s=body('EXP-01 : huit tests passent, quatre contrôles restent ouverts');
txt(s,'Subtitle','La suite générée tient dans un fichier Java. Sa génération a pris 9,27 secondes.',68,129,1146,62,19,muted);
txt(s,'Résultat des tests','8 / 8',68,232,475,110,62,teal,true);
txt(s,'Panel heading','tests réussis',68,349,485,54,24,ink,true);
txt(s,'Exécution','Maven termine en 31,1 s, dont 18,1 s pour la suite. Le rapport compte 20 assertions et 7 vérifications d’appels aux clients simulés.',68,417,501,174,18,muted);
rect(s,611,236,2,340,line);
txt(s,'Qualité statique','8 / 12',665,232,470,110,62,ink,true);
txt(s,'Panel heading','contrôles de code satisfaits',665,349,531,61,23,ink,true);
txt(s,'Observations','Le vérificateur signale l’annotation de simulation utilisée, l’absence de relecture directe de la commande par son ID et la comparaison des montants.',665,419,532,169,18,muted);
notesFr(s,['Les huit scénarios archivés comprennent les quantités nulle et négative, vérifiées séparément. La suite écrite à la main comporte sept méthodes et teste une quantité négative.','La grille de douze contrôles recherche des motifs dans le texte du code. Deux contrôles concernent les annotations Mockito. Les deux autres écarts concernent la relecture de commande par ID et l’usage de BigDecimal.compareTo. Le score de 66,67 % décrit cette grille.'],['experiments/EXP-01/generation_metadata.json','experiments/EXP-01/evaluation.json et quality_evaluation.json','ai-engine/quality_evaluator.py','experiments/EXP-01/generated_tests.json','Smartorder/src/test/java/tn/enis/smartorder/manual/OrderServiceManualIT.java']);
s=body('Les nouvelles générations donnent des résultats variables');
txt(s,'Subtitle','Le tableau de bord a archivé dix sessions de travail, dont sept avec un rapport d’évaluation',68,130,1140,70,19,muted);
const archive=[['3','Évaluations réussies','Les huit tests passent dans chacune de ces sessions.'],['4','Évaluations en échec','Deux sessions réussissent 4 tests sur 8, une réussit 0 sur 8 et une ne lance aucun test.'],['3','Sans évaluation','Ces sessions n’ont pas de résultat d’exécution archivé.']];
for(const [i,a] of archive.entries()){const x=69+i*393;
 txt(s,'Nombre',a[0],x,237,320,115,63,i===0?teal:ink,true);
 txt(s,'Panel heading',a[1],x,372,366,68,21,ink,true);
 txt(s,'Interprétation',a[2],x,464,330,152,18,muted);
}
notesFr(s,['Ce comptage porte sur les sessions sauvegardées dans dashboard_runs. Il décrit les archives, avec d’éventuelles reprises de travail, et ne permet pas d’estimer la probabilité de réussite du modèle.','Les répétitions de l’expérience de stabilité, présentées ensuite, rejouent une suite fixe.'],['experiments/dashboard_runs/, dix dossiers de session et sept fichiers evaluation.json']);""")
before("s=body('Les deux suites détectent", """s=body('Comment vérifier qu’un test détecte une régression ?');
txt(s,'Subtitle','L’expérience de mutation modifie un comportement à la fois dans le code de production',68,130,1143,62,19,muted);
const mut=[['Vérifier le point de départ','Les deux suites passent sur le code d’origine.'],['Introduire le défaut','Par exemple, le service envoie deux confirmations pour une seule commande.'],['Comparer les résultats','Exécuter les deux suites sur la même modification et relever les échecs.'],['Rétablir le code','Restaurer le code puis vérifier à nouveau le point de départ en fin de campagne.']];
for(const [i,m] of mut.entries()){const x=68+i*290;
 form(s,'ellipse','Étape du protocole',x+75,240,72,72,teal);mid(s,'Étape',String(i+1),x+75,240,72,72,23,white,true);
 if(i<3)arrow(s,x+180,267,80);
 txt(s,'Panel heading',m[0],x,366,253,85,21,ink,true);
 txt(s,'Protocole',m[1],x,476,252,140,16.5,muted);
}
notesFr(s,['L’évaluateur classe un mutant comme détecté lorsqu’il observe un échec de test sans erreur d’exécution. Un test qui s’exécute avec une erreur demande un examen manuel. Le script d’injection restaure le fichier source entre les cas.'],['ai-engine/faults.json, F01 à F08','ai-engine/fault_injector.py et mutation_evaluator.py, execute_suite et main','experiments/mutation_runs/20261209_212433_255025/']);""")
before("s=body('Le moteur corrige cinq", """s=body('Quand le moteur peut-il réparer un test ?');
txt(s,'Subtitle','Le diagnostic utilise le message de validation ou le journal Maven pour choisir la suite à donner',68,129,1140,65,19,muted);
block(s,'Correction automatique','Une réponse invalide ou une erreur de compilation limitée au test généré peut être corrigée. Le modèle reçoit le code, le contexte et le diagnostic.',68,226,544);
block(s,'Examen humain','Un échec d’assertion peut révéler un vrai défaut métier. Le moteur interrompt la réparation. Il signale également les erreurs d’infrastructure.',663,226,540);
rect(s,68,504,1138,2,line);
txt(s,'Validation du correctif','Avant de relancer Maven, le moteur vérifie les noms des fichiers et des méthodes de test, le nombre d’assertions et l’absence de tests désactivés.',68,543,1116,110,19,teal,true);
notesFr(s,['La boucle conserve les diagnostics, les propositions et les résultats par tentative. Elle rejette notamment une correction qui supprime une méthode ou réduit le nombre d’assertions. Un nombre identique d’assertions ne garantit toutefois pas la même force de vérification.'],['ai-engine/error_analyzer.py','ai-engine/repair_agent.py et repair_loop.py, verify_repair_integrity','ai-engine/config.py, MAX_REPAIR_ATTEMPTS']);""")
before("await fs.mkdir(tmp", """s=deck.slides.add();s.background.fill=ink;
txt(s,'Produit','SmartOrder',70,73,440,46,21,mint,true);
txt(s,'Title','Place à la démonstration',67,174,1150,115,48,white,true);
txt(s,'Subtitle','Suivons une commande depuis son scénario JUnit jusqu’au rapport de couverture dans le tableau de bord Streamlit',70,317,1040,125,26,white);
rect(s,71,505,1110,2,'#4D7979');
const tour=[['01','Examiner le scénario'],['02','Lire le test Java'],['03','Afficher la couverture']];
for(const [i,[n,v]] of tour.entries()){const x=71+385*i;txt(s,'Étape de démonstration',n,x,551,52,44,18,mint,true);txt(s,'Action',v,x+57,550,310,72,19,white,true);}
notesFr(s,['Dans « AI Test Generation », ouvrir la génération archivée EXP-01. Choisir le scénario de commande réussie dans « Test Scenarios », puis retrouver la méthode correspondante sous « Generated Java Code ».','Dans « Code Coverage », sélectionner « Original EXP-01 » et commenter les résultats de couverture. Utiliser « Overview » pour afficher les huit tests réussis de la référence.','Pour une exécution en direct, générer une nouvelle suite, relire le Java dans « Test Execution », puis utiliser « Validate and Execute Tests » avec Docker disponible. Le résultat d’une nouvelle génération peut différer du résultat archivé.'],['ai-engine/dashboard.py, AI Test Generation, Code Coverage, Overview et Test Execution','ai-engine/dashboard_utils.py, BASELINE_DIR et load_baseline']);""")
s=s.replace("s=body('EXP-01 : huit tests passent, quatre contrôles restent ouverts');","s=body('EXP-01 réussit les huit tests et satisfait 8 critères sur 12');")
s=s.replace("s=body('Les nouvelles générations donnent des résultats variables');","s=body('Les résultats varient entre les générations');")
s=s.replace("Les archives", "Les archives")
# Find real slide positions after composing the narrative.
sections=re.findall(r"^s=body\('([^']+)'.*?$|^(?:let )?s=deck\.slides\.add\(\);",s,re.M)
counts=len(sections)
tab=next(i for i,t in enumerate(sections,1) if t.startswith('Que se passe'))
chart=next(i for i,t in enumerate(sections,1) if t.startswith('Le moteur corrige cinq'))
print(counts,tab,chart)
s=s.replace("'--require-native-table-slide','4'","'--require-native-table-slide','"+str(tab)+"'").replace("requiredNativeTableOwnerSlides:[4]",f"requiredNativeTableOwnerSlides:[{tab}]").replace("requiredNativeChartOwnerSlides:[9]",f"requiredNativeChartOwnerSlides:[{chart}]").replace('explicitTotalSlideCount:10,','').replace("'dix-fr.pptx'","'soutenance-fr.pptx'").replace("'dix-'+","'soutenance-'+").replace("'dix-validation.json'","'soutenance-validation.json'").replace("'SmartOrder - 10 diapositives.pptx'","'SmartOrder - Démarche, résultats et démonstration.pptx'")
(folder/'build-soutenance.mjs').write_text(s,encoding='utf-8')

