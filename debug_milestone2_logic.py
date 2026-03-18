import os
import sys

sys.path.append(os.getcwd())

from src.shared.models import RelationSignal, EntitySignal, SemanticIntent
from src.milestone2.semantic_interpreter import SemanticInterpreter

def main():
    print("Initializing SemanticInterpreter...")
    interpreter = SemanticInterpreter(mode="huggingface")
    
    # Mock Entities
    entities = [
        EntitySignal(id="E57", label="the hospital", type="ORG", source_sentence="S1"),
        EntitySignal(id="E58", label="Python", type="Concept", source_sentence="S1")
    ]
    
    # Mock Relation
    relation = RelationSignal(
        id="R2",
        from_entity="E57",  # Hospital
        to_entity="E58",    # Python
        raw_signal="uses",
        source_sentence="S1"
    )
    
    print(f"Interpreting relation: '{relation.raw_signal}' between '{entities[0].label}' and '{entities[1].label}'")
    
    try:
        interpretation = interpreter.interpret(relation, entities, [])
        
        print("\n--- Interpretation Result ---")
        print(f"Subject: {interpretation.subject}")
        print(f"Object: {interpretation.object}")
        print(f"Semantic Intent: {interpretation.semantic_intent}")
        print(f"Confidence: {interpretation.confidence}")
        print(f"Rationale: {interpretation.rationale}")
        print(f"Proposed Relation: {interpretation.proposed_relation}")
        
    except Exception as e:
        print(f"Error during interpretation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
