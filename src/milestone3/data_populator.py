from typing import List, Dict, Any
import uuid
from src.shared.models import InterpretedRelation, DynamicSchema, SyntheticInstance, SemanticIntent

class DataPopulator:
    def __init__(self):
        self.entity_registry = {} # label -> id

    def populate(self, relations: List[InterpretedRelation], schema: DynamicSchema, entities: List[Any]) -> List[SyntheticInstance]:
        instances = {} # ID -> SyntheticInstance
        
        # Build Entity Map
        entity_lookup = {e.label: e for e in entities}
        
        for rel in relations:
            # Get IDs
            subj_id = self._get_or_create_id(rel.subject, entity_lookup, is_subject=True, instances=instances)
            
            # Subj Instance
            subj_inst = instances[subj_id]

            if rel.semantic_intent == SemanticIntent.METRIC:
                # Add property to subject
                prop_name = self._infer_property_name(rel.object)
                subj_inst.properties[prop_name] = rel.object
                
            elif rel.semantic_intent == SemanticIntent.EXIT:
                 # Create Event Instance
                 event_id = f"event_{uuid.uuid4().hex[:8]}"
                 event_inst = SyntheticInstance(id=event_id, type="ExitEvent")
                 
                 # Add specific context/rationale as properties if available
                 if "Date:" in rel.rationale:
                     # parsed date ideally
                     event_inst.properties["date"] = rel.rationale.split("Date:")[1].strip().strip(")")
                 
                 instances[event_id] = event_inst
                 
                 # Link Person -> Event
                 if "INVOLVED_IN_EXIT" not in subj_inst.relations:
                     subj_inst.relations["INVOLVED_IN_EXIT"] = []
                 subj_inst.relations["INVOLVED_IN_EXIT"].append(event_id)
                 
                 # Link Organization? If object is Org?
                 if rel.object and rel.object != "UnknownOrganization":
                      obj_id = self._get_or_create_id(rel.object, entity_lookup, is_subject=False, instances=instances)
                      event_inst.relations["EXIT_FROM"] = obj_id

            else:
                 # Standard Link
                 obj_id = self._get_or_create_id(rel.object, entity_lookup, is_subject=False, instances=instances)
                 
                 # Add relation to subject
                 rel_name = rel.proposed_relation
                 if rel_name not in subj_inst.relations:
                     subj_inst.relations[rel_name] = []
                 
                 # Avoid duplicates
                 if obj_id not in subj_inst.relations[rel_name]:
                    subj_inst.relations[rel_name].append(obj_id)

        return list(instances.values())

    def _get_or_create_id(self, label: str, entity_lookup: Dict[str, Any], is_subject: bool, instances: Dict[str, SyntheticInstance]) -> str:
        if label in self.entity_registry:
            return self.entity_registry[label]
        
        # Determine Type (Consistent with SchemaGenerator)
        type_name = self._infer_type(label, entity_lookup, is_subject)
        
        # Create ID
        clean_label = label.lower().replace(" ", "_").replace("-", "_")
        new_id = f"{type_name.lower()}:{clean_label}"
        
        if new_id not in instances:
             instances[new_id] = SyntheticInstance(id=new_id, type=type_name, properties={"label": label})
        
        self.entity_registry[label] = new_id
        return new_id
    
    def _infer_type(self, text: str, entity_lookup: Dict[str, Any], is_subject: bool) -> str:
        # 1. Check Spacy NER Type
        if text in entity_lookup:
            etype = entity_lookup[text].type
            if etype in ["ORG", "Organization"]: return "Organization"
            if etype in ["PERSON", "Person"]: return "Person"
            if etype in ["GPE", "LOC", "Location"]: return "Location"
            if etype == "Role": return "Role"
            if etype == "Skill": return "Skill"
            
            # True Flexibility: Pass through any dynamically assigned type
            if etype not in ["Concept", "concept", "Unknown", "unknown"]:
                return etype
        
        # 2. Fallback
        return self._infer_type_from_name(text, is_subject)

    def _infer_type_from_name(self, text: str, is_subject: bool) -> str:
        # Purely structural fallback based on User request "Nothing Predefined".
        if is_subject: return "Person"
        return "Concept"

    def _infer_property_name(self, text: str) -> str:
        if "revenue" in text.lower(): return "revenue"
        if "profit" in text.lower(): return "profit"
        if "$" in text or "usd" in text.lower(): return "amount"
        return "value"
