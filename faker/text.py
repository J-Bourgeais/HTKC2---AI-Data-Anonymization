from faker import Faker
from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

# 1. Initialiser Faker avec la langue souhaitée
fake = Faker("fr_FR")

# 2. Initialiser l'analyseur et l'anonymiseur Presidio
analyzer = AnalyzerEngine()
anonymizer = AnonymizerEngine()

# Texte de test
text = "Je m'appelle Jean Dupont et j'ai rdv avec Marie Curie demain."

# 3. Détecter les PII dans le texte (en français ou en anglais)
results = analyzer.analyze(text=text, entities=["PERSON"], language="en")

# 4. Définir des opérateurs utilisant Faker
# Chaque fois qu'une personne est détectée, Faker génère un nouveau nom
operators = {
    "PERSON": OperatorConfig(
        "custom",
        {"lambda": lambda x: fake.name()}  # Génère un faux nom/prénom français
    )
}

# 5. Anonymiser le texte
anonymized = anonymizer.anonymize(
    text=text,
    analyzer_results=results,
    operators=operators
)

print("--- Texte original ---")
print(text)

print("\n--- Texte anonymisé avec Faker ---")
print(anonymized.text)


# python3 fk2.py
# --- Texte original ---
# Je m'appelle Jean Dupont et j'ai rdv avec Marie Curie demain.

# --- Texte anonymisé avec Faker ---
# Pierre Guillou et j'ai rdv avec Adèle Lopez.