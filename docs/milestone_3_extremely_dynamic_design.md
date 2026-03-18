# Milestone 3 — Extremely Dynamic Text-to-Ontology & Data Generation

## Vision

The goal of Milestone 3 is to build an **extremely dynamic, domain-agnostic system** that can process **any kind of text** (enterprise, technical, business, informal, narrative, mixed) and automatically generate:

1. **schema.json** — a dynamically inferred ontology/schema
2. **synthetic_data.json** — structured data instances that conform to the generated schema

There must be **no fixed schema, no predefined domain assumptions, and no hard-coded canonical mappings**. The system should adapt purely based on what the text expresses.

---

## Core Principle

> **Text is the source of truth.**  
> The system does not assume *what* entities or relations should exist — it *discovers* them.

---

## Inputs

- Any unstructured or semi-structured text
- Single sentence or multi-paragraph
- Can include:
  - Organizations, people, teams, locations
  - Roles, skills, technologies
  - Events (joining, resignation, hiring, restructuring)
  - Metrics (revenue, growth, performance)
  - Causes, impacts, future plans
  - Informal or formal language

---

## Final Outputs (Mandatory)

### 1️⃣ schema.json

A dynamically generated schema containing:

- **Entity Types**  
  Discovered from text usage patterns (not predefined):
  - Example: Person, Organization, Team, Role, Skill, Event, Metric, Location, Technology

- **Entity Properties**  
  Derived from attributes mentioned in text:
  - Example: date, amount, level, cause, expertise, status

- **Relationship Types**  
  Inferred semantically:
  - Example: HAS_ROLE, MEMBER_OF, REPORTS_TO, LEFT_ORGANIZATION, HAS_SKILL, GENERATED_METRIC

- **Constraints (soft)**  
  Generated dynamically based on reasoning:
  - Person → HAS_ROLE → Role
  - Team → GENERATED_METRIC → Metric

> The schema must be flexible enough to accept **future unseen text** without breaking.

---

### 2️⃣ synthetic_data.json

A structured data file that:

- Fully conforms to `schema.json`
- Contains:
  - Entity instances
  - Relationship instances
  - Temporal status (current / historical / planned)
  - Optional causes and impacts

- Is directly usable for:
  - Ontology visualization
  - Graph databases
  - Query engines
  - Digital twin construction

---

## High-Level Architecture

```
Raw Text
   ↓
Milestone 1: Entity & Signal Extraction
   ↓
Milestone 2: Semantic Intent Interpretation
   ↓
Milestone 3:
   • Phi-3 Reasoning Layer
   • Dynamic Schema Induction
   • Data Instance Population
   • Schema–Data Validation
   ↓
schema.json + synthetic_data.json
```

---

## Role of Phi-3 (SLM)

Phi-3 is used **only for reasoning**, not raw extraction.

### Responsibilities:

- Disambiguate concepts:
  - Role vs Team vs Department
  - Skill vs Technology
  - Event vs State

- Normalize meaning across varied language:
  - "resigned", "left", "stepped down" → Exit Event
  - "heads", "manages", "leads" → Leadership Relation

- Infer missing structure:
  - If revenue is mentioned → create Metric entity
  - If hiring is mentioned → create Planned Role / Event

- Decide **what deserves to become a schema concept**

---

## Dynamic Schema Induction Rules (Conceptual)

1. **If a noun is referenced by multiple entities → promote to Entity Type**
2. **If a value answers *what*, *who*, *where*, *when*, *how much* → promote to Property**
3. **If a verb implies linkage → promote to Relationship**
4. **If tense or time is involved → attach temporal metadata**

No fixed list. Everything is inferred.

---

## Event Modeling (Critical)

Events are first-class citizens.

Examples:
- Resignation
- Joining
- Promotion
- Hiring Need
- Revenue Generation

Each event may include:
- date
- cause (if mentioned)
- impact (if mentioned)
- affected entities

This enables causal and "why" reasoning later.

---

## Why This Is Enterprise-Grade

This design allows the system to:

- Explain **why** something happened
- Answer **what-if** questions later
- Suggest candidates based on skill graphs
- Detect risk (e.g., key person exit)
- Support continuous updates from new text

---

## Readiness for Milestone 4

With Milestone 3 complete, the system is ready for:

- Natural language querying
- Reasoning-based recommendations
- Digital twin creation
- Simulation and forecasting

---

## Acceptance Criteria

✔ Works on any domain text  
✔ No predefined schema dependency  
✔ Generates valid schema + data every time  
✔ Preserves temporal and causal meaning  
✔ Scales with text complexity  

---

## Summary

Milestone 3 converts unstructured text into a **living, evolving knowledge structure**.

The system does not just store facts — it **understands structure**, **captures meaning**, and **prepares the foundation for reasoning and intelligence**.

