import sys
import os

# Add project root to sys.path to allow running directly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import argparse
from src.milestone1.pipeline import SignalExtractionPipeline

def main():
    parser = argparse.ArgumentParser(description="Text to Signal-Aware JSON")
    parser.add_argument("text", help="Input text to process")
    parser.add_argument("--doc_id", default="DOC_01", help="Document ID")
    parser.add_argument("--pretty", action="store_true", help="Pretty print JSON")
    parser.add_argument("--milestone", choices=["1", "2", "3"], default="1", help="Milestone to run")
    
    args = parser.parse_args()
    
    result = None
    if args.milestone == "1":
        from src.milestone1.pipeline import SignalExtractionPipeline
        pipeline = SignalExtractionPipeline()
        result = pipeline.run(args.text, args.doc_id)
    elif args.milestone == "2":
        from src.milestone2.pipeline import RefinementPipeline
        pipeline = RefinementPipeline()
        result = pipeline.run(args.text, args.doc_id)
    elif args.milestone == "3":
        from src.milestone3.pipeline import OntologyPipeline
        pipeline = OntologyPipeline()
        result = pipeline.run(args.text, args.doc_id)

    try:
        if isinstance(result, dict):
            # Milestone 3 returns a dict
            if args.pretty:
                print(json.dumps(result, indent=2))
            else:
                print(json.dumps(result))
        else:
            # Pydantic models (M1, M2)
            if args.pretty:
                print(result.model_dump_json(indent=2))
            else:
                print(result.model_dump_json())
            
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
