import pandas as pd
from presidio_structured import StructuredEngine, PandasAnalysisBuilder
from presidio_anonymizer.entities import OperatorConfig
from faker import Faker

# 1. Initialiser l'analyseur Presidio et Faker
pandas_engine = StructuredEngine()
fake = Faker('fr_FR')

# 2. Charger les données depuis le fichier CSV
file_path = "donnees_privees.csv"
sample_df = pd.read_csv(file_path)

print("--- Aperçu des données originales ---")
print(sample_df.head())

# 3. Analyser automatiquement le DataFrame pour détecter les PII
tabular_analysis = PandasAnalysisBuilder().generate_analysis(sample_df)

# 4. Définir les règles d'anonymisation / pseudonymisation
operators = {
    # Remplacer les noms/prénoms par un masque fixe ou une valeur Faker
    "PERSON": OperatorConfig("replace", {"new_value": "[ANONYMISÉ]"}),
    # Remplacer les emails par des faux emails générés par Faker
    "EMAIL_ADDRESS": OperatorConfig("custom", {"lambda": lambda x: fake.safe_email()})
}

# 5. Anonymiser le DataFrame
anonymized_df = pandas_engine.anonymize(sample_df, tabular_analysis, operators=operators)

print("\n--- Aperçu des données anonymisées ---")
print(anonymized_df.head())

# 6. Sauvegarder le résultat dans un nouveau fichier CSV
anonymized_df.to_csv("donnees_anonymisees.csv", index=False)
print("\nLe fichier 'donnees_anonymisees.csv' a été créé avec succès !")

#Test


# python3 presidio2.py
# --- Aperçu des données originales ---
#         nom   prenom                        email  age couleur_yeux       departement
# 0     Petit    Louis      louis.petit4@wanadoo.fr   35       Marron              Nord
# 1  Fontaine    Lucas  lucas.fontaine14@wanadoo.fr   65         Gris             Rhône
# 2     Leroy  Gabriel     gabriel.leroy5@gmail.com   23       Marron              Nord
# 3    Girard   Julien        julien.girard4@sfr.fr   30         Gris  Loire-Atlantique
# 4      Roux  Camille     camille.roux76@orange.fr   69         Bleu           Gironde

# --- Aperçu des données anonymisées ---
#            nom       prenom   email  age couleur_yeux  departement
# 0  [ANONYMISÉ]  [ANONYMISÉ]  <None>   35       Marron  [ANONYMISÉ]
# 1  [ANONYMISÉ]  [ANONYMISÉ]  <None>   65         Gris  [ANONYMISÉ]
# 2  [ANONYMISÉ]  [ANONYMISÉ]  <None>   23       Marron  [ANONYMISÉ]
# 3  [ANONYMISÉ]  [ANONYMISÉ]  <None>   30         Gris  [ANONYMISÉ]
# 4  [ANONYMISÉ]  [ANONYMISÉ]  <None>   69         Bleu  [ANONYMISÉ]

# Le fichier 'donnees_anonymisees.csv' a été créé avec succès !