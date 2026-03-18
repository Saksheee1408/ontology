import argparse
import json
import sys
from src.milestone1.pipeline import SignalExtractionPipeline
from src.milestone2.pipeline import RefinementPipeline
from src.milestone3.pipeline import OntologyPipeline

def main():
    parser = argparse.ArgumentParser(description="Ontology Generation CLI")
    parser.add_argument("--text", type=str, help="Input text to process")
    parser.add_argument("--milestone1", action="store_true", help="Print Milestone 1 output (Signal Extraction)")
    parser.add_argument("--milestone2", action="store_true", help="Print Milestone 2 output (Semantic Interpretation)")
    parser.add_argument("--milestone3", action="store_true", help="Print Milestone 3 output (Universal Rich Data)")
    
    args = parser.parse_args()
    
    if not args.text:
        print("Please provide text using --text '...'")
        return

    print(f"\n--- Processing Input ---\n")

    # Milestone 1
    if args.milestone1:
        print(">>> Milestone 1: Signal Extraction <<<")
        m1_pipe = SignalExtractionPipeline()
        m1_res = m1_pipe.run(args.text, "CLI_DOC")
        
        print("\n[Entities]")
        for e in m1_res.entities:
            print(f" - {e.label} [{e.type}]")
            
        print("\n[Relations]")
        for r in m1_res.relation_signals:
            print(f" - {r.from_entity} --{r.raw_signal}--> {r.to_entity}")

    # Milestone 2
    if args.milestone2:
        print("\n>>> Milestone 2: Semantic Interpretation <<<")
        m2_pipe = RefinementPipeline()
        m2_res = m2_pipe.run(args.text, "CLI_DOC")
        
        print("\n[Interpreted Relations]")
        for r in m2_res.interpreted_relations:
            # Pretty print: Subject --[RELATION]--Object (Intent)
            intent_val = r.semantic_intent.value if hasattr(r.semantic_intent, 'value') else r.semantic_intent
            print(f" - {r.subject} --[{r.proposed_relation}]--> {r.object} (Intent: {intent_val})")
            
    # Milestone 3 (includes M2)
    if args.milestone3:
        print("\n>>> Milestone 3: Universal Rich Mode <<<")
        # Universal Mode uses Heuristic Fallback if LLM is down
        pipeline = OntologyPipeline(mode="llm", domain_mode="universal")
        res = pipeline.run(args.text, "CLI_DOC")
        
        # Check for Rich Data
        rich_data = res.get("synthetic_data", [])
        
        print(json.dumps(rich_data, indent=2))
        
        if "inducted_schema" in res.get("schema", {}):
             print("\n[Schema Inducted]")
             print(json.dumps(res["schema"]["inducted_schema"], indent=2))

if __name__ == "__main__":
    main()
