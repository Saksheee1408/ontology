from typing import List, Dict, Any
import spacy
from src.shared.models import EntitySignal

class EntityExtractor:
    def __init__(self):
        self.entity_count = 0
    
    def extract(self, doc: spacy.tokens.Doc, sentence_id: str) -> List[EntitySignal]:
        entities = []
        
        # 1. Named Entities from Spacy
        for ent in doc.ents:
            self.entity_count += 1
            e_id = f"E{self.entity_count}"
            entity = EntitySignal(
                id=e_id,
                label=ent.text,
                type=ent.label_,
                source_sentence=sentence_id
            )
            entities.append(entity)
            
        # 2. Add Noun Chunks for Concepts
        # We need to avoid duplicates with NER.
        existing_labels = {e.label for e in entities}
        
        for chunk in doc.noun_chunks:
            # Clean chunk text
            chunk_text = chunk.text.strip()
            if chunk_text not in existing_labels:
                # Filter out pronouns
                if chunk.root.pos_ == "PRON":
                    continue

                # simplified filter: length > 1
                if len(chunk_text) > 1:
                    self.entity_count += 1
                    e_id = f"E{self.entity_count}"
                    entity = EntitySignal(
                        id=e_id,
                        label=chunk_text,
                        type="Concept",
                        source_sentence=sentence_id
                    )
                    entities.append(entity)
                    existing_labels.add(chunk_text)

        return self._refine_entity_types(entities)

    def _refine_entity_types(self, entities: List[EntitySignal]) -> List[EntitySignal]:
        """
        Refines entity types based on context.
        Rationale: Spacy often labels first names as ORG or GPE if context is ambiguous.
        Fix: If we have a full PERSON name (e.g. "Kavya Nair"), assume "Kavya" is also PERSON.
        """
        person_names = set()
        for e in entities:
            if e.type == "PERSON":
                person_names.add(e.label)
        
        # Build set of first/last names from full names
        name_parts = set()
        for name in person_names:
            parts = name.split()
            if len(parts) > 1:
                name_parts.update(parts)
        
        for e in entities:
            # If entity is NOT already PERSON, but matches a part of a known PERSON name
            if e.type != "PERSON" and e.label in name_parts:
                # Be conservative: Only if single word? Yes.
                if len(e.label.split()) == 1:
                    e.type = "PERSON"
            
            # Refine Roles
            role_keywords = [
                "developer", "engineer", "manager", "officer", "director", "lead", 
                "scientist", "consultant", "analyst", "administrator", "coordinator", 
                "specialist", "president", "vp", "head"
            ]
            
            # Check if any keyword matches the LAST word of the label (Head noun) 
            # e.g. "Senior Backend Engineer" -> "Engineer" matches.
            # strict check to avoid "Engineering Department" -> Role (Department is not a role keyword)
            last_word = e.label.split()[-1].lower()
            if last_word in role_keywords:
                e.type = "Role"
            # Support "VP of Sales" - check first word
            elif e.label.split()[0].lower() in ["vp", "head", "chief", "director"]:
                e.type = "Role"
                    
        return entities
