import scrubadub, scrubadub_spacy

text = "My name is Julie Bourgeais and My phone number is 212-555-5555; You can also contact me at this email address: julie.bourgeais@example.com. My date of birth is the 17-May-2001."
print("\n--- Texte original ---")
print(text)
scrubadub_detector = scrubadub.Scrubber()
scrubadub_detector.add_detector(scrubadub_spacy.detectors.SpacyEntityDetector)
scrubadub_detector.add_detector(scrubadub.detectors.DateOfBirthDetector)
anonymized_text = scrubadub_detector.clean(text)
print("\n--- Résultat anonymisé ---")
print(anonymized_text)

# python3 scru_test.py

# --- Texte original ---
# My name is Julie Bourgeais and My phone number is 212-555-5555; You can also contact me at this email address: julie.bourgeais@example.com. I was born the 17th of May.

# --- Résultat anonymisé ---
# My name is {{NAME}} and My phone number is {{PHONE}}; You can also contact me at this email address: {{EMAIL}}. I was born the 17th of May.



# --- Texte original ---
# My name is Julie Bourgeais and My phone number is 212-555-5555; You can also contact me at this email address: julie.bourgeais@example.com. My date of birth is the 17-May-2001.

# --- Résultat anonymisé ---
# My name is {{NAME}} and My phone number is {{PHONE}}; You can also contact me at this email address: {{EMAIL}}. My date of birth is {{DATE_OF_BIRTH}}.