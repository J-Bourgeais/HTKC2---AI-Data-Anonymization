import numpy as np
import pandas as pd

# 1. Chargement des données (100 lignes au total)
df = pd.read_csv("donnees_privees.csv")

samples = {}

# -------------------------------------------------------------
# 2.A. ÉCHANTILLONNAGES ACTUELS (inchangés)
# -------------------------------------------------------------
samples["[Initial] Aléatoire Simple (30%)"] = df.sample(
    frac=0.30, random_state=42
)
samples["[Initial] Stratifié (Yeux, 30%)"] = df.groupby(
    "couleur_yeux", group_keys=False
).apply(lambda g: g.sample(frac=0.30, random_state=42))
samples["[Initial] Systématique (pas de 3)"] = df.iloc[::3]
samples["[Initial] Pondéré (biais âge, n=30)"] = df.sample(
    n=30, weights="age", random_state=42
)
samples["[Initial] Bootstrap (n=100, replace)"] = df.sample(
    n=100, replace=True, random_state=42
)

# -------------------------------------------------------------
# 2.B. ÉCHANTILLONNAGES À N = 100 (ou 100%)
# -------------------------------------------------------------
# 1. Aléatoire Simple : 100% de la base (n=100)
samples["[N=100] Aléatoire Simple (100%)"] = df.sample(
    n=100, random_state=42
)

# 2. Stratifié : 100% de chaque strate
samples["[N=100] Stratifié (Yeux, 100%)"] = df.groupby(
    "couleur_yeux", group_keys=False
).apply(lambda g: g.sample(frac=1.0, random_state=42))

# 3. Systématique : pas de 1 (prend l'ensemble des 100 lignes)
samples["[N=100] Systématique (pas de 1)"] = df.iloc[::1]

# 4. Pondéré à N=100 : avec remise pour appliquer la probabilité d'âge sur 100 tirages
samples["[N=100] Pondéré (biais âge, replace)"] = df.sample(
    n=100, weights="age", replace=True, random_state=42
)

# 5. Bootstrap N=100 (autre tirage aléatoire avec remise pour illustrer la variance)
samples["[N=100] Bootstrap (n=100, seed 123)"] = df.sample(
    n=100, replace=True, random_state=123
)


# -------------------------------------------------------------
# 3. Évaluation et comparaison de la représentativité
# -------------------------------------------------------------
def analyser_representativite(pop, samples_dict):
    pop_yeux = pop["couleur_yeux"].value_counts(normalize=True) * 100
    pop_dep = pop["departement"].value_counts(normalize=True) * 100

    recapitulatif = []

    # Ligne de référence
    recapitulatif.append(
        {
            "Méthode": "POPULATION TOTALE (Référence)",
            "Taille (N)": len(pop),
            "Âge Moyen": pop["age"].mean(),
            "Écart-type Âge": pop["age"].std(),
            "Écart Âge (ans)": 0.0,
            "Erreur moy. % (Yeux)": 0.0,
            "Erreur moy. % (Dép.)": 0.0,
        }
    )

    for nom, s in samples_dict.items():
        # Métriques numériques (Âge)
        age_mean = s["age"].mean()
        age_std = s["age"].std()
        ecart_age = abs(age_mean - pop["age"].mean())

        # Métriques catégorielles (Erreur Absolue Moyenne en points de %)
        s_yeux = (
            s["couleur_yeux"]
            .value_counts(normalize=True)
            .reindex(pop_yeux.index, fill_value=0)
            * 100
        )
        mae_yeux = np.mean(np.abs(s_yeux - pop_yeux))

        s_dep = (
            s["departement"]
            .value_counts(normalize=True)
            .reindex(pop_dep.index, fill_value=0)
            * 100
        )
        mae_dep = np.mean(np.abs(s_dep - pop_dep))

        recapitulatif.append(
            {
                "Méthode": nom,
                "Taille (N)": len(s),
                "Âge Moyen": age_mean,
                "Écart-type Âge": age_std,
                "Écart Âge (ans)": ecart_age,
                "Erreur moy. % (Yeux)": mae_yeux,
                "Erreur moy. % (Dép.)": mae_dep,
            }
        )

    df_recap = pd.DataFrame(recapitulatif).set_index("Méthode").round(2)

    # Distribution comparée pour la variable catégorielle (couleur des yeux)
    distrib_yeux = pd.DataFrame({"Population (%)": pop_yeux})
    for nom, s in samples_dict.items():
        distrib_yeux[f"{nom}"] = (
            s["couleur_yeux"].value_counts(normalize=True) * 100
        )
    distrib_yeux = distrib_yeux.fillna(0).round(1)

    return df_recap, distrib_yeux


# Exécution
df_recap, distrib_yeux = analyser_representativite(df, samples)

print("=" * 95)
print("TABLEAU COMPARATIF COMPLET DE REPRÉSENTATIVITÉ")
print("=" * 95)
print(df_recap.to_string())


# ===============================================================================================
# TABLEAU COMPARATIF COMPLET DE REPRÉSENTATIVITÉ
# ===============================================================================================
#                                       Taille (N)  Âge Moyen  Écart-type Âge  Écart Âge (ans)  Erreur moy. % (Yeux)  Erreur moy. % (Dép.)
# Méthode
# POPULATION TOTALE (Référence)                100      44.67           16.39             0.00                  0.00                  0.00
# [Initial] Aléatoire Simple (30%)              30      45.70           14.79             1.03                  3.87                  2.08
# [Initial] Stratifié (Yeux, 30%)               30      46.47           15.63             1.80                  1.07                  2.42
# [Initial] Systématique (pas de 3)             34      41.44           15.93             3.23                  4.24                  4.43
# [Initial] Pondéré (biais âge, n=30)           30      52.93           15.78             8.26                  4.13                  4.33
# [Initial] Bootstrap (n=100, replace)         100      45.63           17.49             0.96                  4.40                  2.00
# [N=100] Aléatoire Simple (100%)              100      44.67           16.39             0.00                  0.00                  0.00
# [N=100] Stratifié (Yeux, 100%)               100      44.67           16.39             0.00                  0.00                  0.00
# [N=100] Systématique (pas de 1)              100      44.67           16.39             0.00                  0.00                  0.00
# [N=100] Pondéré (biais âge, replace)         100      52.42           14.83             7.75                  2.80                  2.75
# [N=100] Bootstrap (n=100, seed 123)          100      43.08           16.99             1.59                  1.60                  1.75