import json
from src.milestone1.pipeline import SignalExtractionPipeline

def process_full_text():
    try:
        with open("aurelia_full_text.txt", "r") as f:
            text = f.read()
    except FileNotFoundError:
        print("Error: aurelia_full_text.txt not found. Run generate_full_text.py first.")
        return

    print(f"Processing text of length {len(text)}...")
    pipeline = SignalExtractionPipeline()
    result = pipeline.run(text, document_id="DOC_AURELIA_FULL")
    
    # Convert to dictionary/json
    output_json = result.model_dump(mode='json')
    
    with open("aurelia_full_output.json", "w") as f:
        json.dump(output_json, f, indent=2)
    
    print("Output saved to aurelia_full_output.json")
    print(f"Entities found: {len(result.entities)}")
    print(f"Relations found: {len(result.relation_signals)}")

if __name__ == "__main__":
    process_full_text()
