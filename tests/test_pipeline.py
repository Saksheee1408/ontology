import pytest
from src.milestone1.pipeline import SignalExtractionPipeline
from src.shared.models import SignalResponse

def test_pipeline_basic_svo():
    pipeline = SignalExtractionPipeline()
    text = "Alice leads Google."
    result = pipeline.run(text)
    
    assert isinstance(result, SignalResponse)
    assert len(result.entities) >= 2
    # Check for Alice and Google
    labels = [e.label for e in result.entities]
    assert "Alice" in labels
    assert "Google" in labels
    
    assert len(result.relation_signals) >= 1
    rel = result.relation_signals[0]
    # Spacy might behave differently on simple generic sentences vs the complex one
    # leads -> VERB.
    assert rel.raw_signal.strip() == "leads"

def test_pipeline_ambiguity_mock():
    pipeline = SignalExtractionPipeline()
    # forcing head logic by using the specific verb "heading"
    text = "Alice is heading the group."
    result = pipeline.run(text)
    
    found_norm = False
    for rel in result.relation_signals:
        if rel.raw_signal.startswith("heading"):
             if rel.normalized_signal == "leads":
                 found_norm = True
    
    assert found_norm
    print("All tests passed!")

if __name__ == "__main__":
    try:
        test_pipeline_basic_svo()
        test_pipeline_ambiguity_mock()
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Test failed: {e}")

