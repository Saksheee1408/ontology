# Milestone 2: Semantic Normalization & Signal Refinement

---

## 1. Purpose of Milestone 2

Milestone 2 builds directly on **Milestone 1 (Text → Signals)**.

While Milestone 1 captures **raw linguistic evidence**, Milestone 2 is responsible for:
- Interpreting those signals in a **controlled and explainable way**
- Converting surface-level expressions into **canonical semantic relations**
- Improving entity typing **without committing to a full ontology**

> This milestone answers the question:  
> **“What does this signal most likely mean?”**

---

## 2. What Milestone 2 Does (and Does NOT Do)

### ✅ Included
- Semantic normalization of relation signals
- Lightweight entity role classification (Person, Org, Team, Skill, Role)
- Confidence hint assignment
- Signal refinement without data loss

### ❌ Explicitly Excluded
- Ontology (OWL/RDF) generation
- Logical reasoning or inference chains
- Cross-document consolidation
- Hard fact assertions

---

## 3. Input to Milestone 2

Milestone 2 consumes the **JSON output of Milestone 1**.

### Input JSON (Example)
```json
{
  "entities": [
    {"id": "E1", "label": "Alice", "type": "PERSON"},
    {"id": "E2", "label": "Google", "type": "ORG"}
  ],
  "relation_signals": [
    {
      "id": "R1",
      "from_entity": "E1",
      "to_entity": "E2",
      "raw_signal": "works at"
    }
  ],
  "context_signals": [
    {"relation_id": "R1", "tense": "present", "negated": false}
  ]
}
```

---

## 4. Output of Milestone 2

Milestone 2 produces a **Refined Signal JSON**.

### Output JSON (Example)
```json
{
  "refined_relations": [
    {
      "subject": "Alice",
      "predicate": "worksAt",
      "object": "Google",
      "confidence_hint": "high",
      "source_relation_id": "R1"
    }
  ]
}
```

> ⚠️ Note: This is **still not ontology**, but ontology-ready.

---

## 5. Step-by-Step Implementation Plan

---

### Step 1: Canonical Relation Vocabulary

**Goal:** Define a controlled set of semantic relations.

Example canonical relations:
- worksAt
- leads
- memberOf
- hasRole
- hasSkill
- joins
- leaves

**Why:**
- Prevents free-form relation explosion
- Ensures consistency across documents

---

### Step 2: Raw Signal → Candidate Mapping

**Goal:** Map raw textual signals to candidate canonical relations.

Example mapping table:

| Raw Signal | Candidate Canonical Relations |
|----------|-------------------------------|
| works at | worksAt |
| employed by | worksAt |
| heads | leads |
| led by | leads |
| works as | hasRole |
| skilled in | hasSkill |

This mapping can be:
- Rule-based (initially)
- Assisted by Phi-3 for ambiguity resolution

---

### Step 3: Controlled LLM Assistance (Phi-3)

**Goal:** Resolve ambiguous mappings **without hallucination**.

**Phi-3 is used ONLY for:**
- Choosing among predefined canonical relations
- Assigning confidence hints

**Strict constraints:**
- No new entities
- No new relations
- No ontology classes

**Prompt Template (Conceptual)**
```
Given:
- raw_signal: "heads at"
- subject: Alice (PERSON)
- object: Google (ORG)
- allowed_relations: [worksAt, leads, memberOf]

Choose the best relation and give confidence.
```

---

### Step 4: Context-Aware Refinement

**Goal:** Adjust interpretation using context signals.

Examples:
- If `negated = true` → reduce confidence
- If `modality = may` → mark as tentative
- If `tense = past` → mark as historical

Context never changes meaning, only **confidence**.

---

### Step 5: Entity Role Refinement (Lightweight)

**Goal:** Improve entity typing where possible.

Examples:
- "backend developer" → Role
- "AI research team" → Team
- "Java" → Skill

Rules used:
- Lexical cues
- Phrase patterns
- No deep inference

---

### Step 6: Refined Signal Generation

**Goal:** Produce a clean, explainable refined signal.

Example:
```json
{
  "subject": "Alice",
  "predicate": "leads",
  "object": "AI research team",
  "confidence_hint": "high",
  "status": "current"
}
```

---

## 6. Code Separation Strategy (IMPORTANT)

To keep milestones clean and defensible, code MUST be separated.

### Recommended Project Structure
```
ontology/
│
├── milestone1/
│   ├── entity_extractor.py
│   ├── relation_signal_extractor.py
│   ├── context_extractor.py
│   └── pipeline.py
│
├── milestone2/
│   ├── relation_normalizer.py
│   ├── entity_refiner.py
│   ├── confidence_assigner.py
│   ├── llm_adapter.py
│   └── pipeline.py
│
├── shared/
│   ├── schemas.py
│   ├── utils.py
│   └── constants.py
│
└── main.py
```

### Why this separation matters
- Clear milestone ownership
- Easy evaluation and rollback
- Prevents scope creep
- Improves research clarity

---

## 7. Validation Strategy for Milestone 2

For each refined relation:
- Can it be traced back to a raw signal?
- Is the canonical relation from the approved list?
- Is confidence justified by context?

Failure cases:
- New relations invented
- Confidence without evidence

---

## 8. Deliverables of Milestone 2

- Canonical relation vocabulary
- Signal normalization rules
- Phi-3 normalization module
- Refined Signal JSON output
- Validation examples (before vs after)

---

## 9. One-Line Milestone Definition

> **Milestone 2 converts raw linguistic signals into normalized, confidence-aware semantic relations while preserving explainability and traceability.**

---

## 10. Transition to Milestone 3 (Context Only)

Milestone 3 will:
- Merge duplicate entities
- Aggregate evidence across sentences
- Prepare signals for ontology generation

---

