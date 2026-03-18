import json

def inspect():
    try:
        data = json.load(open("d:\\ontology\\aurelia_v2_output.json"))
    except Exception as e:
        print(f"Error loading JSON: {e}")
        return

    entities = data.get("entities", [])
    relations = data.get("interpreted_relations", [])
    
    output_text = ""
    output_text += f"Total Entities: {len(entities)}\n"
    output_text += f"Total Relations: {len(relations)}\n\n"
    
    # Check Docker
    docker = [e for e in entities if "docker" in e["label"].lower()]
    output_text += f"Docker Entities: {[e['label'] + ' (' + e['type'] + ')' for e in docker]}\n"
    
    # Check Containerization
    cont = [e for e in entities if "containerization" in e["label"].lower()]
    output_text += f"Containerization Entities: {[e['label'] + ' (' + e['type'] + ')' for e in cont]}\n\n"
    
    # Check Relations
    output_text += "Relations for Docker:\n"
    for r in relations:
        if "docker" in r["subject"].lower() or "docker" in r["object"].lower():
            output_text += f"- {r['subject']} --[{r['proposed_relation']}]--> {r['object']} (Intent: {r['semantic_intent']})\n"
            
    with open("d:\\ontology\\docker_status.txt", "w") as f:
        f.write(output_text)
    print("Wrote status to docker_status.txt")

if __name__ == "__main__":
    inspect()
