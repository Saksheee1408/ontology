# Milestone 1: Text → Signal-Aware JSON (Detailed Implementation Plan)

---

## 1. Milestone Overview

**Milestone Name:** Text to Signal-Aware JSON  
**Purpose:** Convert unstructured text into a structured, explainable set of **signals** that represent potential entities, relationships, and context.

> This milestone focuses on *understanding* text, not confirming knowledge.

---

## 2. Objectives

- Extract **entity signals** from text
- Extract **candidate relation signals** using linguistic cues
- Capture **contextual signals** that influence meaning
- Produce a **deterministic, debuggable JSON output**
- Use **Phi-3 selectively** for semantic normalization

---

## 3. Input & Output Specification

### 3.1 Input

- Plain text (sentence / paragraph / document)
- Example:
  > Alice is heading the AI research group at Google.

### 3.2 Output

A **Signal-Aware JSON** containing:
- Entities
- Relation signals
- Context signals
- Metadata

---

## 4. Internal Architecture

```
Text Input
   ↓
Deterministic NLP Processing
   ↓
Entity Signal Extraction
   ↓
Candidate Relation Signal Extraction
   ↓
Ambiguity Detection
   ↓
Phi-3 Semantic Normalization (Conditional)
   ↓
Context Signal Extraction
   ↓
Signal Packaging (JSON)
```

---

## 5. Module-wise Implementation Plan

---

### 5.1 Deterministic NLP Processing

**Goal:** Create a stable linguistic foundation.

**Steps:**
- Sentence segmentation
- Tokenization
- Lemmatization
- POS tagging
- Dependency parsing

**Rationale:**
- Ensures repeatable behavior
- Reduces hallucination risk
- Enables debugging

**Intermediate Output (internal):**
```json
{
  "sentence_id": "S1",
  "tokens": ["Alice", "be", "head", "AI", "research", "group", "at", "Google"],
  "dependencies": {"subject": "Alice", "verb": "heading", "object": "group"}
}
```

---

### 5.2 Entity Signal Extraction

**Goal:** Identify candidate entities from text.

**Entity Types (minimal):**
- Person
- Organization
- Location
- Concept / Role

**Extraction Methods:**
- Named Entity Recognition (NER)
- Noun phrase chunking
- Capitalization & context cues

**Important Constraints:**
- No ontology classes
- No hierarchy
- No assumptions beyond text

**Output Example:**
```json
{
  "id": "E1",
  "label": "Alice",
  "type": "Person",
  "source_sentence": "S1"
}
```

---

### 5.3 Entity Normalization & ID Assignment

**Goal:** Maintain consistency across signals.

**Steps:**
- Normalize labels (case, whitespace)
- Assign unique IDs
- Track origin sentence

**Reason:**
- Prevents duplication
- Enables later merging

---

### 5.4 Candidate Relation Signal Extraction

**Goal:** Detect possible relationships using linguistic signals.

**Techniques:**
- Subject–Verb–Object patterns
- Dependency graph traversal
- Preposition analysis (at, of, in)

**Relation signals are hypotheses, not facts.**

**Raw Relation Signal Example:**
```json
{
  "id": "R1",
  "from": "E1",
  "to": "E2",
  "raw_verb": "heading",
  "preposition": "at",
  "signal_type": "relation_candidate",
  "sentence_id": "S1"
}
```

---

### 5.5 Ambiguity Detection Gate

**Goal:** Decide whether Phi-3 is required.

**Ambiguity Conditions:**
- Verb not in predefined relation list
- Abstract nouns (initiative, group, effort)
- Multiple verbs between same entities
- Metaphorical language

**Output Example:**
```json
{
  "relation_id": "R1",
  "requires_semantic_interpretation": true,
  "reason": "non-canonical verb: heading"
}
```

---

### 5.6 Phi-3 Semantic Normalization (Conditional)

**Purpose:** Normalize linguistic variation into canonical relation signals.

**Phi-3 Input:**
- Sentence
- Extracted entities
- Raw relation signal
- Allowed relation set

**Phi-3 Constraints:**
- Must not introduce new entities
- Must not invent facts
- Must return only classification

**Expected Output:**
```json
{
  "normalized_relation": "leads",
  "confidence_hint": "high"
}
```

---

### 5.7 Context Signal Extraction

**Goal:** Capture modifiers affecting meaning.

**Context Signals:**
- Verb tense
- Temporal markers (before, currently)
- Negation
- Modality (may, likely)

**Example:**
```json
{
  "relation_id": "R1",
  "tense": "present",
  "negated": false
}
```

---

### 5.8 Final Signal Packaging

**Final Output of Milestone 1:**

```json
{
  "metadata": {
    "document_id": "DOC_01",
    "domain": "general"
  },
  "entities": [
    {"id": "E1", "label": "Alice", "type": "Person"},
    {"id": "E2", "label": "Google", "type": "Organization"}
  ],
  "relation_signals": [
    {
      "id": "R1",
      "from": "E1",
      "to": "E2",
      "raw_signal": "heading",
      "normalized_signal": "leads",
      "confidence_hint": "high",
      "source_sentence": "S1"
    }
  ],
  "context_signals": [
    {
      "relation_id": "R1",
      "tense": "present"
    }
  ]
}
```

---

## 6. Validation Strategy

**Checks:**
- Entity correctness
- Logical relation hypotheses
- Phi-3 consistency
- JSON schema completeness

**Method:**
- 20–30 manually annotated sentences
- Error categorization
  - Missed entities
  - Over-extraction
  - Wrong normalization

---

## 7. Explicit Non-Goals of Milestone 1

- Ontology creation
- OWL / RDF
- Reasoning engines
- Knowledge confirmation

---

## 8. Milestone 1 Outcome

By the end of this milestone, the system will:
- Reliably convert text into structured semantic signals
- Provide explainable intermediate representation
- Prepare clean input for Milestone 2 (signal scoring & consolidation)

---

## 9. One-Line Summary

> **Milestone 1 extracts entity, relation, and context signals from text using deterministic NLP with selective Phi-3 assistance, producing an explainable signal-aware JSON.**

