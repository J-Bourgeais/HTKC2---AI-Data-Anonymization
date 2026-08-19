#tester qu'un meme prénom est remplac plusieurs fois par la meme chose
#texte


import re
from faker import Faker
from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import SpacyNlpEngine

fake = Faker("fr_FR")

# 1. Configurer le moteur SpaCy en Français avec la bonne structure
nlp_engine = SpacyNlpEngine(models=[{"lang_code": "fr", "model_name": "fr_core_news_lg"}])
analyzer = AnalyzerEngine(nlp_engine=nlp_engine, supported_languages=["fr"])

# Texte de test avec répétitions
text = "Paul habite à Paris. Quand Paul va au travail, tout le monde salue Paul."

# 2. Détecter les personnes
results = analyzer.analyze(text=text, entities=["PERSON"], language="fr")

# 3. Récupérer les noms uniques trouvés
names_found = set(text[res.start:res.end].strip() for res in results)

# 4. Associer un seul faux prénom par nom unique (cohérence)
mapping = {real_name: fake.first_name() for real_name in names_found}

# 5. Remplacer toutes les occurrences avec Regex
anonymized_text = text
for real_name, fake_name in mapping.items():
    pattern = r'\b' + re.escape(real_name) + r'\b'
    anonymized_text = re.sub(pattern, fake_name, anonymized_text)

print("--- Texte original ---")
print(text)

print("\n--- Résultat anonymisé ---")
print(anonymized_text)


# --- Texte original ---
# Paul habite à Paris. Quand Paul va au travail, tout le monde salue Paul.

# --- Résultat anonymisé ---
# Monique habite à Paris. Quand Monique va au travail, tout le monde salue Monique.