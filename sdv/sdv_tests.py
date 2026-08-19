from sdv.datasets.demo import download_demo
from sdv.single_table import GaussianCopulaSynthesizer
from sdv.evaluation.single_table import run_diagnostic, evaluate_quality
import time

real_data, metadata = download_demo(modality='single_table', dataset_name='fake_hotel_guests')

print(real_data.head())
synthesizer = GaussianCopulaSynthesizer(metadata)
synthesizer.fit(data=real_data)
#we train the synthesizer on the real data, and then we can sample from it to generate synthetic data
#evaluer le temps pour synthetiser la donnée

start_time = time.time()
synthetic_data = synthesizer.sample(num_rows=100)
end_time = time.time()
print(synthetic_data.head())
print(f"Temps pour générer les données synthétiques : {end_time - start_time:.2f} secondes")


#evaluate synthetic data
print("\n--- Diagnostic Report ---")
diagnostic=run_diagnostic(real_data, synthetic_data, metadata)


#evaluate data quality
print("\n--- Quality Report ---")
quality_report = evaluate_quality(real_data, synthetic_data, metadata)


# python3 sdv_tests.py
# C:\Users\bourg\OneDrive\Bureau\HTKC\sdv\sdv_tests.py:3: FutureWarning: The evaluation functions are now accessible via the 'sdv.evaluation' module.
#   from sdv.evaluation.single_table import run_diagnostic, evaluate_quality
#                guest_email  has_rewards room_type  ...  room_rate                                    billing_address   credit_card_number
# 0  michaelsanders@shaw.net        False     BASIC  ...     131.23        49380 Rivers Street\nSpencerville, AK 68265  4075084747483975747
# 1        randy49@brown.biz        False     BASIC  ...     114.43          88394 Boyle Meadows\nConleyberg, TN 22063      180072822063468
# 2    webermelissa@neal.com         True    DELUXE  ...     368.33  0323 Lisa Station Apt. 208\nPort Thomas, LA 82585       38983476971380
# 3          gsims@terry.com        False     BASIC  ...     115.61          77 Massachusetts Ave\nCambridge, MA 02139     4969551998845740
# 4        misty33@smith.biz        False     BASIC  ...     122.41             1234 Corporate Drive\nBoston, MA 02116     3558512986488983

# [5 rows x 9 columns]
#                     guest_email  has_rewards  ...                                    billing_address   credit_card_number
# 0         dsullivan@example.net        False  ...   90469 Karla Knolls Apt. 781\nSusanberg, CA 70033     5161033759518983
# 1          steven59@example.org        False  ...     6108 Carla Ports Apt. 116\nPort Evan, MI 71694  4133047413145475690
# 2         brandon15@example.net        False  ...  86709 Jeremy Manors Apt. 786\nPort Garychester...        4977328103788
# 3  humphreyjennifer@example.net        False  ...            8906 Bobby Trail\nEast Sandra, NY 43986     3524946844839485
# 4       joshuabrown@example.net        False  ...       732 Dennis Lane\nPort Nicholasstad, DE 49786  4446905799576890978

# [5 rows x 9 columns]
# Temps pour générer les données synthétiques : 0.21 secondes

# --- Diagnostic Report ---
# Generating report ...

# (1/3) Evaluating Data Validity: |███████████████████████████████████████████████████████████████████| 9/9 [00:00<00:00, 576.31it/s]|
# Data Validity Score: 100.0%

# (2/3) Evaluating Data Structure: |██████████████████████████████████████████████████████████████████| 1/1 [00:00<00:00, 123.18it/s]|
# Data Structure Score: 100.0%

# (3/3) Evaluating Relationship Validity: N/A
# This property does not apply to single-table data.

# Overall Score (Average): 100.0%


# --- Quality Report ---
# Generating report ...

# (1/4) Evaluating Column Shapes: |███████████████████████████████████████████████████████████████████| 9/9 [00:00<00:00, 569.93it/s]|
# Column Shapes Score: 87.48%

# (2/4) Evaluating Column Pair Trends: |████████████████████████████████████████████████████████████| 36/36 [00:00<00:00, 266.24it/s]|
# Column Pair Trends Score: 79.93%

# (3/4) Evaluating Cardinality: N/A
# This property does not apply to single-table data.

# (4/4) Evaluating Intertable Trends: N/A
# This property does not apply to single-table data.

# Overall Score (Average): 83.7%