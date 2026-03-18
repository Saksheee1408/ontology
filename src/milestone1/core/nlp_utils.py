import spacy
from typing import Dict, Any, List

# Global variable to hold the loaded model
_nlp = None

def load_nlp_model(model_name: str = "en_core_web_sm"):
    """
    Loads the Spacy NLP model.
    """
    global _nlp
    if _nlp is None:
        try:
            _nlp = spacy.load(model_name)
        except OSError:
            print(f"Model '{model_name}' not found. Downloading...")
            from spacy.cli import download
            download(model_name)
            _nlp = spacy.load(model_name)
    return _nlp

def process_text(text: str) -> spacy.tokens.Doc:
    """
    Process text with Spacy pipeline.
    """
    nlp = load_nlp_model()
    return nlp(text)

def get_sentence_details(doc: spacy.tokens.Doc) -> List[Dict[str, Any]]:
    """
    Extracts sentence details similar to the 'Intermediate Output' spec.
    """
    sentences = []
    for i, sent in enumerate(doc.sents):
        sent_id = f"S{i+1}"
        tokens = [token.text for token in sent]
        
        # simplified dependency view
        dependencies = {}
        for token in sent:
            if token.dep_ in ("nsubj", "nsubjpass"):
                dependencies["subject"] = token.text
            if token.dep_ == "ROOT":
                 dependencies["verb"] = token.lemma_ # store lemma for verb
            if token.dep_ in ("dobj", "pobj"):
                 dependencies["object"] = token.text

        sentences.append({
            "sentence_id": sent_id,
            "text": sent.text,
            "tokens": tokens,
            "dependencies_summary": dependencies
        })
    return sentences
