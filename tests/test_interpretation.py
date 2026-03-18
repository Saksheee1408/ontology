import pytest
from src.shared.models import RelationSignal, EntitySignal, SemanticIntent, ContextSignal
from src.milestone2.semantic_interpreter import SemanticInterpreter

def test_interpret_leadership():
    interpreter = SemanticInterpreter()
    rel = RelationSignal(
        id="R1", from_entity="E1", to_entity="E2", 
        raw_signal="heading", source_sentence="S1"
    )
    e1 = EntitySignal(id="E1", label="Alice", type="PERSON")
    e2 = EntitySignal(id="E2", label="Group", type="ORG")
    
    result = interpreter.interpret(rel, [e1, e2], [])
    
    assert result.semantic_intent == SemanticIntent.LEADERSHIP
    assert result.proposed_relation == "leads"
    assert result.confidence > 0.9

def test_interpret_exit_historical():
    interpreter = SemanticInterpreter()
    rel = RelationSignal(
        id="R1", from_entity="E1", to_entity="E2", 
        raw_signal="left following", source_sentence="S1"
    )
    e1 = EntitySignal(id="E1", label="Bob", type="PERSON")
    e2 = EntitySignal(id="E2", label="Company X", type="ORG")
    
    ctx = ContextSignal(relation_id="R1", tense="past")
    
    result = interpreter.interpret(rel, [e1, e2], [ctx])
    
    # Mock Phi3 handled "left" -> Exit
    assert result.semantic_intent == SemanticIntent.EXIT
    assert result.proposed_relation == "leftOrganization"
    assert result.status == "historical"

if __name__ == "__main__":
    test_interpret_leadership()
    test_interpret_exit_historical()
    print("Interpretation Tests Passed")
