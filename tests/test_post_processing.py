import pytest
from src.shared.models import InterpretedRelation, EntitySignal, SemanticIntent
from src.milestone2.post_processing import PostProcessor

def test_fix_exit_relation():
    pp = PostProcessor()
    
    # CASE: Object is Date "March 2024"
    rel = InterpretedRelation(
        subject="Bob", 
        object="March 2024", 
        semantic_intent=SemanticIntent.EXIT,
        proposed_relation="leftOrganization",
        confidence=0.8,
        rationale="Left date",
        source_relation_id="R1"
    )
    
    entities = [
        EntitySignal(id="E1", label="Bob", type="PERSON"),
        EntitySignal(id="E2", label="March 2024", type="TIME"),
        EntitySignal(id="E3", label="Acme Corp", type="ORG")
    ]
    
    fixed = pp.process(rel, entities)
    
    assert fixed.object == "Acme Corp" # Should move to ORG
    assert "Date: March 2024" in fixed.rationale

def test_fix_metric_subject():
    pp = PostProcessor()
    
    # CASE: Subject is vague "three teams"
    rel = InterpretedRelation(
        subject="three teams", 
        object="10M Revenue", 
        semantic_intent=SemanticIntent.METRIC,
        proposed_relation="hasMetric",
        confidence=0.8,
        rationale="Revenue found",
        source_relation_id="R1"
    )
    
    entities = [
        EntitySignal(id="E1", label="three teams", type="Concept"),
        EntitySignal(id="E2", label="Sales team", type="Concept"), # Target keyword
        EntitySignal(id="E3", label="Company", type="ORG")
    ]
    
    fixed = pp.process(rel, entities)
    
    assert fixed.subject == "Sales team" # Priority 1

def test_fix_metric_subject_fallback():
    pp = PostProcessor()
    
    # CASE: No specific team, fallback to ORG
    rel = InterpretedRelation(
        subject="it", 
        object="Profit", 
        semantic_intent=SemanticIntent.METRIC,
        proposed_relation="hasMetric",
        confidence=0.8,
        rationale="Profit found",
        source_relation_id="R1"
    )
    
    entities = [
        EntitySignal(id="E1", label="GlobalCorp", type="ORG")
    ]
    
    fixed = pp.process(rel, entities)
    
    assert fixed.subject == "GlobalCorp" # Priority 2

if __name__ == "__main__":
    test_fix_exit_relation()
    test_fix_metric_subject()
    test_fix_metric_subject_fallback()
    print("Post-Processing Tests Passed")
