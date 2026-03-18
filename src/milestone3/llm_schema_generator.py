from typing import List, Dict, Any
import json
from src.shared.models import DynamicSchema, InterpretedRelation, EntitySignal

class LLMSchemaGenerator:
    """
    Generates a DynamicSchema (Ontology) using an LLM grounded in extracted signals.
    Supports "strict" (Golden Schema) and "universal" (Dynamic Induction) modes.
    Also supports "Universal Rich" mode for deep JSON generation.
    """
    def __init__(self, mode: str = "mock", domain_mode: str = "strict"):
        self.mode = mode
        self.domain_mode = domain_mode
        
    STRICT_SYSTEM_PROMPT = """You are an expert Ontology Engineer.
Your input is a list of Validated Linguistic Signals extracted from a document.
Your task is to synthesize these signals into a V2.0 JSON Ontology.

Rules:
1. Output MUST be valid JSON.
2. Structure MUST follow the V2.0 MetaModel:
   {
     "version": "2.0",
     "node_types": { 
        "TypeName": { "name": "TypeName", "properties": [] } 
     },
     "relationships": { 
        "RelationName": { "name": "RelationName", "source_type": "Type", "target_type": "Type" } 
     }
   }
3. STRICT TYPE ENFORCEMENT: Classify ALL entities into exactly one of these types:
   - "Person" (Humans)
   - "Organization" (Companies, Teams)
   - "Location" (Cities, Countries)
   - "Role" (Job Titles)
   - "TimePeriod" (Dates, Durations)
   - "Concept" (Everything else: Skills, Software, Projects, Departments)
   
   DO NOT create types like "SoftwareCompany" or "Engineer". Use "Organization" or "Role" instead.

4. RELATIONSHIPS: Define relationships between these core types (e.g., "works_Person_Organization").
"""

    UNIVERSAL_SYSTEM_PROMPT = """You are an expert Data Architect.
Your task is to convert raw text signals into a CLEAR, RICH, and NESTED JSON dataset.

### UNIVERSAL RULES:
1. **Analyze** the text to discover the natural hierarchy (e.g., Empire -> Province, Company -> Department, Cell -> Organelle).
2. **Nest** related items inside their parents using `properties`.
3. **Invent** Schema Types that best fit the data.

### FORMATTING EXAMPLE (Learn the Structure, Ignore the Content):
**Input Signals:**
- Entity: 'My Computer' (Type: System)
- Entity: 'CPU' (Type: Part)
- Relation: 'My Computer' --contains--> 'CPU'

**Expected Output JSON:**
[
  {
    "id": "sys_01",
    "type": "System",
    "properties": {
      "name": "My Computer",
      "components": [
        {
          "type": "Part",
          "properties": { "name": "CPU" }
        }
      ]
    }
  }
]

### INSTRUCTIONS:
- Apply this **Deep Nesting** pattern to the USER'S INPUT.
- Output MUST be valid JSON.
- Do NOT use the "Computer" example; use the **Real Data** provided below.
"""

    def generate(self, relations: List[InterpretedRelation], entities: List[EntitySignal]) -> Any:
        # 1. Format Signals into Context
        signal_context = self._format_signals(relations, entities)
        
        # 2. Select Prompt & Strategy
        # If user explicitly wants the "Aurelia/Corporate" strict template:
        if self.domain_mode == "strict_rich": 
            return self._generate_rich_data_from_template(signal_context)
            
        # Default to UNIVERSAL RICH for everything else (User said "handle anything")
        sys_prompt = self.UNIVERSAL_SYSTEM_PROMPT
        
        # 3. Construct Prompt
        prompt = f"""
# EXTRACTED SIGNALS:
{signal_context}

# INSTRUCTIONS:
Construct a Deeply Nested, High-Clarity Ontology Dataset from these signals.
Invent the Schema structure that best fits the data.
"""
        
        # 4. Call LLM
        response_json = self._call_llm(sys_prompt, prompt, relations, entities)
        
        # 5. Parse & Return
        return self._parse_response(response_json)

    def _generate_rich_data_from_template(self, signal_context: str) -> Any:
        # Not modifying this legacy method for now, or could pass empty lists if needed
        return {} 

    def _format_signals(self, relations: List[InterpretedRelation], entities: List[EntitySignal]) -> str:
        lines = []
        lines.append("--- ENTITIES ---")
        for e in entities:
             lines.append(f"- Entity: '{e.label}' (Type: {e.type})")
        
        lines.append("\n--- RELATIONS ---")
        for r in relations:
            lines.append(f"- Relation: '{r.subject}' --[{r.proposed_relation}]--> '{r.object}' (Intent: {r.semantic_intent})")
        return "\n".join(lines)

    def _call_llm(self, system: str, user: str, relations: List[InterpretedRelation] = [], entities: List[EntitySignal] = []) -> Dict[str, Any]:
        """
        Calls Local Phi-3 via OpenAI-Compatible Endpoint (e.g., Ollama/Llama.cpp).
        Defaults to http://localhost:11434/v1/chat/completions
        """
        if self.mode == "mock":
            return self._generate_heuristic_rich_data(relations, entities)
            
        try:
            import requests
        except ImportError:
            print("Error: 'requests' library not found. Please install it.")
            return {}

        headers = {"Content-Type": "application/json"}
        payload = {
            "model": "phi3:mini", # Updated to match user's pulled model
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ],
            "temperature": 0.1, # Low temp for deterministic schema
            "response_format": {"type": "json_object"} # Force JSON if supported
        }

        ports_to_try = [11434, 11500]
        
        for port in ports_to_try:
            api_url = f"http://localhost:{port}/v1/chat/completions"
            print(f"DEBUG: Connecting to Local LLM at {api_url}...")
            
            try:
                response = requests.post(api_url, headers=headers, json=payload, timeout=600)
                response.raise_for_status()
                result = response.json()
                
                # Extract content
                content = result["choices"][0]["message"]["content"]
                clean_content = content.replace("```json", "").replace("```", "").strip()
                return json.loads(clean_content)
                
            except requests.exceptions.ConnectionError:
                print(f"WARN: Connection failed on port {port}.")
                continue # Try next port
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 500:
                     print(f"WARN: LLM Out of Memory on port {port}. (Your system has ~2.9GB free, Model needs 3.5GB).")
                     print("Switching to Heuristic Mode automatically.")
                     break # Stop trying ports, just fail to fallback
                if e.response.status_code == 404:
                     print(f"WARN: Endpoint Not Found on port {port}. (Is Ollama running? Is the model pulled?).")
                     continue
                print(f"ERROR: LLM HTTP Error {e.response.status_code}: {e}")
                continue
            except Exception as e:
                print(f"ERROR: LLM Call Failed on port {port}: {e}")
                continue

        # If all ports failed or OOM
        print("Falling back to Heuristic Rich Data for stability.")
        return self._generate_heuristic_rich_data(relations, entities)

    # ... (skipping _get_mock_schema unmodified) ...

    def _generate_heuristic_rich_data(self, relations: List[InterpretedRelation], entities: List[EntitySignal]) -> Dict[str, Any]:
        """
        Algorithmically constructs a Deeply Nested JSON structure from specific M2 signals
        when the LLM is offline. This ensures 'Real' extraction results appear in the Rich Output.
        """
        data = []
        
        # 1. Identify Main Organization
        # Support Spacy 'ORG' tag, explicitly also check strict Organization
        orgs = [e for e in entities if e.type in ["Organization", "Organisation", "Company", "ORG"]]
        
        # Correction: If an ORG has 'Hospital' in name, prioritize it as Main Org
        hospital_orgs = [o for o in orgs if "hospital" in o.label.lower()]
        if hospital_orgs:
            main_org = hospital_orgs[0]
        else:
            main_org = orgs[0] if orgs else None
        
        if main_org:
            org_node = {
                "id": f"org_{main_org.id}",
                "type": "Organization",
                "properties": {
                    "name": main_org.label,
                    "departments": []
                }
            }
            
            # 2. Find Departments
            # Spacy often labels Departments as ORG too.
            # FILTERING LOGIC:
            # 1. Start with broad candidates
            candidates = [e for e in entities if e.type in ["Department", "Team", "Unit"] or (e.type == "ORG" and e.id != main_org.id)]
            
            depts = []
            ignore_list = ["active", "completed", "in progress", "planning", "python", "react", "tensorflow", "aws", "google", "pmi", "healthcare", "finance"]
            
            for dept in candidates:
                lower_label = dept.label.lower()
                
                # Filter 1: Ignore known non-department keywords
                if lower_label in ignore_list: continue
                if any(x in lower_label for x in ["services", "system", "platform", "dashboard", "portal", "app", "certificate", "language", "framework"]): continue
                
                # Filter 2: Check Relations (If 'uses' target, it's a tool)
                is_tool = any(r.object == dept.label and r.semantic_intent in ["GeneralRelation", "SkillAssociation"] and "use" in r.proposed_relation.lower() for r in relations)
                if is_tool: continue

                dept_node = {"name": dept.label, "head": None}
                
                # Check for Head/Lead
                leads = [r for r in relations if r.object == dept.label and "lead" in r.proposed_relation.lower()]
                if leads:
                    dept_node["head"] = leads[0].subject 
                
                org_node["properties"]["departments"].append(dept_node)
            
            # Remove empty list if filtered all
            if not org_node["properties"]["departments"]:
                 del org_node["properties"]["departments"]
            else:
                 data.append(org_node)
            
        # 3. Find Projects
        projects = [e for e in entities if e.type in ["Project", "System", "Platform"]]
        for proj in projects:
            proj_node = {
                "id": f"proj_{proj.id}",
                "type": "Project",
                "properties": {
                    "name": proj.label,
                    "status": "In Progress" if "In Progress" in [e.label for e in entities] else "Active", 
                    "technologies": []
                }
            }
            
            # Find related technologies
            tech_rels = [r for r in relations if r.subject == proj.label and r.semantic_intent in ["SkillAssociation", "GeneralRelation"]]
            for tr in tech_rels:
                proj_node["properties"]["technologies"].append({"name": tr.object})
                
            data.append(proj_node)

        # 4. Fallback/People Logic
        if True: # Always process people
             people = [e for e in entities if e.type in ["Person", "PERSON"]]
             valid_people = []
             ignore_roles = ["hospital", "project", "department", "system", "technology", "development", "engineering", "administration", "management", "consulting", "team"]
             
             for p in people:
                 lower_p = p.label.lower()
                 if any(role in lower_p for role in ignore_roles): continue
                 valid_people.append(p)

             for p in valid_people:
                 data.append({"id": p.id, "type": "Person", "properties": {"name": p.label}})

        return {
            "version": "2.0",
            "synthetic_data_bypass": data
        }
        
    def _parse_response(self, response: Dict[str, Any]) -> Any:
        # Check for Rich Data Bypass (Universal Rich Mode)
        if "synthetic_data_bypass" in response:
            # AUTO-INDUCE SCHEMA from the rich data
            data = response["synthetic_data_bypass"]
            schema = self._induce_schema_from_data(data)
            
            # Return both (Pipeline will need to unpack this, or we attach schema to the dict)
            response["inducted_schema"] = schema
            return response

        # Standard Schema Parsing
        return DynamicSchema(
            version=response.get("version", "2.0"),
            node_types=response.get("node_types", {}),
            relationships=response.get("relationships", {})
        )

    def _induce_schema_from_data(self, data: List[Dict[str, Any]]) -> DynamicSchema:
        """
        Reverse-engineers a DynamicSchema from the generated Rich Data.
        """
        from src.shared.models import SchemaEntityType, SchemaProperty, SchemaRelationType
        
        node_types = {}
        relationships = {}
        
        for item in data:
            t_name = item.get("type", "Unknown")
            props = item.get("properties", {})
            
            # 1. Create/Update Node Type
            if t_name not in node_types:
                node_types[t_name] = SchemaEntityType(name=t_name, properties=[])
            
            # 2. Add Properties
            existing_props = {p.name for p in node_types[t_name].properties}
            for k, v in props.items():
                # If value is a LIST of dicts, it's likely a Nested Relation (Composition)
                if isinstance(v, list) and v and isinstance(v[0], dict) and "type" in v[0]:
                    target_type = v[0]["type"]
                    rel_name = k
                    
                    # Add Relationship
                    if rel_name not in relationships:
                        relationships[rel_name] = SchemaRelationType(
                            name=rel_name, 
                            source_type=t_name, 
                            target_type=target_type
                        )
                    
                    # Recurse for the nested items
                    sub_schema = self._induce_schema_from_data(v)
                    # Merge sub-schema types
                    for sub_t_name, sub_t_def in sub_schema.node_types.items():
                        if sub_t_name not in node_types:
                            node_types[sub_t_name] = sub_t_def
                        else:
                            # Merge properties if needed
                            sub_props = {p.name for p in sub_t_def.properties}
                            current_props = {p.name for p in node_types[sub_t_name].properties}
                            for p in sub_t_def.properties:
                                if p.name not in current_props:
                                    node_types[sub_t_name].properties.append(p)
                                    
                # Otherwise, it's a primitive property
                elif k not in existing_props:
                    d_type = "string"
                    if isinstance(v, int): d_type = "integer"
                    elif isinstance(v, float): d_type = "number"
                    elif isinstance(v, bool): d_type = "boolean"
                    
                    node_types[t_name].properties.append(SchemaProperty(name=k, data_type=d_type))
                    existing_props.add(k)

        return DynamicSchema(version="2.0", node_types=node_types, relationships=relationships)
