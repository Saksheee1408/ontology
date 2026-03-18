import json
from src.milestone3.pipeline import OntologyPipeline

def run_universal():
    text = "Mitochondria is the powerhouse of the Cell. The Nucleus contains DNA. Photosynthesis occurs in Chloroplasts."
    print(f"=== Testing Universal Mode with Biology Text ===\nInput: {text}")

    # Use default mode (Universal Rich)
    pipeline = OntologyPipeline(mode="llm", domain_mode="universal") 
    result = pipeline.run(text)
    
    # Check Result (Data is directly returned in this mode if schema gen is bypassed, 
    # but currently parser returns 'synthetic_data' inside result dict)
    # Note: If LLM returns just data, our pipeline might need adaptation. 
    # For now, let's see what we get.
    
    data = result.get("synthetic_data", [])
    print(f"\n[OUTPUT] Data Preview: {json.dumps(data, indent=2)[:500]}...") # Preview first 500 chars

    # Validate Nesting (Deep Object Detection)
    has_nesting = False
    str_data = json.dumps(data)
    if "organelles" in str_data or "function" in str_data:
         has_nesting = True

    if has_nesting:
        print("[PASS] Detected Rich Nesting (e.g., organelles/function).")
    else:
        print("[FAIL] Output looks flat.")
        
    # Save for inspection
    with open("d:\\ontology\\universal_rich.json", "w") as f:
        json.dump(data, f, indent=2)

if __name__ == "__main__":
    run_universal()
