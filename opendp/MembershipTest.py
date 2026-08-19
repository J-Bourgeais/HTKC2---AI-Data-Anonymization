import numpy as np
import pandas as pd
import opendp.prelude as dp

dp.enable_features("contrib")

# 1. Préparation de deux jeux de données voisins (D0 sans la cible, D1 avec la cible)
np.random.seed(42)
n_base = 500
salaires_ordinaires = np.random.normal(35_000, 5_000, size=n_base).tolist()

# L'individu cible a un profil très marqué (salaire atypique)
salaire_cible = 120_000.0

D0 = salaires_ordinaires.copy()                     # Base de 500 personnes
D1 = salaires_ordinaires.copy() + [salaire_cible]   # Base de 501 personnes

# 2. Paramètres d'analyse
bounds = (15_000.0, 150_000.0)
input_space = (dp.vector_domain(dp.atom_domain(T=float, nan=False)), dp.symmetric_distance())

def simuler_attaque(eps, n_essais=1_000):
    """
    Simule une attaque où une pièce détermine si la cible est présente (D1) ou absente (D0).
    L'attaquant observe la somme bruitée et applique une règle de décision optimale (seuil).
    """
    scale = (bounds[1] - bounds[0]) / eps
    sum_meas = (
        input_space
        >> dp.t.then_clamp(bounds=bounds)
        >> dp.t.then_sum()
        >> dp.m.then_laplace(scale=scale)
    )
    
    # Sommes exactes
    somme_D0 = sum(D0)
    somme_D1 = sum(D1)
    seuil_decision = (somme_D0 + somme_D1) / 2.0  # Seuil optimal pour l'attaquant
    
    succes_attaquant = 0
    
    for _ in range(n_essais):
        # 50% de chance que la cible soit dans la base
        cible_presente = np.random.rand() > 0.5
        donnees = D1 if cible_presente else D0
        
        # L'attaquant observe la sortie DP
        somme_observee = sum_meas(donnees)
        
        # Prédiction : si au-dessus du seuil, il parie que la cible est présente
        prediction_presence = somme_observee > seuil_decision
        
        if prediction_presence == cible_presente:
            succes_attaquant += 1
            
    taux_succes = (succes_attaquant / n_essais) * 100
    return taux_succes

# 3. Test sans DP (attaquant parfait)
somme_D0 = sum(D0)
somme_D1 = sum(D1)
print("--- TEST D'ANONYMISATION PAR SIMULATION D'ATTAQUE ---")
print(f"Écart réel provoqué par la cible : {somme_D1 - somme_D0:,.0f} €\n")

print("1. Sans DP :")
print("   Taux de détection de la cible : 100.0 % (la présence est trahie instantanément)\n")

print("2. Avec DP selon différentes valeurs d'epsilon :")
configs = [
    (0.05, "Confidentialité très forte"),
    (0.5,  "Bon compromis vie privée / utilité"),
    (2.0,  "Protection modérée"),
    (10.0, "Protection quasi nulle")
]

for eps, label in configs:
    taux = simuler_attaque(eps)
    print(f"   * epsilon = {eps:<4} -> Succès attaquant : {taux:5.1f} %  ({label})")

print("\n(Rappel : 50 % équivaut à un simple pile ou face, c'est-à-dire une anonymisation parfaite où l'attaquant ne devine rien)")


# python3 MembershipTest.py
# --- TEST D'ANONYMISATION PAR SIMULATION D'ATTAQUE ---
# Écart réel provoqué par la cible : 120,000 €

# 1. Sans DP :
#    Taux de détection de la cible : 100.0 % (la présence est trahie instantanément)

# 2. Avec DP selon différentes valeurs d'epsilon :
#    * epsilon = 0.05 -> Succès attaquant :  51.9 %  (Confidentialité très forte)
#    * epsilon = 0.5  -> Succès attaquant :  57.2 %  (Bon compromis vie privée / utilité)
#    * epsilon = 2.0  -> Succès attaquant :  79.5 %  (Protection modérée)
#    * epsilon = 10.0 -> Succès attaquant :  99.7 %  (Protection quasi nulle)

# (Rappel : 50 % équivaut à un simple pile ou face, c'est-à-dire une anonymisation parfaite où l'attaquant ne devine rien)