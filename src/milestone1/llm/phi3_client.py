from typing import List, Optional, Dict, Any
from src.shared.models import RelationSignal, EntitySignal, SemanticIntent

class Phi3Normalizer:
    def __init__(self, mode: str = "mock"):
        self.mode = mode

    SYSTEM_PROMPT = """You are a semantic interpreter for enterprise knowledge extraction.

Your task is to interpret linguistic signals extracted from text.
You must be cautious, explainable, and confidence-aware.

Rules you MUST follow:
1. Do NOT invent facts or entities.
2. Do NOT assume meaning if the signal is ambiguous.
3. Prefer low confidence over incorrect certainty.
4. Use semantic intent categories, not rigid ontologies.
5. Always explain your reasoning briefly.
6. Output MUST be valid JSON only."""

    USER_PROMPT_TEMPLATE = """You are given a structured signal extracted from text.

Interpret the semantic meaning of this signal.

Input:
- subject: {subject}
- raw_signal: {raw_signal}
- object: {object}
- context:
  - tense: {tense}
  - negated: {negated}
  - modality: {modality}
  - temporal_info: {temporal_info}

Your task:
1. Identify the most appropriate semantic intent.
2. Propose a relation name that reflects the meaning.
3. Assign a confidence score between 0 and 1.
4. Provide a short rationale (1 sentence).

Allowed semantic intent examples (not exhaustive):
- Exit
- Employment
- Leadership
- RoleAssignment
- SkillAssociation
- Leadership
- Employment
- TeamMembership
- Exit
- Metric
- ReportingLine
- Unknown

Important:
- If the signal describes a role or designation, use RoleAssignment.
- If the signal describes a departure, use Exit.
- If the signal describes who someone reports to, use ReportingLine.
- If the signal is unclear or indirect (e.g., "collaborate"), use Unknown with low confidence.
- Temporal or modal uncertainty must lower confidence.

Output format (JSON only):
{{
  "semantic_intent": "...",
  "proposed_relation": "...",
  "confidence": <float>,
  "rationale": "..."
}}"""

    def normalize(self, relation: RelationSignal, entities: List[EntitySignal]) -> str:
        """
        Legacy mock normalization for M1.
        """
        if self.mode == "mock":
            if relation.raw_signal == "heading":
                return "leads"
            return relation.raw_signal
        return relation.raw_signal

    def interpret_signal(self, relation: RelationSignal, entities: List[EntitySignal], context: Any = None) -> Dict[str, Any]:
        """
        Interprets the signal to produce semantic intent and rationale.
        """
        # Prepare context values for prompt construction
        ctx_dict = {
            "tense": "present",
            "negated": "false",
            "modality": "null",
            "temporal_info": "null"
        }
        if context:
            ctx_dict["tense"] = context.tense or "present"
            ctx_dict["negated"] = str(context.negated).lower()
            ctx_dict["modality"] = context.modality or "null"
            # temporal_info placeholder
        
        # Resolve entity labels for prompt
        subj_label = "Unknown"
        obj_label = "Unknown"
        for ent in entities:
             if ent.id == relation.from_entity: subj_label = ent.label
             if ent.id == relation.to_entity: obj_label = ent.label

        # Construct Prompt (for real implementation usage)
        prompt = self.USER_PROMPT_TEMPLATE.format(
            subject=subj_label,
            raw_signal=relation.raw_signal,
            object=obj_label,
            **ctx_dict
        )

        if self.mode == "mock":
            raw = relation.raw_signal.lower()
            
            # --- Leadership (Past/Present) ---
            if any(x in raw for x in ["heading", "head", "leads", "lead", "led"]):
                return {
                    "semantic_intent": SemanticIntent.LEADERSHIP,
                    "proposed_relation": "led" if "led" in raw else "leads",
                    "confidence": 0.95 if "led" in raw else 0.95, # High confidence for explicit verbs
                    "rationale": "Explicit leadership verb used."
                }
            
            # --- Role Assignment ---
            if any(x in raw for x in ["works as", "serves as", "acts as", "is a", "position of"]):
                return {
                    "semantic_intent": SemanticIntent.ROLE_ASSIGNMENT,
                    "proposed_relation": "hasRole",
                    "confidence": 0.85,
                    "rationale": "Explicit role mentioned."
                }

            # --- Employment ---
            if any(x in raw for x in ["works at", "employed by", "works in"]):
                # "works in" could be TeamMembership if object is a Team, or Employment if Org
                # For mock simplicity, let's assume Employment if it contains "works"
                # But strict check: "works in the ... team" -> TeamMembership
                if "team" in obj_label.lower():
                     return {
                        "semantic_intent": SemanticIntent.TEAM_MEMBERSHIP,
                        "proposed_relation": "memberOf",
                        "confidence": 0.90,
                        "rationale": "Indicates membership in a team."
                    }
                return {
                    "semantic_intent": SemanticIntent.EMPLOYMENT,
                    "proposed_relation": "employedBy",
                    "confidence": 0.90,
                    "rationale": "Direct employment statement."
                }

            # --- Exit ---
            if any(x in raw for x in ["left", "resigned", "departed"]):
                return {
                    "semantic_intent": SemanticIntent.EXIT,
                    "proposed_relation": "leftOrganization",
                    "confidence": 0.90,
                    "rationale": "Explicit resignation or departure event."
                }
            
            # --- Skills ---
            if any(x in raw for x in ["skilled in", "expert in", "knows", "proficient in", "skills in", "has skills", "specializes in", "specializes"]):
                 return {
                    "semantic_intent": SemanticIntent.SKILL_ASSOCIATION,
                    "proposed_relation": "hasSkill",
                    "confidence": 0.90,
                    "rationale": "Explicit skill listing."
                }

            # --- Reporting Line ---
            if any(x in raw for x in ["reports to", "reporting to", "managed by"]):
                 return {
                    "semantic_intent": SemanticIntent.REPORTING_LINE,
                    "proposed_relation": "reportsTo",
                    "confidence": 0.75,
                    "rationale": "Current reporting structure mentioned."
                }
            
            # --- Metrics ---
            if any(x in raw for x in ["revenue", "profit", "generated", "totaled"]):
                 return {
                    "semantic_intent": SemanticIntent.METRIC,
                    "proposed_relation": "hasMetric",
                    "confidence": 0.80,
                    "rationale": "Describes a quantifiable business metric."
                }
            
            # --- Ambiguous / Collaboration ---
            if "collaborate" in raw:
                return {
                    "semantic_intent": SemanticIntent.UNKNOWN,
                    "proposed_relation": "relatedTo",
                    "confidence": 0.3,
                    "rationale": "Collaboration is mentioned but no concrete structure or role is specified."
                }
            
            # --- Type Definition (Is-A) ---
            # "Docker is a Containerization", "Python is a Language"
            if any(x in raw for x in ["is a ", "is an ", " is a", " is an", "type of", "kind of"]) or raw.strip() == "is":
                 # Check if it's not a Role (Role handled above).
                 # If we are here, and it matches "is a", it's likely a Definition.
                 return {
                    "semantic_intent": SemanticIntent.TYPE_DEFINITION,
                    "proposed_relation": "isA",
                    "confidence": 0.85,
                    "rationale": "Ontological definition detected."
                }

            # Fallback for generic verbs in Mock Mode
            # If we have a verb, we should trust it's a relation.
            return {
                "semantic_intent": "GeneralRelation", # Use string if not in Enum, or add to Enum
                "proposed_relation": raw.split()[0], # Use the verb itself
                "confidence": 0.6,
                "rationale": "Generic action detected."
            }
        
        # Real Phi-3 call would go here
        return {}
