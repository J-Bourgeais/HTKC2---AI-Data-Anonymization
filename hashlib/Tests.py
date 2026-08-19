import hashlib
import pandas as pd

# ---------------------------------------------------------
# 0. Données de test
# ---------------------------------------------------------
df = pd.DataFrame({
    "id": [101, 102, 103, 104, 105],
    "nom": ["Alice Dupont", "Bob Martin", "Charlie Durand", "David Moreau", "Alice Dupont"], # Doublon intentionnel sur le nom
    "email": ["alice@corp.fr", "bob@corp.fr", "charlie@corp.fr", "david@corp.fr", "alice2@corp.fr"],
    "salaire": [45000.0, 38000.0, 52000.0, 41000.0, 45000.0]
})

def hasher_chaine(valeur: str, sel: str = "") -> str:
    """Génère un hash SHA-256 en hexadécimal avec un sel optionnel."""
    contenu = f"{sel}{valeur}".encode("utf-8")
    return hashlib.sha256(contenu).hexdigest()

# ---------------------------------------------------------
# 1. Génération de hashs (Pseudonymisation d'identifiants)
# ---------------------------------------------------------
# Saler les hashs empêche les attaques par dictionnaire / tables arc-en-ciel (rainbow tables)
SEL_SECRET = "cle_secrete_projet_2026_"

df["email_hash"] = df["email"].apply(lambda x: hasher_chaine(x, sel=SEL_SECRET))
# Hachage d'une ligne complète concaténée (empreinte de transaction ou d'intégrité)
df["row_hash"] = df.apply(lambda r: hasher_chaine(f"{r['id']}|{r['email']}|{r['salaire']}"), axis=1)

print("--- 1. Échantillon des données hachées ---")
for _, r in df[["email", "email_hash", "row_hash"]].head(3).iterrows():
    print(f"Email : {r['email']:<15} -> Hash : {r['email_hash'][:16]}... | Ligne : {r['row_hash'][:16]}...")
print()

# ---------------------------------------------------------
# 2. Test de Reproductibilité (Déterminisme)
# ---------------------------------------------------------
print("--- 2. Test de Reproductibilité ---")
email_test = "alice@corp.fr"
h1 = hasher_chaine(email_test, sel=SEL_SECRET)
h2 = hasher_chaine(email_test, sel=SEL_SECRET)

print(f"Passe 1 : {h1}")
print(f"Passe 2 : {h2}")
reproductible = (h1 == h2)
print(f"Résultat : {'SUCCÈS (Déterministe à 100%)' if reproductible else 'ÉCHEC'}\n")

# ---------------------------------------------------------
# 3. Test d'Unicité / Absence de collisions
# ---------------------------------------------------------
print("--- 3. Test d'Unicité sur les emails ---")
n_emails_uniques = df["email"].nunique()
n_hashs_uniques = df["email_hash"].nunique()

print(f"Nombre d'emails uniques : {n_emails_uniques}")
print(f"Nombre de hashs générés : {n_hashs_uniques}")
print(f"Résultat : {'SUCCÈS (Aucune collision)' if n_emails_uniques == n_hashs_uniques else 'COLLISION DÉTECTÉE'}\n")

# ---------------------------------------------------------
# 4. Test de l'effet avalanche (Sensibilité au moindre bit modifié)
# ---------------------------------------------------------
print("--- 4. Test de l'Effet Avalanche ---")
texte_a = "Alice Dupont - 45000.0"
texte_b = "Alice Dupont - 45000.1"  # Changement d'un seul caractère

hash_a = hasher_chaine(texte_a)
hash_b = hasher_chaine(texte_b)

# Calcul du pourcentage de bits différents entre les deux hashs
bits_a = bin(int(hash_a, 16))[2:].zfill(256)
bits_b = bin(int(hash_b, 16))[2:].zfill(256)
bits_differents = sum(b1 != b2 for b1, b2 in zip(bits_a, bits_b))
pct_variation = (bits_differents / 256) * 100

print(f"Texte A : '{texte_a}' -> {hash_a}")
print(f"Texte B : '{texte_b}' -> {hash_b}")
print(f"Différence binaire : {bits_differents}/256 bits modifiés ({pct_variation:.1f} % - Idéal ~50 %)")

# python3 Tests.py
# --- 1. Échantillon des données hachées ---
# Email : alice@corp.fr   -> Hash : 447e8af41bce3585... | Ligne : 7c101872ed571f41...
# Email : bob@corp.fr     -> Hash : 222a892d1c2ee3d6... | Ligne : 7dc18a4888c8cf89...
# Email : charlie@corp.fr -> Hash : 012758f330782f0f... | Ligne : cfa860ac4a3040cc...

# --- 2. Test de Reproductibilité ---
# Passe 1 : 447e8af41bce358541e691c92dbac8065b0e5d477230136d1d83cae79db0df09
# Passe 2 : 447e8af41bce358541e691c92dbac8065b0e5d477230136d1d83cae79db0df09
# Résultat : SUCCÈS (Déterministe à 100%)

# --- 3. Test d'Unicité sur les emails ---
# Nombre d'emails uniques : 5
# Nombre de hashs générés : 5
# Résultat : SUCCÈS (Aucune collision)

# --- 4. Test de l'Effet Avalanche ---
# Texte A : 'Alice Dupont - 45000.0' -> 8e4fa033402ac1fd0d5080fd5ce4a85ba71c2b07e414396ff73f6f613f76235a
# Texte B : 'Alice Dupont - 45000.1' -> 8456d4bf16bb2a44b06c25c98724141470dbc839490e31843f099b55aaf8c2bd
# Différence binaire : 134/256 bits modifiés (52.3 % - Idéal ~50 %)