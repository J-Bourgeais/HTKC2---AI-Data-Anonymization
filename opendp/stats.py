import os
import numpy as np
import pandas as pd
import opendp.prelude as dp

dp.enable_features("contrib")

# ---------------------------------------------------------
# 0. Fichier d'exemple si donnees_privees.csv n'existe pas
# ---------------------------------------------------------
csv_path = "donnees_privees.csv"
if not os.path.exists(csv_path):
    np.random.seed(42)
    n_rows = 1_000
    df_mock = pd.DataFrame({
        "age": np.random.randint(18, 70, size=n_rows).astype(float),
        "salaire": np.random.normal(35_000, 8_000, size=n_rows).round(2),
        "secteur": np.random.choice(["Tech", "Sante", "Finance", "Enseignement"], size=n_rows)
    })
    df_mock.to_csv(csv_path, index=False)
    print(f"Fichier fictif créé : {csv_path} ({n_rows} lignes)\n")

df = pd.read_csv(csv_path)
n_total = len(df)

# Espace d'entrée pour vecteurs de réels (nan=False est obligatoire pour les transformations continues)
input_space_float = (dp.vector_domain(dp.atom_domain(T=float, nan=False)), dp.symmetric_distance())
input_space_str = (dp.vector_domain(dp.atom_domain(T=str)), dp.symmetric_distance())

# ---------------------------------------------------------
# 1. Comptage d'effectif (DP Count)
# ---------------------------------------------------------
epsilon_count = 0.2
count_meas = input_space_float >> dp.t.then_count() >> dp.m.then_laplace(scale=1.0 / epsilon_count)

vrai_count = n_total
dp_count = count_meas(df["age"].tolist())

print(f"--- 1. Comptage (epsilon={epsilon_count}) ---")
print(f"Réel : {vrai_count} | DP : {dp_count}\n")

# ---------------------------------------------------------
# 2. Moyenne et Somme protégées (DP Mean & Sum)
# ---------------------------------------------------------
bounds_salaire = (15_000.0, 90_000.0)
epsilon_stats = 0.5

# DP Sum
sum_meas = (
    input_space_float
    >> dp.t.then_clamp(bounds=bounds_salaire)
    >> dp.t.then_sum()
    >> dp.m.then_laplace(scale=(bounds_salaire[1] - bounds_salaire[0]) / epsilon_stats)
)

# DP Mean
mean_meas = (
    input_space_float
    >> dp.t.then_clamp(bounds=bounds_salaire)
    >> dp.t.then_resize(size=n_total, constant=bounds_salaire[0])
    >> dp.t.then_mean()
    >> dp.m.then_laplace(scale=(bounds_salaire[1] - bounds_salaire[0]) / (n_total * epsilon_stats))
)

salaires = df["salaire"].tolist()
print(f"--- 2. Somme et Moyenne Salaire (epsilon={epsilon_stats}) ---")
print(f"Somme réelle   : {df['salaire'].sum():,.2f} € | Somme DP   : {sum_meas(salaires):,.2f} €")
print(f"Moyenne réelle : {df['salaire'].mean():,.2f} € | Moyenne DP : {mean_meas(salaires):,.2f} €\n")

# ---------------------------------------------------------
# 3. Histogramme catégoriel (DP Count par catégorie)
# ---------------------------------------------------------
categories = ["Tech", "Sante", "Finance", "Enseignement"]
epsilon_hist = 0.5
scale_hist = 2.0 / epsilon_hist

hist_meas = (
    input_space_str
    >> dp.t.then_count_by_categories(categories=categories)
    >> dp.m.then_laplace(scale=scale_hist)
)

secteurs = df["secteur"].astype(str).tolist()
dp_counts = hist_meas(secteurs)
reels_counts = df["secteur"].value_counts().to_dict()

print(f"--- 3. Histogramme par secteur (epsilon={epsilon_hist}) ---")
for cat, dp_c in zip(categories, dp_counts):
    print(f"  * {cat:<12} -> Réel : {reels_counts.get(cat, 0):4d} | DP : {dp_c:4d}")
print()

# ---------------------------------------------------------
# 4. Impact du budget de confidentialité (epsilon) sur l'âge moyen
# ---------------------------------------------------------
bounds_age = (18.0, 70.0)
ages = df["age"].tolist()
vrai_age_moyen = df["age"].mean()

print("--- 4. Impact du budget de confidentialité (epsilon) sur l'âge moyen ---")
print(f"Valeur réelle : {vrai_age_moyen:.2f} ans")

epsilons = [0.05, 0.2, 1.0, 5.0]
for eps in epsilons:
    mean_age_meas = (
        input_space_float
        >> dp.t.then_clamp(bounds=bounds_age)
        >> dp.t.then_resize(size=n_total, constant=bounds_age[0])
        >> dp.t.then_mean()
        >> dp.m.then_laplace(scale=(bounds_age[1] - bounds_age[0]) / (n_total * eps))
    )
    estimations = [mean_age_meas(ages) for _ in range(3)]
    print(f"  * epsilon={eps:<4} -> Tirages DP : {[round(x, 2) for x in estimations]}")
    
    
# python3 stats.py
# --- 1. Comptage (epsilon=0.2) ---
# Réel : 1000 | DP : 1001

# --- 2. Somme et Moyenne Salaire (epsilon=0.5) ---
# Somme réelle   : 35,460,598.45 € | Somme DP   : 35,738,386.42 €
# Moyenne réelle : 35,460.60 € | Moyenne DP : 35,427.99 €

# --- 3. Histogramme par secteur (epsilon=0.5) ---
#   * Tech         -> Réel :  255 | DP :  257
#   * Sante        -> Réel :  238 | DP :  241
#   * Finance      -> Réel :  241 | DP :  236
#   * Enseignement -> Réel :  266 | DP :  269

# --- 4. Impact du budget de confidentialité (epsilon) sur l'âge moyen ---
# Valeur réelle : 43.82 ans
#   * epsilon=0.05 -> Tirages DP : [42.9, 44.88, 41.09]
#   * epsilon=0.2  -> Tirages DP : [44.06, 44.51, 43.35]
#   * epsilon=1.0  -> Tirages DP : [43.76, 43.76, 43.85]
#   * epsilon=5.0  -> Tirages DP : [43.82, 43.82, 43.82]