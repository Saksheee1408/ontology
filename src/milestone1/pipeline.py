from typing import Dict, Any
from .core.nlp_utils import process_text
from .extractors.entity_extraction import EntityExtractor
from .extractors.relation_extraction import RelationExtractor, check_ambiguity
from .extractors.context_extraction import ContextExtractor
from .llm.phi3_client import Phi3Normalizer
from src.shared.models import SignalResponse, SignalMetadata

class SignalExtractionPipeline:
    def __init__(self):
        self.entity_extractor = EntityExtractor()
        self.relation_extractor = RelationExtractor()
        self.context_extractor = ContextExtractor()
        self.phi3 = Phi3Normalizer(mode="mock")

    def run(self, text: str, document_id: str = "DOC_01") -> SignalResponse:
        # 1. NLP Processing
        doc = process_text(text)
        
        all_entities = []
        all_relations = []
        all_contexts = []
        
        # Process per sentence to enforce context locality
        for i, sent in enumerate(doc.sents, 1):
            sentence_id = f"S{i}"
            
            # 2. Entity Extraction (Local)
            entities = self.entity_extractor.extract(sent, sentence_id)
            all_entities.extend(entities)
            
            # 3. Relation Extraction (Local scope checked internally, but needs history for coref)
            relations = self.relation_extractor.extract(sent, entities, sentence_id, all_entities)
            all_relations.extend(relations)
            
            # 4. Context Extraction (Local scope)
            context_signals = self.context_extractor.extract(sent, relations)
            all_contexts.extend(context_signals)
        
        # 5. Normalization (Optional M1 step)
        for rel in all_relations:
             if rel.raw_signal in ["heading", "head"]:
                 # We pass all entities for resolution if needed, or specific?
                 # Mock normalization doesn't use entities much.
                 rel.normalized_signal = self.phi3.normalize(rel, all_entities)

        # 6. Packaging
        return SignalResponse(
            metadata=SignalMetadata(document_id=document_id),
            entities=all_entities,
            relation_signals=all_relations,
            context_signals=all_contexts
        )
