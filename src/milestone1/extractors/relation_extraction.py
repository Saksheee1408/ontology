from typing import List, Dict, Any
import spacy
from src.shared.models import RelationSignal, EntitySignal

class RelationExtractor:
    def __init__(self):
        self.relation_count = 0

    def extract(self, doc: spacy.tokens.Doc, entities: List[EntitySignal], sentence_id: str, history: List[EntitySignal] = []) -> List[RelationSignal]:
        relations = []
        for token in doc:
            if token.pos_ in ("VERB", "AUX"):
                subj = None
                potential_objects = [] # List of (connector, token)
                
                # 1. Find Subject and potential objects
                for child in token.children:
                    if child.dep_ in ("nsubj", "nsubjpass"):
                        subj = child
                    elif child.dep_ in ("dobj", "attr", "acomp"):
                        potential_objects.append(("", child))
                        
                        # Noun-mediated check (e.g., "has skills in Java")
                        # Look for 'prep' children of this object
                        for grandchild in child.children:
                            if grandchild.dep_ == "prep":
                                for greatgrandchild in grandchild.children:
                                    if greatgrandchild.dep_ == "pobj":
                                        # Signal: "verb + obj + prep" e.g., "has skills in"
                                        connector = f" {child.text} {grandchild.text}"
                                        potential_objects.append((connector, greatgrandchild))

                    elif child.dep_ in ("prep", "agent"): 
                         # Verb-attached preposition (e.g., "works at Google")
                         for grandchild in child.children:
                             if grandchild.dep_ == "pobj":
                                 connector = f" {child.text}"
                                 potential_objects.append((connector, grandchild))
                
                if subj and potential_objects:
                    local_entities = [e for e in entities if e.source_sentence == sentence_id]
                    search_scope = local_entities if local_entities else entities
                    
                    # --- COREFERENCE LOGIC ---
                    subj_ent = None
                    if subj.pos_ == "PRON":
                        # Attempt to resolve "He", "She", "It", "They"
                        subj_ent = self._resolve_coreference(subj, history, sentence_id)
                    else:
                        subj_ent = self._find_entity_for_token(subj, search_scope)
                    
                    if subj_ent:
                         for connector, obj_token in potential_objects:
                            # Object resolution usually local
                            obj_ent = self._find_entity_for_token(obj_token, search_scope)
                            if obj_ent:
                                self.relation_count += 1
                                r_id = f"R{self.relation_count}"
                                
                                # Check for phrasal verb particle (e.g., "stepped down") inside the loop or logic as needed
                                # Re-purposing user logic if present, assuming logic above
                                verb_phrase = token.text
                                for child in token.children:
                                    if child.dep_ in ("prt", "advmod") and child.text.lower() in ("down", "up", "out", "on", "off", "in"):
                                        verb_phrase = f"{token.text} {child.text}"
                                        break
                                
                                raw_signal = f"{verb_phrase}{connector}"
                                
                                rel = RelationSignal(
                                    id=r_id,
                                    from_entity=subj_ent.id,
                                    to_entity=obj_ent.id,
                                    raw_signal=raw_signal.strip(),
                                    source_sentence=sentence_id
                                )
                                relations.append(rel)
        return relations

    def _resolve_coreference(self, token, history: List[EntitySignal], current_sentence_id: str) -> EntitySignal:
        """
        Resolves pronouns to the nearest valid entity in history.
        """
        text = token.text.lower()
        
        # Define target types
        target_types = []
        if text in ["he", "him", "his"]:
            target_types = ["PERSON"]
        elif text in ["she", "her", "hers"]:
            target_types = ["PERSON"]
        elif text in ["it", "its"]:
            target_types = ["ORG", "Team", "Organization", "Concept"] 
        elif text in ["they", "them", "their"]:
             target_types = ["ORG", "Team", "Organization", "PERSON"]
        
        if not target_types:
            return None

        # Iterate BACKWARDS through history
        for ent in reversed(history):
            # Skip entities from the current sentence to avoid self-loops or forward references
            # (e.g. "It expects growth" -> "It" shouldn't resolve to "growth")
            # This sacrifices intra-sentence coreference (e.g. "Mark said he...") for robustness.
            if ent.source_sentence == current_sentence_id:
                continue
                
            if ent.type in target_types:
                return ent
                
        return None

    def _find_entity_for_token(self, token, entities: List[EntitySignal]) -> EntitySignal:
        # Heuristic: Find entity that matches the token text.
        # Problem: 'team' is in 'Backend Engineering team' and 'Data Analytics team'.
        # Solution: 
        # 1. Prefer entities where the token IS the label (exact match).
        # 2. Prefer entities that contain the token, but prioritize those where the token is the 'head' 
        #    of the entity - hard to know without spans.
        # 3. Simple hack: Prioritize entities whose label length is closest to token length? 
        #    No, 'team' -> 'The Sales team'.
        # 4. Check if token text is a distinct word in the label.
        
        matches = []
        for ent in entities:
            # Check for word boundary or exact match
            # "Sales team" contains "team". "Sales" does not.
            if token.text in ent.label.split(): # Split checks for whole words
                 matches.append(ent)
            elif token.text == ent.label:
                 matches.append(ent)
            elif token.text in ent.label: # Fallback for partials
                 matches.append(ent)

        if not matches:
            return None

        # Sort matches by relevance?
        # If I have 'Backend Engineering team' and 'Data Analytics team'.
        # And my token is 'team' for proper context... actually Spacy token 'team' 
        # belongs to one of these phrases in the sentence.
        # But M1 extract passes ALL entities from the Document?
        # If 'entities' list is ordered by appearance, checking the *last* seen entity 
        # relative to token index would be best. But I don't have token index of entity.
        # I only have text.
        
        # PROXY: Use the match with the LONGEST label to be more specific?
        # "Data Analytics team" (specific) > "the team" (generic).
        # "Sales team" > "Sales".
        # This reduces "vague" entity linking.
        
        matches.sort(key=lambda x: len(x.label), reverse=True)
        return matches[0]

def check_ambiguity(relation: RelationSignal) -> bool:
    """
    Returns True if the relation needs semantic interpretation (Phi-3).
    """
    # Example logic: if verb is 'represents' or 'is', maybe ambiguous
    ambiguous_keywords = ["represents", "is", "constitutes", "means"]
    if any(k in relation.raw_signal.lower() for k in ambiguous_keywords):
        return True
    
    # Check for abstract verbs or generic terms
    return False
