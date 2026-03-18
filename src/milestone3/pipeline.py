from src.milestone2.pipeline import RefinementPipeline
from src.milestone3.schema_generator import DynamicSchemaGenerator
from src.milestone3.llm_schema_generator import LLMSchemaGenerator
from src.milestone3.data_populator import DataPopulator
from src.milestone3.output_formatter import StructuredOutputFormatter
from src.shared.models import DynamicSchema, SyntheticInstance, RefinedSignalResponse
from typing import Dict, Any

class OntologyPipeline:
    def __init__(self, mode: str = "heuristic", domain_mode: str = "strict"): # "heuristic" or "llm", "strict" or "universal"
        self.m2_pipeline = RefinementPipeline()
        if mode == "llm":
            self.schema_generator = LLMSchemaGenerator(mode="real", domain_mode=domain_mode) 
        else:
            self.schema_generator = DynamicSchemaGenerator()
        self.data_populator = DataPopulator()

    def run(self, text: str, document_id: str = "DOC_01") -> Dict[str, Any]:
        # 1. Get M2 Interpreted Signals
        m2_result: RefinedSignalResponse = self.m2_pipeline.run(text, document_id)
        
        # 2. Induce Schema
        schema = self.schema_generator.generate(m2_result.interpreted_relations, m2_result.entities)
        
        # 3. Populate Data
        # Check if Schema Generator already provided data (Rich Mode / Bypass)
        if isinstance(schema, dict) and "synthetic_data_bypass" in schema:
             # Convert dicts back to SyntheticInstance objects if needed, or just pass through
             # The formatter expects dicts or objects. Let's assume dicts for now but the return type hint says List[SyntheticInstance].
             # We should wrap them to keep type consistency or adjust.
             # For simplicity, we just use the raw dicts and update the return to handle it.
             data = [SyntheticInstance(**d) for d in schema["synthetic_data_bypass"]]
             # We also need a valid Schema object for the formatter, or it might crash.
             # If bypass is used, we might lack a schema. Construct a dummy one or use what's there.
             # The Mock returned 'version': '2.0', so we can wrap it.
             schema_obj = DynamicSchema(version="2.0", node_types={}, relationships={})
             if "inducted_schema" in schema:
                 schema_obj = schema["inducted_schema"]
             
             schema = schema_obj
        else:
             data = self.data_populator.populate(m2_result.interpreted_relations, schema, m2_result.entities)
        
        # 4. Format Output
        formatter = StructuredOutputFormatter()
        structured_output = formatter.format(data, schema)
        
        return {
            "schema": schema.model_dump(),
            "synthetic_data": [d.model_dump() for d in data],
            "structured_output": structured_output,
            "structured_output": structured_output,
            "entities": [e.model_dump() for e in m2_result.entities],
            "interpreted_relations": [r.model_dump() for r in m2_result.interpreted_relations],
            "metadata": {
                "source_doc": document_id,
                "relation_count": len(m2_result.interpreted_relations)
            }
        }
