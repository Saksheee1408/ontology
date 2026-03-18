import re
from typing import List, Optional
from src.shared.models import InterpretedRelation, EntitySignal, SemanticIntent

class PostProcessor:
    def process(self, relation: InterpretedRelation, entities: List[EntitySignal]) -> InterpretedRelation:
        """
        Applies a sequence of post-processing rules.
        """
        # Rule 1: Type Compatibility (Soft check, downgrades confidence)
        relation = self._check_semantic_compatibility(relation, entities)
        
        # Rule: M1 Corrections (Exit, Metric)
        # Check semantic intent before calling corrections to save calc
        if relation.semantic_intent == SemanticIntent.EXIT:
             relation = self._fix_exit_relation(relation, entities)
        elif relation.semantic_intent == SemanticIntent.METRIC:
             relation = self._fix_metric_subject(relation, entities)
        
        return relation # Filtering and Consolidation happen at list level in Pipeline

    def _check_semantic_compatibility(self, relation: InterpretedRelation, entities: List[EntitySignal]) -> InterpretedRelation:
        """
        Rule 1: Enforce Semantic Compatibility
        """
        subj_ent = self._find_entity_by_label(entities, relation.subject)
        if not subj_ent: return relation
        
        stype = subj_ent.type
        intent = relation.semantic_intent
        
        # Metric -> ID/Team/Org
        if intent == SemanticIntent.METRIC:
            if stype not in ["ORG", "Concept"]: # Concept often used for "The X Team"
                 # relation.confidence *= 0.5 # Downgrade
                 pass # M1 often has loose types, be careful. 
        
        # Exit/Role -> Person
        if intent in [SemanticIntent.EXIT, SemanticIntent.ROLE_ASSIGNMENT, SemanticIntent.LEADERSHIP]:
             if stype == "ORG":
                 relation.confidence *= 0.5
                 relation.rationale += " (Warning: Subject type mismatch for intent)"
                 
        return relation

    def _fix_exit_relation(self, relation: InterpretedRelation, entities: List[EntitySignal]) -> InterpretedRelation:
        """
        Rule 1: Exit Slot Correction
        If object is a DATE, move it to context and find a proper ORG object.
        """
        if relation.semantic_intent != SemanticIntent.EXIT:
            return relation

        # Simple check if object looks like a date (e.g., "March 2024", "2023", "yesterday")
        if self._is_date(relation.object):
             date_val = relation.object
             relation.rationale += f" (Date: {date_val})"
             
             # Find nearest ORG
             org = self._find_nearest_entity_by_type(entities, "ORG")
             if org:
                 relation.object = org.label
             else:
                 relation.object = "UnknownOrganization"
                 
        return relation

    def _fix_metric_subject(self, relation: InterpretedRelation, entities: List[EntitySignal]) -> InterpretedRelation:
        """
        Rule 2: Metric Subject Refinement
        Metric should attach to specific team or Company, not vague "teams".
        """
        if relation.semantic_intent != SemanticIntent.METRIC:
            return relation

        # Priority 1: Explicit Team
        # We look for entities with specific team keywords as per enterprise logic
        specific_keywords = [
            "Sales team", "Marketing team", "Engineering team", "Product team", "Operations team", "Finance team",
            "Sales department", "Marketing department", "Engineering department", "Product department", "Operations department", "Finance department"
        ]
        team = self._find_entity_with_keyword(entities, specific_keywords, "Concept") 
        
        # Only overwrite if current subject is generic or unknown
        is_generic = any(g == relation.subject.lower() for g in ["team", "department", "organization", "company", "the team", "the department"])
        # Or if subject is "UnknownOrganization"
        
        if not is_generic and "department" in relation.subject.lower():
             return relation # Assume correct if it has "Sales department"

        if team:
            relation.subject = team.label
            return relation

        # Priority 2: Fallback ORG
        org = self._find_nearest_entity_by_type(entities, "ORG")
        if org:
             relation.subject = org.label
             
        return relation

    def _is_date(self, text: str) -> bool:
        date_patterns = [
            r"\b(19|20)\d{2}\b", # Year
            r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b", # Month Year
            r"\b\d{1,2}/\d{1,2}/\d{2,4}\b" # MM/DD/YYYY
        ]
        for pat in date_patterns:
            if re.search(pat, text, re.IGNORECASE):
                return True
        return False

    def _find_nearest_entity_by_type(self, entities: List[EntitySignal], type_code: str) -> Optional[EntitySignal]:
        for ent in entities:
            if ent.type == type_code:
                return ent
        return None

    def _find_entity_with_keyword(self, entities: List[EntitySignal], keywords: List[str], type_code: str = None) -> Optional[EntitySignal]:
        for ent in entities:
             if type_code and ent.type != type_code and ent.type != "ORG": # loose type check
                 continue
             for kw in keywords:
                 if kw.lower() in ent.label.lower():
                     return ent
        return None

    def _find_entity_by_label(self, entities: List[EntitySignal], label: str) -> Optional[EntitySignal]:
        for e in entities:
            if e.label == label: return e
        return None
