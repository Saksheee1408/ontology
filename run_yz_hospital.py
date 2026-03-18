import json
from src.milestone3.pipeline import OntologyPipeline

def run_yz():
    input_file = "d:\\ontology\\yz_hospital_input.txt"
    try:
        with open(input_file, "r") as f:
            text = f.read()
    except FileNotFoundError:
        print("Input file not found.")
        return

    print("=== Processing YZ Hospital Text (LLM Mode) ===")
    
    # Use Strict Mode (default) to match user's requested 'proper output' format
    pipeline = OntologyPipeline(mode="llm", domain_mode="strict")
    result = pipeline.run(text)
    
    schema = result["schema"]
    data = result["synthetic_data"]
    
    # Save results
    with open("d:\\ontology\\yz_schema.json", "w") as f:
        json.dump(schema, f, indent=2)
    with open("d:\\ontology\\yz_data.json", "w") as f:
        json.dump(data, f, indent=2)
    
    print(f"[SUCCESS] Generated {len(schema['node_types'])} Types and {len(data)} Instances.")
    print("Files saved: yz_schema.json, yz_data.json")

if __name__ == "__main__":
    run_yz()
