import json
import os

def main():
    # 1. Define Schema (Same as Aurelia, assuming shared ontology)
    schema = {
      "version": "2.0",
      "description": "Expanded ontology schema for Healthcare Organization",
      "node_types": {
        "Person": {
          "properties": {
            "id": { "type": "string" },
            "name": { "type": "string" },
            "email": { "type": "string" },
            "phone": { "type": "string" },
            "headline": { "type": "string" },
            "summary": { "type": "string" },
            "location": { "type": "string" },
            "department": { "type": "string" }
          }
        },
        "Organization": {
          "properties": {
            "id": { "type": "string" },
            "name": { "type": "string" },
            "industry": { "type": "string" },
            "size": { "type": "string" },
            "location": { "type": "string" },
            "founded_year": { "type": "integer" }
          }
        },
        "Department": {
          "properties": {
            "id": { "type": "string" },
            "name": { "type": "string" },
            "head": { "type": "string" }
          }
        },
        "Project": {
          "properties": {
            "id": { "type": "string" },
            "name": { "type": "string" },
            "status": { "type": "string" },
            "technologies": { "type": "array", "items": { "type": "string" } }
          }
        },
        "Partner": {
          "properties": {
             "id": { "type": "string" }, 
             "name": { "type": "string" },
             "location": { "type": "string" },
             "contact_person": { "type": "string" }
          }
        }
      },
      "relationships": {
        "LED_BY": { "from": "Department", "to": "Person" },
        "WORKS_IN": { "from": "Person", "to": "Department" },
        "USES_TECHNOLOGY": { "from": "Project", "to": "Technology" },
        "INCLUDES_PROJECT": { "from": "Organization", "to": "Project" },
        "PARTNER_WITH": { "from": "Organization", "to": "Partner" }
      }
    }

    # 2. Define YZ Care Data (Derived from text)
    data = {
      "organization": {
        "id": "yz_care",
        "type": "Organization",
        "name": "YZ Care Hospital",
        "industry": "Healthcare",
        "size": "300-600",
        "location": "Pune, India",
        "founded_year": 2012
      },
      "departments": [
        { "id": "dept_cardio", "name": "Cardiology", "head": "Dr. Anil Mehta" },
        { "id": "dept_neuro", "name": "Neurology", "head": "Dr. Shweta Kulkarni" },
        { "id": "dept_ortho", "name": "Orthopedics", "head": "Dr. Rohan Iyer" },
        { "id": "dept_gen_med", "name": "General Medicine", "head": "Dr. Neelam Deshpande" },
        { "id": "dept_diag", "name": "Diagnostics", "head": "Dr. Sameer Joshi" },
        { "id": "dept_it_dh", "name": "IT & Digital Health", "head": "Akash Verma" },
        { "id": "dept_admin", "name": "Hospital Administration", "head": "Pooja Kulkarni" }
      ],
      "persons": [
        { "id": "p_anil", "name": "Dr. Anil Mehta", "headline": "Head of Cardiology", "department": "Cardiology" },
        { "id": "p_shweta", "name": "Dr. Shweta Kulkarni", "headline": "Head of Neurology", "department": "Neurology" },
        { "id": "p_rohan", "name": "Dr. Rohan Iyer", "headline": "Head of Orthopedics", "department": "Orthopedics" },
        { "id": "p_neelam", "name": "Dr. Neelam Deshpande", "headline": "Head of General Medicine", "department": "General Medicine" },
        { "id": "p_sameer", "name": "Dr. Sameer Joshi", "headline": "Head of Diagnostics", "department": "Diagnostics" },
        { "id": "p_akash", "name": "Akash Verma", "headline": "Head of IT & Digital Health", "department": "IT & Digital Health" },
        { "id": "p_pooja", "name": "Pooja Kulkarni", "headline": "Head of Administration", "department": "Hospital Administration" },
        { "id": "p_rohit", "name": "Rohit Bansal", "headline": "Contact Person", "department": "External" },
        { "id": "p_nitin", "name": "Dr. Nitin Patil", "headline": "Contact Person", "department": "External" }
      ],
      "projects": [
        { "id": "proj_pms", "name": "Patient Management System", "status": "In Progress", "technologies": ["React", "Java", "PostgreSQL"] },
        { "id": "proj_ai_dis", "name": "AI-Based Disease Prediction System", "status": "In Progress", "technologies": ["Python", "AWS"] },
        { "id": "proj_tele", "name": "Telemedicine Platform", "status": "Completed", "technologies": ["React", "Node.js", "Docker"] }
      ],
      "partners": [
        { "id": "part_medilife", "name": "MediLife Insurance", "location": "Mumbai", "contact_person": "Rohit Bansal" },
        { "id": "part_healthfirst", "name": "HealthFirst Diagnostics", "location": "Pune", "contact_person": "Dr. Nitin Patil" }
      ],
      "technologies": [
         {"name": "Electronic Medical Records", "type": "System"},
         {"name": "Hospital Information Systems", "type": "System"},
         {"name": "Python", "type": "Language"},
         {"name": "React", "type": "Framework"},
         {"name": "PostgreSQL", "type": "Database"},
         {"name": "AWS", "type": "Cloud"},
         {"name": "Docker", "type": "DevOps"},
         {"name": "Java", "type": "Language"},
         {"name": "Node.js", "type": "Runtime"}
      ]
    }

    # 3. Write Files
    print("Generating YZ Care artifacts...")
    
    with open("ontology.schema.json", "w", encoding="utf-8") as f:
        json.dump(schema, f, indent=2)
    print(f"Created: {os.path.abspath('ontology.schema.json')}")

    with open("synthetic_data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"Created: {os.path.abspath('synthetic_data.json')}")

if __name__ == "__main__":
    main()
