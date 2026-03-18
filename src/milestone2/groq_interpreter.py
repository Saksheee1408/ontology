import os
import json
import requests
from typing import List, Dict, Any, Optional
from src.shared.models import RelationSignal, EntitySignal, InterpretedRelation, SemanticIntent

class GroqInterpreter:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not set. Provide api_key or set the GROQ_API_KEY environment variable.")
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.model = "llama-3.3-70b-versatile" # Updated to supported model

    def interpret(self, relation: RelationSignal, entities: List[EntitySignal]) -> InterpretedRelation:
        """
        Uses Groq API to interpret the semantic intent of a relation.
        """
        
        # 1. Prepare Context
        subj_entity = next((e for e in entities if e.id == relation.from_entity), None)
        obj_entity = next((e for e in entities if e.id == relation.to_entity), None)
        
        subj_label = subj_entity.label if subj_entity else "Unknown"
        obj_label = obj_entity.label if obj_entity else "Unknown"
        subj_type = subj_entity.type if subj_entity else "Unknown"
        obj_type = obj_entity.type if obj_entity else "Unknown"

        # 2. Construct Prompt
        prompt = f"""
        You are an expert Ontology Engineer. Your task is to interpret the semantic relationship between two entities based on a raw linguistic signal.
        
        Input Data:
        - Subject: "{subj_label}" (Type: {subj_type})
        - Object: "{obj_label}" (Type: {obj_type})
        - Raw Signal: "{relation.raw_signal}"
        - Source Sentence: "{relation.source_sentence}"
        
        Available Semantic Intents:
        - {SemanticIntent.EMPLOYMENT} (e.g., works for, hired by)
        - {SemanticIntent.LEADERSHIP} (e.g., leads, head of, CEO of)
        - {SemanticIntent.REPORTING_LINE} (e.g., reports to, supervisor is)
        - {SemanticIntent.TEAM_MEMBERSHIP} (e.g., member of, part of)
        - {SemanticIntent.PROJECT_ASSIGNMENT} (e.g., works on, assigned to)
        - {SemanticIntent.SKILL_ASSOCIATION} (e.g., uses, knows, expert in)
        - {SemanticIntent.LOCATION_ASSIGNMENT} (e.g., based in, located at)
        - {SemanticIntent.ACQUISITION} (e.g., acquired, bought)
        - {SemanticIntent.PARTNERSHIP} (e.g., partner with, collaborates with)
        - {SemanticIntent.EXIT} (e.g., resigned, left)
        - {SemanticIntent.TYPE_DEFINITION} (e.g., is a, type of)
        
        Task:
        1. Analyze the context and determine the most accurate Semantic Intent.
        2. Assign a Confidence Score (0.0 to 1.0).
        3. Provide a brief Rationale.
        4. Normalize the relation label (Proposed Relation) to snake_case (e.g., works_on, reports_to).
        
        Return ONLY a JSON object with the following keys: "semantic_intent", "proposed_relation", "confidence", "rationale".
        """

        # 3. Call Groq API
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are a precise semantic interpretation engine. Output JSON only."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.1,
            "response_format": {"type": "json_object"}
        }

        try:
            response = requests.post(self.api_url, headers=headers, json=data)
            response.raise_for_status()
            
            result_json = response.json()
            content = result_json['choices'][0]['message']['content']
            parsed_result = json.loads(content)
            
            return InterpretedRelation(
                subject=subj_label,
                object=obj_label,
                semantic_intent=parsed_result.get("semantic_intent", SemanticIntent.UNKNOWN),
                proposed_relation=parsed_result.get("proposed_relation", relation.normalized_signal or relation.raw_signal),
                confidence=parsed_result.get("confidence", 0.5),
                rationale=parsed_result.get("rationale", "Groq AI Interpretation"),
                status="current",
                source_relation_id=relation.id
            )
            
        except Exception as e:
            print(f"Groq API Error: {e}")
            if 'response' in locals() and hasattr(response, 'text'):
                print(f"Server Response: {response.text}")
            # Fallback
            return InterpretedRelation(
                subject=subj_label,
                object=obj_label,
                semantic_intent=SemanticIntent.UNKNOWN,
                proposed_relation=relation.raw_signal,
                confidence=0.0,
                rationale=f"API Error: {str(e)}",
                status="error",
                source_relation_id=relation.id
            )
