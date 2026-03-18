import spacy
from src.milestone1.extractors.entity_extraction import EntityExtractor
from src.milestone1.extractors.relation_extraction import RelationExtractor

def reproduce():
    nlp = spacy.load("en_core_web_sm")
    
    # Case 1: Phrasal Verb "stepped down"
    text_relation = "In December 2023, Kavya stepped down from her leadership role."
    doc_rel = nlp(text_relation)
    
    print("\n--- Relation Extraction ---")
    ee = EntityExtractor()
    ent_signals = ee.extract(doc_rel, "S1")
    
    re = RelationExtractor()
    rel_signals = re.extract(doc_rel, ent_signals, "S1")
    
    for r in rel_signals:
        print(f"Signal: '{r.raw_signal}' | {r.from_entity} -> {r.to_entity}")

    # Case 2: NER Consistency
    text_ner = "Kavya Nair is a Data Scientist. By 2022, Kavya became the lead."
    doc_ner = nlp(text_ner)
    
    print("\n--- Entity Extraction ---")
    ent_signals_ner = ee.extract(doc_ner, "S2")
    for e in ent_signals_ner:
        print(f"Entity: {e.label} [{e.type}]")

if __name__ == "__main__":
    reproduce()
