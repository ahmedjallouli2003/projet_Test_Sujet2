from pathlib import Path
p=Path('.smartorder-deck-build/edition-visuelle.mjs')
s=p.read_text(encoding='utf-8-sig')
s=s.replace("Les suites écrite à la main et générée par IA rencontrent les mêmes défauts.","On introduit les mêmes défauts pour comparer les tests écrits à la main et ceux générés par IA.")
s=s.replace("h:'Réussite'","h:'réussites'").replace("h:'Échec'","h:'échecs'").replace("h:'Sans évaluation'","h:'sans évaluation'")
s=s.replace("“scenarios”", '"scenarios": [ … ],').replace("“files”", '"files": [ … ]')
s=s.replace('Le modèle a produit un fichier Java en 9,27 secondes, avec 20 assertions et 7 vérifications d’appels','Un fichier Java généré en 9,27 s contient 20 assertions et 7 vérifications d’appels')
s=s.replace("SmartOrder - Soutenance illustrée.pptx","SmartOrder - Soutenance visuelle.pptx").replace('edition-visuelle-validation.json','edition-visuelle-finale.json')
p.write_text(s,encoding='utf-8')

