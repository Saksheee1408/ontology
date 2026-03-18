import json
from src.milestone3.pipeline import OntologyPipeline

def run_aurelia():
    input_file = "d:\\ontology\\aurelia_llm_input.txt"
    try:
        with open(input_file, "r") as f:
            text = f.read()
    except FileNotFoundError:
        print("Input file not found.")
        return

    print("=== Attempting Local LLM Generation ===")
    pipeline = OntologyPipeline(mode="llm")
    result = pipeline.run(text)
    
    schema = result["schema"]
    node_types = schema.get("node_types", {})
    
    # Check for success (More than the 3 mock types)
    if len(node_types) > 4:
        print(f"[SUCCESS] Local LLM generated {len(node_types)} types.")
        save_results(result, "llm")
    else:
        print(f"[WARNING] LLM returned only {len(node_types)} types (Likely Mock Fallback).")
        print("=== Falling back to Heuristic V2 Pipeline ===")
        
        pipeline_h = OntologyPipeline(mode="heuristic")
        result_h = pipeline_h.run(text)
        
        print(f"[SUCCESS] Heuristic Pipeline generated {len(result_h['schema']['node_types'])} types.")
        save_results(result_h, "heuristic")

def save_results(result, sfix):
    with open("d:\\ontology\\schema_final.json", "w") as f:
        json.dump(result["schema"], f, indent=2)
    with open("d:\\ontology\\data_final.json", "w") as f:
        json.dump(result["synthetic_data"], f, indent=2)
    print(f"Saved to schema_final.json and data_final.json (Source: {sfix})")

if __name__ == "__main__":
    run_aurelia()
