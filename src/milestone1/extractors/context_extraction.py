from typing import List, Dict, Any
import spacy
from src.shared.models import ContextSignal, RelationSignal

class ContextExtractor:
    def extract(self, doc: spacy.tokens.Doc, relations: List[RelationSignal]) -> List[ContextSignal]:
        context_signals = []
        
        # In a real impl, we would map relations back to the verb token.
        # For now, we iterate tokens and try to match the "raw_signal" verb.
        
        for rel in relations:
            verb_text = rel.raw_signal.split()[0] # naive assumption
            
            # Find token
            verb_token = None
            for token in doc:
                if token.text == verb_text:
                    verb_token = token
                    break
            
            if verb_token:
                tense = "present" # default
                if verb_token.tag_ in ("VBD", "VBN"):
                    tense = "past"
                elif verb_token.tag_ == "MD": # will
                    tense = "future"
                
                # Check children for negation
                negated = False
                modality = None
                
                for child in verb_token.children:
                    if child.dep_ == "neg":
                        negated = True
                    if child.tag_ == "MD":
                        modality = child.text
                
                context = ContextSignal(
                    relation_id=rel.id,
                    tense=tense,
                    negated=negated,
                    modality=modality
                )
                context_signals.append(context)
                
        return context_signals
