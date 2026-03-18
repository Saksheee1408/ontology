from typing import List, Dict, Any
from transformers import pipeline
from src.shared.models import RelationSignal, EntitySignal, InterpretedRelation, SemanticIntent

class HuggingFaceInterpreter:
    """
    Uses a Zero-Shot Classification Model (BART-Large-MNLI) to interpret relationship intents.
    This replaces heuristic rules with semantic understanding.
    """
    def __init__(self, model_name: str = "facebook/bart-large-mnli"):
        print(f"Loading Hugging Face Zero-Shot Model: {model_name}...")
        self.classifier = pipeline("zero-shot-classification", model=model_name)
        
        # Ontology Intents mapped to Natural Language Labels for the model
        self.intent_map = {
            "Employment": SemanticIntent.EMPLOYMENT,
            "Role Assignment": SemanticIntent.ROLE_ASSIGNMENT,
            "Management/Leadership": SemanticIntent.LEADERSHIP,
            "Project Assignment": SemanticIntent.PROJECT_ASSIGNMENT,
            "Skill Usage (Tool/Tech)": SemanticIntent.SKILL_ASSOCIATION,
            "Resignation/Exit": SemanticIntent.EXIT,
            "Location/Based In": SemanticIntent.LOCATION_ASSIGNMENT,
            "Acquisition/Merger": SemanticIntent.ACQUISITION,
            "Business Partnership": SemanticIntent.PARTNERSHIP,
            "Reporting To": SemanticIntent.REPORTING
        }
        self.labels = list(self.intent_map.keys())

    def interpret(self, relation: RelationSignal, entities: List[EntitySignal]) -> InterpretedRelation:
        # 1. Formulate Hypothesis
        # We classify the relation text itself, e.g., "works for", "lead by"
        text_to_classify = relation.raw_signal
        
        # 2. Add Context (Subject + Object)
        # "Alice works for Google" is better than just "works for"
        subj_label = "Unknown"
        obj_label = "Unknown"
        for ent in entities:
            if ent.id == relation.from_entity:
                subj_label = ent.label
            if ent.id == relation.to_entity:
                obj_label = ent.label
                
        sentence = f"{subj_label} {text_to_classify} {obj_label}"
        
        # 3. Predict
        try:
            result = self.classifier(sentence, self.labels, multi_label=False)
            
            top_label = result['labels'][0]
            top_score = result['scores'][0]
            
            intent = self.intent_map[top_label]
            
            # Threshold Check
            if top_score < 0.3:
                intent = SemanticIntent.UNKNOWN
                
            return InterpretedRelation(
                subject=subj_label,
                object=obj_label,
                semantic_intent=intent,
                proposed_relation=text_to_classify, # Keep original signal as trace
                confidence=top_score,
                rationale=f"Model Classified as '{top_label}' (Score: {top_score:.2f})",
                status="current", # TODO: Use another model for temporal status
                source_relation_id=relation.id
            )
            
        except Exception as e:
            print(f"Error in HF Interpretation: {e}")
            return InterpretedRelation(
                subject=subj_label,
                object=obj_label,
                semantic_intent=SemanticIntent.UNKNOWN,
                proposed_relation=text_to_classify,
                confidence=0.0,
                rationale="Model Error",
                status="current",
                source_relation_id=relation.id
            )
