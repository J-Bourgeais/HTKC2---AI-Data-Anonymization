import pandas as pd
from presidio_structured import StructuredEngine, StructuredAnalysis
from presidio_anonymizer.entities import OperatorConfig
from faker import Faker

fake = Faker('fr_FR')
pandas_engine = StructuredEngine()

# 1. Charger les données
df_original = pd.read_csv("donnees_privees.csv")

print("--- Extrait des données d'origine ---")
print(df_original.head(3))

# 2. Définir EXPLICITEMENT quelle colonne contient quoi
# Cela empêche Presidio de toucher aux colonnes comme 'departement' !
analysis = StructuredAnalysis(
    entity_mapping={
        "nom": "PERSON",
        "prenom": "PERSON",
        "email": "EMAIL_ADDRESS"
        # On ne mentionne PAS 'age', 'couleur_yeux' ni 'departement'
    }
)

# 3. Définir les règles de remplacement avec Faker
operators = {
    "PERSON": OperatorConfig("custom", {"lambda": lambda _: fake.first_name()}),
    "EMAIL_ADDRESS": OperatorConfig("custom", {"lambda": lambda _: fake.safe_email()})
}

# 4. Anonymiser
df_a_anonymiser = df_original.copy()
df_anonymise = pandas_engine.anonymize(
    df_a_anonymiser, 
    structured_analysis=analysis, 
    operators=operators
)

print("\n--- Extrait des données pseudonymisées (Corrigé) ---")
print(df_anonymise.head(3))



# python3 fk_struct.py
# --- Extrait des données d'origine ---
#         nom   prenom                        email  age couleur_yeux departement
# 0     Petit    Louis      louis.petit4@wanadoo.fr   35       Marron        Nord
# 1  Fontaine    Lucas  lucas.fontaine14@wanadoo.fr   65         Gris       Rhône
# 2     Leroy  Gabriel     gabriel.leroy5@gmail.com   23       Marron        Nord

# --- Extrait des données pseudonymisées (Corrigé) ---
#         nom      prenom                         email  age couleur_yeux departement
# 0    Cécile      Andrée  ollivieremmanuel@example.net   35       Marron        Nord
# 1     Lucas  Bernadette     maryseribeiro@example.org   65         Gris       Rhône
# 2  Stéphane     Margaud      julienpichon@example.net   23       Marron        Nord