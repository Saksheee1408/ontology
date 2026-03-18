from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import os
import json

from src.milestone2.pipeline import RefinementPipeline
from src.milestone3.dynamic_generator import UniversalArtifactGenerator

app = FastAPI(title="Universal Ontology Generator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TextRequest(BaseModel):
    text: str

class PipelineResponse(BaseModel):
    schema_url: str
    data_url: str
    schema_preview: dict
    data_preview: dict
    entities_count: int
    relations_count: int

# Initialize Pipeline (Document ID is arbitrary for now)
pipeline = RefinementPipeline()

# Initialize Generator
generator = UniversalArtifactGenerator(output_dir=".")

@app.post("/generate", response_model=PipelineResponse)
async def generate_ontology(request: TextRequest):
    try:
        if not request.text.strip():
            raise HTTPException(status_code=400, detail="Text cannot be empty.")
            
        print(f"Processing text: {request.text[:50]}...")
        
        # 1. Run Pipeline (M1 + M2)
        # Using a fixed document ID for this demo
        result = pipeline.run(request.text, document_id="DOC_UNIVERSAL")
        
        # 2. Run Dynamic Generator (M3) DIRECTLY with Raw Text (LLM Mode)
        # We skip the specific M2 pipeline result for generation, using M2 only for validation/stats if needed.
        # But for "Pro" generation, we go text -> LLM -> JSON.
        paths = generator.generate(request.text)
        
        # We can still run M2 for stats if we want
        # result = pipeline.run(request.text, document_id="DOC_UNIVERSAL")
        
        # 3. Read previews
        with open(paths["schema"], "r") as f:
            schema_data = json.load(f)
        with open(paths["data"], "r") as f:
            synthetic_data = json.load(f)
            
        return PipelineResponse(
            schema_url=os.path.abspath(paths["schema"]),
            data_url=os.path.abspath(paths["data"]),
            schema_preview=schema_data,
            data_preview=synthetic_data,
            entities_count=len(result.entities),
            relations_count=len(result.interpreted_relations)
        )

    except Exception as e:
        print(f"Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
