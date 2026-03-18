from src.milestone1.pipeline import SignalExtractionPipeline
import json

def save_m1():
    # 1. Read the full text
    try:
        with open("aurelia_full_text.txt", "r") as f:
            text = f.read()
    except FileNotFoundError:
        print("Error: aurelia_full_text.txt not found.")
        return

    # 2. Run M1 Pipeline (Signal Generation ONLY)
    print("Running Milestone 1 Pipeline on Aurelia text...")
    pipeline = SignalExtractionPipeline()
    result = pipeline.run(text, document_id="DOC_AURELIA_FULL")

    # 3. Save to JSON
    output_file = "aurelia_m1_output.json"
    with open(output_file, "w") as f:
        f.write(result.model_dump_json(indent=2))
    
    print(f"Success! M1 Output saved to: {output_file}")
    
    # 4. Print stats
    print(f"Entities Found: {len(result.entities)}")
    print(f"Relations Found: {len(result.relation_signals)}")

if __name__ == "__main__":
    save_m1()
