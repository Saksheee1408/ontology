from typing import Dict, List
from src.shared.models import RelationSignal, EntitySignal, InterpretedRelation, SemanticIntent
from src.milestone2.groq_interpreter import GroqInterpreter

class SemanticInterpreter:
    def __init__(self, mode: str = "groq"):
        self.mode = mode
        if mode == "groq":
            self.engine = GroqInterpreter()
        else:
             # Keep fallback or legacy if needed, but defaulting to Groq
            self.engine = GroqInterpreter()

    def interpret(self, relation: RelationSignal, entities: List[EntitySignal], context_signals: List) -> InterpretedRelation:
        """
        Interprets a raw relation signal into a semantic intent.
        """
        # 1. Gather context (Simple matching)
        relevant_context = None
        for ctx in context_signals:
            if ctx.relation_id == relation.id:
                relevant_context = ctx
                break
        
        # 2. Interpret based on Mode
        # 2. Interpret based on Mode
        # Unified call since we standardized on GroqInterpreter for now
        interpretation = self.engine.interpret(relation, entities)

        # 3. Apply Temporal Context (Post-Interpretation)
        # The HF model handles intent, but we still need context for Status (History/Negation)
        if relevant_context:
            if relevant_context.tense == "past":
                interpretation.status = "historical"
            if relevant_context.negated:
                interpretation.status = "negated"

        return interpretation
