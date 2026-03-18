import json
import os
import time
import google.generativeai as genai
from typing import Dict, Any

class UniversalArtifactGenerator:
    def __init__(self, output_dir: str = "."):
        self.output_dir = output_dir
        # Configure Gemini
        try:
            genai.configure(api_key="AIzaSyA7ta12_FapZ9uDDJMhmVdhMOD7tBJ4Oqs") # User provided key
            self.model = genai.GenerativeModel('gemini-2.0-flash',
                generation_config={"response_mime_type": "application/json"})
        except Exception as e:
            print(f"Failed to configure Gemini: {e}")

    def generate(self, raw_text: str) -> Dict[str, str]:
        """
        Generates schema and synthetic data using Google Gemini 1.5 Flash.
        Gemini 1.5 Flash has a 1M token context window, so we can process large texts directly.
        """
        print(f"Processing Text Length: {len(raw_text)} chars with Gemini 1.5 Flash...")
        
        # 1. Generate Data (Single Shot)
        synthetic_data = self._call_gemini_for_data(raw_text)
        
        # 2. Generate Schema
        schema = self._generate_schema_from_structure()

        schema_path = os.path.join(self.output_dir, "ontology.schema.json")
        data_path = os.path.join(self.output_dir, "synthetic_data.json")

        with open(schema_path, "w", encoding="utf-8") as f:
            json.dump(schema, f, indent=2)
        
        with open(data_path, "w", encoding="utf-8") as f:
            json.dump(synthetic_data, f, indent=2)
            
        return {"schema": schema_path, "data": data_path}

    def _call_gemini_for_data(self, text: str) -> Dict[str, Any]:
        prompt = f"""
        You are an advanced Data Extraction AI. 
        Extract an Ontology and Synthetic Data from the provided text into a JSON format.
        
        STRICT OUTPUT FORMAT (The "Golden Schema"):
        {{
          "organization": {{ "id": "string", "name": "string", "industry": "string" }},
          "departments": [ {{ "id": "string", "name": "string", "head": "string", "description": "string" }} ],
          "roles": [ {{ "id": "string", "title": "string", "department": "string", "responsibilities": ["string"], "required_skills": [{{ "name": "string", "level": "string" }}] }} ],
          "projects": [ {{ "id": "string", "name": "string", "status": "string", "description": "string", "technologies": [{{ "name": "string", "category": "string" }}] }} ],
          "teams": [ {{ "id": "string", "name": "string", "project_id": "string" }} ],
          "persons": [ 
            {{ 
              "id": "string", 
              "name": "string", 
              "title": "string", 
              "department": "string", 
              "email": "string", 
              "skills": [{{ "name": "string", "level": "string" }}],
              "goals": [{{ "title": "string", "description": "string" }}]
            }} 
          ],
          "relationships": [ {{ "from": "id", "to": "id", "type": "BELONGS_TO|EMPLOYED_BY|HAS_ROLE|WORKS_ON|LEADS|MANAGES|REPORTS_TO|ASSIGNED_TO|CLIENT_OF|USES_TECHNOLOGY" }} ]
        }}
        
        INSTRUCTIONS:
        1. Extract as much detail as possible.
        2. Infer missing details logically if context allows.
        3. Ensure all IDs are consistent between entities and relationships.
        4. Output VALID JSON only.
        
        INPUT TEXT:
        "{text}"
        """
        
        try:
            print("Sending request to Gemini...")
            response = self.model.generate_content(prompt)
            print("Response received from Gemini.")
            
            # Parse JSON
            # Gemini usually returns strictly JSON with the mime type set, but we sanitize just in case
            content = response.text
            # Remove markdown code blocks if present
            if content.startswith("```json"):
                content = content[7:-3]
            elif content.startswith("```"):
                content = content[3:-3]
                
            return json.loads(content)
            
        except Exception as e:
            print(f"Gemini Extraction Failed: {e}")
            return {"error": "Extraction failed", "details": str(e), "organization": {}}

    def _generate_schema_from_structure(self) -> Dict[str, Any]:
        # Returns the "Golden Schema" definition
        return {
          "version": "2.0",
          "description": "Universal Ontology Schema",
          "node_types": {
            "Organization": { "properties": { "name": "string", "industry": "string" } },
            "Department": { "properties": { "name": "string", "head": "string" } },
            "Role": { "properties": { "title": "string", "department": "string" } },
            "Project": { "properties": { "name": "string", "status": "string" } },
            "Person": { "properties": { "name": "string", "email": "string" } },
            "Team": { "properties": { "name": "string" } },
            "Client": { "properties": { "name": "string" } },
            "Technology": { "properties": { "name": "string" } }
          },
          "relationships": {
             "BELONGS_TO": { "from": "Person", "to": "Department" },
             "WORKS_ON": { "from": "Person", "to": "Project" },
             "LEADS": { "from": "Person", "to": "Project" },
             "REPORTS_TO": { "from": "Person", "to": "Person" },
             "USES_TECHNOLOGY": { "from": "Project", "to": "Technology" }
          }
        }
