from typing import List
from src.shared.models import SignalResponse, RefinedSignalResponse, InterpretedRelation, SemanticIntent
from src.milestone1.pipeline import SignalExtractionPipeline
from src.milestone2.semantic_interpreter import SemanticInterpreter
from src.milestone2.post_processing import PostProcessor

class RefinementPipeline:
    def __init__(self):
        self.m1_pipeline = SignalExtractionPipeline()
        self.interpreter = SemanticInterpreter()
        self.post_processor = PostProcessor()

    def run(self, text: str, document_id: str = "DOC_01") -> RefinedSignalResponse:
        # 1. Run Milestone 1
        m1_result = self.m1_pipeline.run(text, document_id)
        
        interpreted_relations = []
            
        # 2. Interpret Relations
        interpreted_relations = []
        for rel in m1_result.relation_signals:
            # Interpret
            interpretation = self.interpreter.interpret(rel, m1_result.entities, m1_result.context_signals)
            
            # 3. Post-Processing Rules (Item-level)
            interpretation = self.post_processor.process(interpretation, m1_result.entities)
            
            interpreted_relations.append(interpretation)
            
        # 4. List-level Post-Processing (Consolidation & Filtering)
        final_relations = self._consolidate_and_filter(interpreted_relations)
                
        return RefinedSignalResponse(
            interpreted_relations=final_relations,
            entities=m1_result.entities
        )

    def _consolidate_and_filter(self, relations: List[InterpretedRelation]) -> List[InterpretedRelation]:
        """
        Rule 2: Event Consolidation (Merge Exits)
        Rule 4 & 6: Filtering (Low confidence, Unknown noise)
        """
        consolidated = []
        # Group by Subject to find duplicates
        exits = [r for r in relations if r.semantic_intent == SemanticIntent.EXIT]
        others = [r for r in relations if r.semantic_intent != SemanticIntent.EXIT]
        
        merged_exits = {} # Key: subject -> Relation
        for ex in exits:
            if ex.subject not in merged_exits:
                merged_exits[ex.subject] = ex
            else:
                # Merge logic: Append rationale/context, keep higher confidence?
                existing = merged_exits[ex.subject]
                # If new one has a date in rationale and existing doesn't, merge rationale.
                if "Date:" in ex.rationale and "Date:" not in existing.rationale:
                    existing.rationale += f"; {ex.rationale}"
                # Keep max confidence
                existing.confidence = max(existing.confidence, ex.confidence)
                
        for ex in merged_exits.values():
            consolidated.append(ex)
            
        consolidated.extend(others)
        
        # Filtering
        filtered = []
        for r in consolidated:
            # Rule 6: Confidence Threshold
            if r.confidence < 0.4:
                continue
                
            # Rule 4: Suppress Low-Value Unknowns
            if r.semantic_intent == SemanticIntent.UNKNOWN:
                if any(x in r.subject.lower() for x in ["multiple", "organization", "company"]):
                     continue
                if any(x in r.object.lower() for x in ["period", "reasons", "resignation"]):
                     continue
            
            filtered.append(r)
            
        return filtered
