#tester qu'un meme nom renvoie le meme fake version structuré

import pandas as pd
from faker import Faker

fake = Faker("fr_FR")

# DataFrame avec des doublons volontaires
df = pd.DataFrame({
    'nom': ['Dupont', 'Martin', 'Dupont', 'Bernard', 'Martin'],
    'prenom': ['Jean', 'Sophie', 'Jean', 'Marc', 'Sophie']
})

# 1. Lister les valeurs uniques de la colonne
uniques_prenoms = df['prenom'].unique()

# 2. Générer une fausse valeur unique pour chaque valeur réelle unique
mapping_prenoms = {prenom: fake.first_name() for prenom in uniques_prenoms}

# 3. Appliquer la correspondance sur toute la colonne
df['prenom_anonyme'] = df['prenom'].map(mapping_prenoms)

print(df)


# C:\Users\bourg\OneDrive\Bureau\HTKC\faker>python3 det_struct.py
#        nom  prenom prenom_anonyme
# 0   Dupont    Jean     Frédérique
# 1   Martin  Sophie         Arthur
# 2   Dupont    Jean     Frédérique
# 3  Bernard    Marc         Franck
# 4   Martin  Sophie         Arthur

# C:\Users\bourg\OneDrive\Bureau\HTKC\faker>python3 det_struct.py
#        nom  prenom prenom_anonyme
# 0   Dupont    Jean      Gabrielle
# 1   Martin  Sophie        Suzanne
# 2   Dupont    Jean      Gabrielle
# 3  Bernard    Marc         Joseph
# 4   Martin  Sophie        Suzanne