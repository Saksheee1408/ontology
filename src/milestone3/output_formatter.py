from typing import List, Dict, Any, Set
from src.shared.models import SyntheticInstance, DynamicSchema

class StructuredOutputFormatter:
    """
    Advanced formatter to adapt the dynamic graph into the specific 'Aurelia' domain schema.
    This includes:
    1. Mapping generic types (Team) to specific categories (Departments vs Teams).
    2. Extracting a 'relationships' list.
    3. Flattening properties and skills.
    """
    
    def format(self, instances: List[SyntheticInstance], schema: DynamicSchema) -> Dict[str, Any]:
        output = {
            "organization": {},
            "departments": [],
            "roles": [],
            "technologies": [],
            "clients": [],
            "projects": [],
            "teams": [],
            "certifications": [],
            "persons": [],
            "relationships": []
        }
        
        # Helper: ID Lookup for Name resolution
        id_to_name = {inst.id: inst.properties.get("label", inst.id) for inst in instances}
        
        # 1. Process Instances
        for inst in instances:
            t = inst.type.lower()
            props = inst.properties.copy()
            label = props.pop("label", None)
            name = label if label else "Unknown"
            
            clean_obj = {
                "id": inst.id,
                "type": inst.type,
                "name": name
            }
            clean_obj.update(props) # Add remaining properties
            
            # --- Type Mapping Logic ---
            
            if t == "organization":
                # Heuristic: If name is "Aurelia Technologies" or "The organization" -> Main Org
                if "aurelia" in name.lower() or "organization" in name.lower():
                    # Merge if multiple found (e.g. "The Organization" vs "Aurelia")
                    output["organization"].update(clean_obj)
                    if "aurelia" in name.lower():
                        output["organization"]["name"] = name # Prefer specific name
                elif "technologies" in name.lower():
                     # likely 'various technologies' generic container
                     pass 
                elif any(x in name.lower() for x in ["pmi", "google", "aws", "amazon", "scrum alliance"]):
                     # These are Issuing Organizations, usually linked via Certs. 
                     # User puts them in 'certifications' -> 'issuing_organization'.
                     # We can list them in organization or ignore if minimal?
                     pass
                elif any(x in name.lower() for x in ["solutions", "systems", "retail", "learning"]):
                     # Clients usually have these suffixes in the dataset
                     clean_obj["type"] = "Client"
                     output["clients"].append(clean_obj)
                else:
                    # Maybe Technology category? (Python, React)
                     # In M3, sometimes Tech is Org if not distinguished
                    output["technologies"].append(clean_obj)

            elif t == "team":
                if "department" in name.lower():
                    clean_obj["type"] = "Department"
                    # Remove "The" prefix
                    if clean_obj["name"].lower().startswith("the "):
                        clean_obj["name"] = clean_obj["name"][4:]
                    output["departments"].append(clean_obj)
                else:
                    output["teams"].append(clean_obj)

            elif t == "person":
                # Check if it's a "real" person or a noisy entity ("This project", "It")
                if name.lower() in ["it", "this project", "the company"]:
                    continue
                
                # Special handling for Skills (specializes -> skills list)
                skills = []
                if "specializes" in inst.relations:
                    for target_id in inst.relations["specializes"]:
                        skill_name = id_to_name.get(target_id, target_id)
                        # Clean prefix if exists (e.g., organization:python -> Python)
                        # Actually id_to_name gives the label "Python", so it's good.
                        skills.append({"name": skill_name, "level": "advanced"}) # Default level
                
                if skills:
                    clean_obj["skills"] = skills
                
                # Check for experience property (extracted as relations normally)
                # If we have "has" -> "8 years", try to parse.
                if "has" in inst.relations:
                    for target_id in inst.relations["has"]:
                        tgt_name = id_to_name.get(target_id, "")
                        if "year" in tgt_name:
                            try:
                                years = int(''.join(filter(str.isdigit, tgt_name)))
                                clean_obj["experience_years"] = years
                            except:
                                pass
                
                output["persons"].append(clean_obj)

            elif t == "role":
                output["roles"].append(clean_obj)

            elif t == "location": # Mapping locations like 'React' error to Tech
                # Phi-3 sometimes marks Technologies as Locations or Orgs.
                # Heuristic: If it's a tech name
                tech_keywords = ["react", "docker", "python", "aws", "node"]
                if any(k in name.lower() for k in tech_keywords):
                    clean_obj["type"] = "Technology"
                    output["technologies"].append(clean_obj)
                else:
                    # Maybe actual location?
                    pass
            
            elif t == "concept":
                # Concepts might be Projects?
                if "project" in name.lower():
                    clean_obj["type"] = "Project"
                    output["projects"].append(clean_obj)
                else:
                    # Generic concepts
                    pass
            
            # --- 2. Extract Relationships ---
            # Format: {from, to, type}
            if inst.relations:
                for rel_type, targets in inst.relations.items():
                    for target_id in targets:
                        # Skip if target is noisy generic Concept like "experience"
                        tgt_label = id_to_name.get(target_id, "").lower()
                        if tgt_label in ["experience", "years", "a size"]:
                            continue
                            
                        # Map relation types to User's UPPERCASE style
                        rel_upper = self._map_rel_type(rel_type)
                        
                        rel_obj = {
                            "from": inst.id,
                            "to": target_id,
                            "type": rel_upper
                        }
                        output["relationships"].append(rel_obj)

        return output

    def _map_rel_type(self, rel_type: str) -> str:
        """Map extracted predicates to UPPERCASE semantic types"""
        mapping = {
            "reportsTo": "REPORTS_TO",
            "works": "WORKS_ON",
            "led": "LEADS", # or "HAS_HEAD" inverse? Context: Dept led by Person. 
                           # User example has Person -> Dept BELONGS_TO.
                           # Let's keep directionality matching extracted signal for now.
            "joined": "JOINED_DATE",
            "specializes": "SPECIALIZES_IN",
            "uses": "USES_TECHNOLOGY",
            "utilizes": "USES_TECHNOLOGY",
            "issued": "ISSUED_BY",
            "operates": "OPERATES"
        }
        return mapping.get(rel_type, rel_type.upper())
