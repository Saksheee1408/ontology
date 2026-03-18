import json
from src.milestone2.pipeline import RefinementPipeline
from src.milestone3.pipeline import OntologyPipeline

def run_verification():
    print("--- Starting Full Pipeline Verification (M2 & M3) ---")
    
    # 1. Load Text
    try:
        with open("aurelia_full_text.txt", "r") as f:
            text = f.read()
            print(f"Loaded text ({len(text)} chars)")
    except FileNotFoundError:
        print("Error: aurelia_full_text.txt not found.")
        return

    # 2. Run Milestone 2 (Semantic Interpretation)
    print("\n[Milestone 2] Running RefinementPipeline...")
    m2_pipeline = RefinementPipeline()
    m2_result = m2_pipeline.run(text, "DOC_AURELIA_FULL")
    
    # Save M2 Output
    m2_json = m2_result.model_dump(mode='json')
    with open("aurelia_m2_output.json", "w") as f:
        json.dump(m2_json, f, indent=2)
    print(f"M2 Output saved to 'aurelia_m2_output.json'")
    print(f"Interpreted Relations: {len(m2_result.interpreted_relations)}")

    # 3. Run Milestone 3 (Dynamic Schema & Data)
    print("\n[Milestone 3] Running OntologyPipeline...")
    m3_pipeline = OntologyPipeline()
    # Note: OntologyPipeline re-runs M2 internally in its current implementation. 
    # For now, we accept this cost to ensure correct integration, or we could modify it to take M2 result.
    # Looking at pipeline.py, it calls M2 run. So we just call run(text).
    m3_result = m3_pipeline.run(text, "DOC_AURELIA_FULL")
    
    # Save M3 Output
    with open("aurelia_m3_output.json", "w") as f:
        json.dump(m3_result, f, indent=2)
    print(f"M3 Output saved to 'aurelia_m3_output.json'")
    
    # Save Structured Final Output
    structured_json = m3_result.get("structured_output", {})
    with open("aurelia_final_formatted.json", "w") as f:
        json.dump(structured_json, f, indent=2)
    print(f"Final Structured Output saved to 'aurelia_final_formatted.json'")
    
    schema = m3_result.get("schema", {})
    data = m3_result.get("synthetic_data", [])
    
    print("\n--- Summary ---")
    print(f"Schema Entity Types: {len(schema.get('node_types', {}))}")
    print(f"Schema Relation Types: {len(schema.get('relation_types', []))}")
    print(f"Synthetic Instances: {len(data)}")
    print(f"Top-level Keys in Structured Output: {list(structured_json.keys())}")

if __name__ == "__main__":
    run_verification()
