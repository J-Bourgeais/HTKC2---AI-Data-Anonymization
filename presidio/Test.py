from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine

text="My name is Julie Bourgeais and My phone number is 212-555-5555"

# Set up the engine, loads the NLP module (spaCy model by default) 
# and other PII recognizers
analyzer = AnalyzerEngine()

# Call analyzer to get results
results = analyzer.analyze(text=text,
                           language='en')
print(results)

# Analyzer results are passed to the AnonymizerEngine for anonymization

anonymizer = AnonymizerEngine()

anonymized_text = anonymizer.anonymize(text=text,analyzer_results=results)

print(anonymized_text)


#Test

# python3 Test.py
# [type: PERSON, start: 11, end: 26, score: 0.85, type: PHONE_NUMBER, start: 50, end: 62, score: 0.75]
# text: My name is <PERSON> and My phone number is <PHONE_NUMBER>
# items:
# [
#     {'start': 43, 'end': 57, 'entity_type': 'PHONE_NUMBER', 'text': '<PHONE_NUMBER>', 'operator': 'replace'},
#     {'start': 11, 'end': 19, 'entity_type': 'PERSON', 'text': '<PERSON>', 'operator': 'replace'}
# ]
