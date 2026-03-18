import json
import sys
from src.milestone1.pipeline import SignalExtractionPipeline

def verify_full_generation():
    try:
        with open("synthetic_data_full.json", "r") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("Error: synthetic_data_full.json not found.")
        return

    text_parts = []
    
    # 1. Organization
    if "organization" in data:
        org = data["organization"]
        text_parts.append(
            f"{org['name']} is a {org['industry']} company based in {org['location']}, founded in {org['founded_year']}. "
            f"It has a size of {org['size']} employees and operates via {org['website']}."
        )
    
    # 2. Departments
    if "departments" in data:
        depts = data["departments"]
        dept_names = [d["name"] for d in depts]
        text_parts.append(f"The organization operates through several departments including {', '.join(dept_names)}.")
        for d in depts:
             text_parts.append(f"The {d['name']} department is led by {d['head']}. It focuses on {d['description']}.")
    
    # 3. Technologies
    if "technologies" in data:
        techs = data["technologies"]
        tech_list = [t["name"] for t in techs]
        text_parts.append(f"The company utilizes various technologies such as {', '.join(tech_list)}.")
        for t in techs:
            text_parts.append(f"{t['name']} is a {t.get('technology_type', 'technology')} used for {t['category']}.")

    # 4. Clients
    if "clients" in data:
        clients = data["clients"]
        for c in clients:
            text_parts.append(f"{c['name']} is a client in the {c['industry']} industry, located in {c['location']}. The contact person is {c['contact_person']}.")

    # 5. Projects
    if "projects" in data:
        projects = data["projects"]
        for p in projects:
            text_parts.append(f"The {p['name']} project is {p['description']}. It is currently {p['status']}.")
            # Tech stack
            if "technologies" in p:
                p_techs = [t["name"] for t in p["technologies"]]
                text_parts.append(f"This project uses {', '.join(p_techs)}.")

    # 6. Teams (map to projects)
    if "teams" in data:
        teams = data["teams"]
        for t in teams:
            # simple statement
            text_parts.append(f"The {t['name']} is responsible for its assigned project.")

    # 7. Certifications (Definitions)
    if "certifications" in data:
        certs = data["certifications"]
        for c in certs:
             text_parts.append(f"The {c['name']} is issued by {c['issuing_organization']}.")

    # 8. Persons (Detailed)
    if "persons" in data:
        persons = data["persons"]
        # Enhance person details with mapped relationships if possible, but here we iterate the list
        for p in persons:
            text_parts.append(f"{p['name']} is a {p['headline']} in the {p['department']} department.")
            text_parts.append(f"{p['name']} joined in {p.get('date_joined', 'recent years')} and is based in {p['location']}.")
            text_parts.append(f"{p['name']} has {p['experience_years']} years of experience.")
            
            # Skills
            if "skills" in p:
                skills = [s["name"] for s in p["skills"]]
                text_parts.append(f"{p['name']} specializes in {', '.join(skills)}.")
            
            # Reporting (explicit map check or implicit)
            # In the new JSON, relationships are in a separate list, but some persons have implicit 'reports_to' in previous schema. 
            # The current JSON has a 'relationships' block. We should parse that for reporting lines.
            
    # 9. Relationships (Explicit)
    if "relationships" in data:
        rels = data["relationships"]
        # Map IDs to Names
        id_map = {}
        # Populate ID map from all sections
        for section in data.values():
            if isinstance(section, list):
                for item in section:
                    if "id" in item and "name" in item:
                        id_map[item["id"]] = item["name"]
            elif isinstance(section, dict) and "id" in section: # Organization
                id_map[section["id"]] = section["name"]
        
        for r in rels:
            subj = id_map.get(r["from"], r["from"])
            obj = id_map.get(r["to"], r["to"])
            rel_type = r["type"]
            
            if rel_type == "REPORTS_TO":
                text_parts.append(f"{subj} reports to {obj}.")
            elif rel_type == "WORKS_ON":
                text_parts.append(f"{subj} works on the {obj} project.")
            elif rel_type == "MEMBER_OF":
                text_parts.append(f"{subj} is a member of the {obj}.")
                
    full_text = "\n\n".join(text_parts)
    print("--- FULL GENERATED TEXT ---")
    print(full_text)
    
    # Save text to file for inclusion in report
    with open("aurelia_full_text.txt", "w") as f:
        f.write(full_text)

if __name__ == "__main__":
    verify_full_generation()
