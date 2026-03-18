from typing import List, Dict, Any
from src.shared.models import InterpretedRelation, DynamicSchema, SchemaEntityType, SchemaRelationType, SchemaProperty, SemanticIntent

class DynamicSchemaGenerator:
    def __init__(self):
        # In a real system, this would store the accumulated state or communicate with a persistent store.
        pass

    def generate(self, relations: List[InterpretedRelation], entities: List[Any]) -> DynamicSchema:
        """
        Induces a schema from a list of interpreted relations, using entity definitions for type inference.
        """
        entity_types_map = {} # Name -> SchemaEntityType
        relation_types_map = {} # Name -> SchemaRelationType
        
        # Build Entity Map for fast lookup
        entity_lookup = {e.label: e for e in entities}

        if not relations:
            # Fallback if no relations?
            # We still need to process entities for schema
            pass

        # --- 1. Intent-Based Type Refinement (The "Flexible" System) ---
        # Before inducing schema, we upgrade Entity Types based on what they are DOING (Relationships).
        # "He works as a Wizard" -> Wizard is a Role.
        # "He joined AwesomeCorp" -> AwesomeCorp is an Organization.
        for rel in relations:
            obj_label = rel.object
            subj_label = rel.subject
            
            # Find the actual entity signals involved
            # Heuristic: Match label
            # (In a real system, we'd pass IDs from M2, but here we link by label again for flexibility)
            obj_entity = None
            for e in entities:
                if e.label == obj_label: 
                    obj_entity = e
                    break
            
            if obj_entity:
                if rel.semantic_intent == SemanticIntent.ROLE_ASSIGNMENT:
                    obj_entity.type = "Role"  # DYNAMIC TYPING
                elif rel.semantic_intent == SemanticIntent.EMPLOYMENT:
                     if obj_entity.type in ["Concept", "ORG", "Organization"]:
                         obj_entity.type = "Organization" # Enforce strict Org
                elif rel.semantic_intent == SemanticIntent.SKILL_ASSOCIATION:
                     # Only mark as Skill if it's currently generic
                     if obj_entity.type in ["Concept", "Unknown", "concept", "unknown"]:
                         obj_entity.type = "Skill"
                elif rel.semantic_intent == SemanticIntent.TYPE_DEFINITION:
                     # True Flexibility: "X is a Y" -> X is Type Y.
                     # Remove articles
                     clean_obj_label = obj_label
                     if clean_obj_label.lower().startswith("a "): clean_obj_label = clean_obj_label[2:]
                     elif clean_obj_label.lower().startswith("an "): clean_obj_label = clean_obj_label[3:]
                     
                     type_name = clean_obj_label.title()
                     
                     # Update ALL matching entities to ensure consistency
                     # (Since entity_lookup uses the last one, we must ensure all are updated)
                     matching_count = 0
                     for e in entities:
                         if e.label == subj_label:
                             e.type = type_name
                             matching_count += 1
                     
                     if matching_count == 0:
                         print(f"DEBUG: Could not find any entity for label {subj_label}")
            else:
                 # Debug: why no match?
                 print(f"DEBUG: No entity match for object '{obj_label}' in {[e.label for e in entities]}")

        # --- 2. Iterate Relations to Build Schema ---
        for rel in relations:
            # 1. Induce Subject Type
            subj_type_name = self._infer_type(rel.subject, entity_lookup, is_subject=True)
            if subj_type_name not in entity_types_map:
                entity_types_map[subj_type_name] = SchemaEntityType(name=subj_type_name)

            # 2. Induce Object Type OR Property
            
            if rel.semantic_intent == SemanticIntent.METRIC:
                # Add property to subject
                prop_name = self._infer_property_name(rel.object)
                # Check if property already exists
                existing_props = [p.name for p in entity_types_map[subj_type_name].properties]
                if prop_name not in existing_props:
                    entity_types_map[subj_type_name].properties.append(
                        SchemaProperty(name=prop_name, data_type="string") 
                    )
            
            elif rel.semantic_intent == SemanticIntent.EXIT:
                 # Exit Event
                 event_type = "ExitEvent"
                 if event_type not in entity_types_map:
                     entity_types_map[event_type] = SchemaEntityType(
                         name=event_type,
                         properties=[SchemaProperty(name="date", data_type="date")]
                     )
                 
                 rel_name = "INVOLVED_IN_EXIT"
                 self._add_relation_type(relation_types_map, rel_name, subj_type_name, event_type)
                 
            else:
                # Standard Entity-Entity Relation
                obj_type_name = self._infer_type(rel.object, entity_lookup, is_subject=False)
                if obj_type_name not in entity_types_map:
                    entity_types_map[obj_type_name] = SchemaEntityType(name=obj_type_name)
                    
                self._add_relation_type(relation_types_map, rel.proposed_relation, subj_type_name, obj_type_name)
        
                self._add_relation_type(relation_types_map, rel.proposed_relation, subj_type_name, obj_type_name)
        
        return DynamicSchema(
            version="2.0",
            node_types=entity_types_map,
            relationships=relation_types_map
        )
    
    def _infer_type(self, text: str, entity_lookup: Dict[str, Any], is_subject: bool) -> str:
        # 1. Check Spacy NER Type if available
        if text in entity_lookup:
            etype = entity_lookup[text].type
            # Map Spacy/M1 types to Schema Types
            if etype in ["ORG", "Organization"]: return "Organization"
            if etype in ["PERSON", "Person"]: return "Person"
            if etype in ["GPE", "LOC", "Location"]: return "Location"
            if etype in ["DATE", "Date"]: return "TimePeriod" 
            if etype == "Role": return "Role"  # Pass through correct refined types
            if etype == "Skill": return "Skill"
            if etype == "Concept": 
                pass # Fall through to heuristics
        
        # 2. Heuristics (Fallback for Concepts/Unknowns)
        return self._infer_type_from_name(text, is_subject)

    def _add_relation_type(self, r_map, name, source, target):
        key = f"{name}_{source}_{target}"
        if key not in r_map:
             r_map[key] = SchemaRelationType(name=name, source_type=source, target_type=target)

    def _infer_type_from_name(self, text: str, is_subject: bool) -> str:
        """
        No Predefined Lists. Purely structural fallback.
        In a real LLM system, this would ask Phi-3 "What is X?".
        Here, we default to Concept/Person unless context (Is-A) upgrades it.
        """
        # Minimal Structural Heuristics (not domain specific)
        text = text.lower()
        
        # We can keep very generic NER-like guesses if absolutely needed,
        # but user asked for "Nothing Predefined".
        
        # Fallback
        if is_subject: return "Person" # Heuristic: Subjects usually agents (or we could default to Concept)
        return "Concept"

    def _infer_property_name(self, text: str) -> str:
        if "revenue" in text.lower(): return "revenue"
        if "profit" in text.lower(): return "profit"
        if "$" in text or "usd" in text.lower(): return "amount"
        return "value"
