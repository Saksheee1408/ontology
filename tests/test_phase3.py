import pytest
from src.shared.models import RelationSignal, EntitySignal, SemanticIntent, ContextSignal
from src.milestone2.semantic_interpreter import SemanticInterpreter

def test_interpret_skill():
    interpreter = SemanticInterpreter()
    rel = RelationSignal(id="R1", from_entity="E1", to_entity="E2", raw_signal="skilled in", source_sentence="S1")
    e1 = EntitySignal(id="E1", label="Alice", type="PERSON")
    e2 = EntitySignal(id="E2", label="Python", type="Concept")
    result = interpreter.interpret(rel, [e1, e2], [])
    assert result.semantic_intent == SemanticIntent.SKILL
    assert result.proposed_relation == "hasSkill"

def test_interpret_org_structure():
    interpreter = SemanticInterpreter()
    rel = RelationSignal(id="R1", from_entity="E1", to_entity="E2", raw_signal="subsidiary of", source_sentence="S1")
    e1 = EntitySignal(id="E1", label="Alpha", type="ORG")
    e2 = EntitySignal(id="E2", label="BetaCorp", type="ORG")
    result = interpreter.interpret(rel, [e1, e2], [])
    assert result.semantic_intent == SemanticIntent.ORGANIZATIONAL_STRUCTURE
    assert result.proposed_relation == "partOf"

def test_interpret_metric():
    interpreter = SemanticInterpreter()
    rel = RelationSignal(id="R1", from_entity="E1", to_entity="E2", raw_signal="generated", source_sentence="S1")
    e1 = EntitySignal(id="E1", label="Q4", type="TIME")
    e2 = EntitySignal(id="E2", label="5M revenue", type="Concept")
    result = interpreter.interpret(rel, [e1, e2], [])
    assert result.semantic_intent == SemanticIntent.METRIC
    assert result.proposed_relation == "hasMetric"

if __name__ == "__main__":
    test_interpret_skill()
    test_interpret_org_structure()
    test_interpret_metric()
    print("Phase 3 Tests Passed")
