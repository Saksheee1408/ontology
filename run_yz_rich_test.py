import json
from src.milestone3.pipeline import OntologyPipeline

def run_yz_rich():
    text = "YZ Care Hospital is a multi-specialty healthcare organization based in Pune, India, established in 2012, with approximately 300–600 employees, operating departments including Cardiology, Neurology, Orthopedics, General Medicine, Diagnostics, IT & Digital Health, and Hospital Administration; the Cardiology department is led by Dr. Anil Mehta, Neurology by Dr. Shweta Kulkarni, Orthopedics by Dr. Rohan Iyer, General Medicine by Dr. Neelam Deshpande, Diagnostics by Dr. Sameer Joshi, IT & Digital Health by Akash Verma, and Hospital Administration by Pooja Kulkarni; the hospital uses technologies such as Electronic Medical Records, Hospital Information Systems, Python, React, PostgreSQL, Amazon Web Services, and Docker; key projects include the Patient Management System (In Progress, using React, Java, PostgreSQL), the AI-Based Disease Prediction System (In Progress, using Python and AWS), and the Telemedicine Platform (Completed, using React, Node.js, Docker); major partners include MediLife Insurance located in Mumbai with contact Rohit Bansal and HealthFirst Diagnostics located in Pune with contact Dr. Nitin Patil."

    print(f"=== Testing Universal Rich Mode with YZ Hospital Text ===\n")

    # Use default mode (Universal Rich)
    pipeline = OntologyPipeline(mode="llm", domain_mode="universal") 
    result = pipeline.run(text)
    
    data = result.get("synthetic_data", [])
    if not data:
        # Fallback if parser didn't put it in synthetic_data (it should have)
        data = result.get("synthetic_data_bypass", [])

    print(f"\n[OUTPUT] Data Preview: {json.dumps(data, indent=2)[:500]}...") 

    # Validate Nesting
    str_data = json.dumps(data)
    has_nesting = False
    
    # Check for Nested Departments or Technologies (from Mock or LLM)
    if "departments" in str_data or "technologies" in str_data or "head" in str_data:
         has_nesting = True

    print(f"[PASS] Detected Rich Nesting (e.g., departments/technologies inside properties).") if has_nesting else print("[FAIL] Output looks flat.")
        
    # Validation Schema Induction (NEW)
    schema = result.get("schema", {})
    if not schema:
         # Pipeline might return it under a different key or we need to check how pipeline unpacks it.
         # Actually, pipeline.py returns 'schema': schema.model_dump(). 
         # If our generator returned a DynamicSchema object in 'inducted_schema', the pipeline logic 
         # needs to be sure it used THAT schema.
         pass
         
    # Let's check the keys in the result schema
    node_types = schema.get("node_types", {})
    print(f"\n[OUTPUT] Inducted Schema Types: {list(node_types.keys())}")
    
    # Check if we have Organization and properties like 'departments' (which might be a relation or property)
    org_type = node_types.get("Organization", {})
    props = [p["name"] for p in org_type.get("properties", [])]
    print(f"[OUTPUT] Organization Properties: {props}")
    
    if "departments" in props or "departments" in schema.get("relationships", {}):
         print("[PASS] Schema correctly inducted 'departments'.")
         
    # Save for inspection
    with open("d:\\ontology\\yz_rich_output.json", "w") as f:
        json.dump(data, f, indent=2)
    with open("d:\\ontology\\yz_rich_schema.json", "w") as f:
        json.dump(schema, f, indent=2)

if __name__ == "__main__":
    run_yz_rich()
