import pytest
from src.shared.models import RelationSignal, EntitySignal, SemanticIntent
from src.milestone2.semantic_interpreter import SemanticInterpreter

def test_interpret_role_assignment():
    interpreter = SemanticInterpreter()
    rel = RelationSignal(
        id="R1", from_entity="E1", to_entity="E2", 
        raw_signal="works as", source_sentence="S1"
    )
    e1 = EntitySignal(id="E1", label="Bob", type="PERSON")
    e2 = EntitySignal(id="E2", label="Backend Developer", type="Concept")
    
    result = interpreter.interpret(rel, [e1, e2], [])
    
    assert result.semantic_intent == "RoleAssignment"
    assert result.proposed_relation == "hasRole"
    assert result.confidence == 0.75
    assert "professional role" in result.rationale

if __name__ == "__main__":
    test_interpret_role_assignment()
    print("Role Assignment Test Passed")
