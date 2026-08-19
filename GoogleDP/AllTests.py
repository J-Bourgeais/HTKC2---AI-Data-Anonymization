import numpy as np
import pandas as pd
import pydp as dp
from pydp.algorithms.laplacian import Count, BoundedSum, BoundedMean

# ---------------------------------------------------------
# 0. Données de test
# ---------------------------------------------------------
np.random.seed(42)
n_rows = 1_000
df = pd.DataFrame({
    "age": np.random.randint(18, 70, size=n_rows).astype(int),
    "salaire": np.random.normal(35_000, 8_000, size=n_rows).round(2),
    "secteur": np.random.choice(["Tech", "Sante", "Finance", "Enseignement"], size=n_rows)
})

salaires = df["salaire"].astype(float).tolist()
ages = df["age"].astype(int).tolist()

# ---------------------------------------------------------
# 1. Comptage (Google DP Count sur float)
# ---------------------------------------------------------
epsilon_count = 0.2
count_engine = Count(epsilon=epsilon_count, dtype="float")
dp_count = count_engine.quick_result(salaires)

print(f"--- 1. Comptage Google DP (epsilon={epsilon_count}) ---")
print(f"Réel : {len(df)} | DP : {dp_count}\n")

# ---------------------------------------------------------
# 2. Somme et Moyenne bornées (Google DP BoundedSum / BoundedMean)
# ---------------------------------------------------------
epsilon_stats = 0.5
borne_min, borne_max = 15_000.0, 90_000.0

sum_engine = BoundedSum(
    epsilon=epsilon_stats,
    lower_bound=borne_min,
    upper_bound=borne_max,
    dtype="float"
)
dp_sum = sum_engine.quick_result(salaires)

mean_engine = BoundedMean(
    epsilon=epsilon_stats,
    lower_bound=borne_min,
    upper_bound=borne_max,
    dtype="float"
)
dp_mean = mean_engine.quick_result(salaires)

print(f"--- 2. Somme et Moyenne Salaire (epsilon={epsilon_stats}) ---")
print(f"Somme réelle   : {df['salaire'].sum():,.2f} € | Somme DP   : {dp_sum:,.2f} €")
print(f"Moyenne réelle : {df['salaire'].mean():,.2f} € | Moyenne DP : {dp_mean:,.2f} €\n")

# ---------------------------------------------------------
# 3. Histogramme par catégorie
# ---------------------------------------------------------
categories = ["Tech", "Sante", "Finance", "Enseignement"]
epsilon_cat = 0.5 / len(categories)

print(f"--- 3. Histogramme par secteur (epsilon={0.5}) ---")
reels_counts = df["secteur"].value_counts().to_dict()

for cat in categories:
    sous_echantillon = df[df["secteur"] == cat]["salaire"].astype(float).tolist()
    cat_engine = Count(epsilon=epsilon_cat, dtype="float")
    dp_c = cat_engine.quick_result(sous_echantillon)
    print(f"  * {cat:<12} -> Réel : {reels_counts.get(cat, 0):4d} | DP : {dp_c:4d}")
print()

# ---------------------------------------------------------
# 4. Impact et stabilité selon différents epsilons (répétitions multiples)
# ---------------------------------------------------------
print("--- 4. Tests multi-epsilons avec tirages répétés sur le salaire moyen ---")
vrai_salaire_moyen = df["salaire"].mean()
print(f"Valeur réelle exacte : {vrai_salaire_moyen:,.2f} €\n")

epsilons_a_tester = [0.05, 0.2, 1.0, 5.0]
n_tirages = 4

for eps in epsilons_a_tester:
    tirages = []
    for _ in range(n_tirages):
        engine = BoundedMean(
            epsilon=eps,
            lower_bound=borne_min,
            upper_bound=borne_max,
            dtype="float"
        )
        tirages.append(engine.quick_result(salaires))
    
    ecarts = [abs(x - vrai_salaire_moyen) for x in tirages]
    ecart_moyen = np.mean(ecarts)
    
    tirages_str = ", ".join([f"{x:,.2f} €" for x in tirages])
    print(f"  * epsilon = {eps:<4} | Écart moyen : {ecart_moyen:6.2f} €")
    print(f"    -> Tirages : [{tirages_str}]")
print()

# ---------------------------------------------------------
# 5. Simulation d'attaque par inférence d'appartenance
# ---------------------------------------------------------
print("--- 5. Test d'anonymisation / Simulation d'attaque ---")

n_base = 500
salaires_ordinaires = np.random.normal(35_000, 5_000, size=n_base).astype(float).tolist()
salaire_cible = 120_000.0

D0 = salaires_ordinaires.copy()
D1 = salaires_ordinaires.copy() + [salaire_cible]
seuil_decision = (sum(D0) + sum(D1)) / 2.0

def tester_resilience_google_dp(eps, n_essais=300):
    succes = 0
    for _ in range(n_essais):
        cible_presente = np.random.rand() > 0.5
        donnees = D1 if cible_presente else D0
        
        engine = BoundedSum(
            epsilon=eps,
            lower_bound=15_000.0,
            upper_bound=150_000.0,
            dtype="float"
        )
        res = engine.quick_result(donnees)
        
        prediction = res > seuil_decision
        if prediction == cible_presente:
            succes += 1
            
    return (succes / n_essais) * 100

for eps in [0.05, 0.5, 2.0, 10.0]:
    taux = tester_resilience_google_dp(eps)
    print(f"  * epsilon = {eps:<4} -> Succès attaquant : {taux:5.1f} %")
    
    
# python3 AllTests.py
# --- 1. Comptage Google DP (epsilon=0.2) ---
# Réel : 1000 | DP : 1008

# --- 2. Somme et Moyenne Salaire (epsilon=0.5) ---
# Somme réelle   : 35,460,598.45 € | Somme DP   : 36,205,825.28 €
# Moyenne réelle : 35,460.60 € | Moyenne DP : 35,526.36 €

# --- 3. Histogramme par secteur (epsilon=0.5) ---
#   * Tech         -> Réel :  255 | DP :  261
#   * Sante        -> Réel :  238 | DP :  224
#   * Finance      -> Réel :  241 | DP :  249
#   * Enseignement -> Réel :  266 | DP :  261

# --- 4. Tests multi-epsilons avec tirages répétés sur le salaire moyen ---
# Valeur réelle exacte : 35,460.60 €

#   * epsilon = 0.05 | Écart moyen : 2196.77 €
#     -> Tirages : [38,642.91 €, 35,244.81 €, 34,597.33 €, 30,934.90 €]
#   * epsilon = 0.2  | Écart moyen : 501.22 €
#     -> Tirages : [35,052.31 €, 34,670.87 €, 35,174.88 €, 34,939.43 €]
#   * epsilon = 1.0  | Écart moyen :  36.57 €
#     -> Tirages : [35,521.90 €, 35,483.66 €, 35,445.19 €, 35,507.11 €]
#   * epsilon = 5.0  | Écart moyen :  22.31 €
#     -> Tirages : [35,490.03 €, 35,467.14 €, 35,423.07 €, 35,476.36 €]

# --- 5. Test d'anonymisation / Simulation d'attaque ---
#   * epsilon = 0.05 -> Succès attaquant :  48.0 %
#   * epsilon = 0.5  -> Succès attaquant :  56.0 %
#   * epsilon = 2.0  -> Succès attaquant :  77.7 %
#   * epsilon = 10.0 -> Succès attaquant :  99.7 %