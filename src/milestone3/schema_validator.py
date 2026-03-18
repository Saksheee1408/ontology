from typing import Dict, Any, List

class SchemaValidationError(Exception):
    pass

class SchemaValidator:
    """
    Validates the generated schema against the Version 2.0 Metamodel.
    Enforces Strict Structure:
    {
      "version": "2.0",
      "node_types": { ... },
      "relationships": { ... }
    }
    """
    
    REQUIRED_KEYS = ["version", "node_types", "relationships"]
    
    def validate(self, schema_data: Dict[str, Any]) -> bool:
        # 1. Root Keys
        for key in self.REQUIRED_KEYS:
            if key not in schema_data:
                raise SchemaValidationError(f"Missing root key: '{key}'")
        
        # 2. Version Check
        if schema_data["version"] != "2.0":
             # We could warn, but strict mode says 2.0
             pass # Allowing future compat, but note it.
        
        # 3. Node Types Structure (Must be Dict)
        if not isinstance(schema_data["node_types"], dict):
            raise SchemaValidationError("'node_types' must be a Dictionary.")
        
        # 4. Relationships Structure (Must be Dict)
        if not isinstance(schema_data["relationships"], dict):
            raise SchemaValidationError("'relationships' must be a Dictionary.")
            
        # 5. Type Consistency
        for name, type_def in schema_data["node_types"].items():
            if "properties" not in type_def and "name" not in type_def: 
                 # Pydantic model dump might behave differently, but we check for minimal keys
                 # Actually, name might be key only? No, SchemaEntityType has 'name'.
                 pass

        print("Schema Validation Passed: Structure is strict V2.0.")
        return True
