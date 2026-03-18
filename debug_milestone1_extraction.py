import os
import sys

sys.path.append(os.getcwd())

from src.milestone1.pipeline import SignalExtractionPipeline

def main():
    input_file = "yz_care_input.txt"
    
    print(f"Reading input from {input_file}...")
    try:
        with open(input_file, "r", encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        print(f"Error: File {input_file} not found.")
        return

    print("Running Milestone 1 Pipeline...")
    pipeline = SignalExtractionPipeline()
    result = pipeline.run(text)
    
    print(f"Extracted {len(result.entities)} entities.")
    print(f"Extracted {len(result.relation_signals)} raw relations.")
    
    if len(result.relation_signals) > 0:
        print("\nSample Relations:")
        for r in result.relation_signals[:10]:
            print(f"- {r.raw_signal} (From: {r.from_entity} -> To: {r.to_entity})")
    else:
        print("\nNO RAW RELATIONS EXTRACTED.")

if __name__ == "__main__":
    main()
