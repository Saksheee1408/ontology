import os
import json
import sys

# Ensure src is in path
sys.path.append(os.getcwd())

from src.milestone2.pipeline import RefinementPipeline

def main():
    input_file = "yz_care_input.txt"
    output_file = "MILESGTONE2 OUTPUT.JSON"
    
    print(f"Reading input from {input_file}...")
    try:
        with open(input_file, "r", encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        print(f"Error: File {input_file} not found.")
        return

    print("Initializing RefinementPipeline...")
    pipeline = RefinementPipeline()
    
    print("Running pipeline...")
    # Using a dummy document ID
    result = pipeline.run(text, document_id="DOC_AURELIA_TEST")
    
    print("Serializing result...")
    # Using model_dump_json from Pydantic v2 if available, else json()
    try:
        json_output = result.model_dump_json(indent=2)
    except AttributeError:
        # Fallback for older pydantic or if method name differs
        json_output = result.json(indent=2)
        
    print(f"Saving to {output_file}...")
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(json_output)
        
    print("Done.")

if __name__ == "__main__":
    main()
