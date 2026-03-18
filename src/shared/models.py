from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field, ConfigDict

class EntitySignal(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    id: str = Field(..., description="Unique identifier for the entity (e.g., E1)")
    label: str = Field(..., description="The text label of the entity")
    type: str = Field(..., description="The type of the entity (Person, Organization, etc.)")
    source_sentence: Optional[str] = Field(None, description="ID of the sentence where this entity was found")

class RelationSignal(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    id: str = Field(..., description="Unique identifier for the relation (e.g., R1)")
    from_entity: str = Field(..., alias="from", description="ID of the source entity")
    to_entity: str = Field(..., alias="to", description="ID of the target entity")
    raw_signal: str = Field(..., description="The raw verb or linguistic pattern found")
    normalized_signal: Optional[str] = Field(None, description="The semantic meaning after normalization (if applicable)")
    confidence_hint: Optional[str] = Field(None, description="Confidence level (low, medium, high)")
    source_sentence: Optional[str] = Field(None, description="ID of the sentence where this signal was found")

class ContextSignal(BaseModel):
    relation_id: str = Field(..., description="ID of the relation this context applies to")
    tense: Optional[str] = Field(None, description="Verb tense (past, present, future)")
    negated: bool = Field(False, description="Whether the relation is negated")
    modality: Optional[str] = Field(None, description="Modal verbs (can, may, should)")

class SignalMetadata(BaseModel):
    document_id: str = Field(..., description="Unique identifier for the document")
    domain: str = Field("general", description="Domain of the text")

class SignalResponse(BaseModel):
    metadata: SignalMetadata
    entities: List[EntitySignal] = []
    relation_signals: List[RelationSignal] = []
    context_signals: List[ContextSignal] = []

# Constants for Semantic Intent (Extensible)
class SemanticIntent:
    EMPLOYMENT = "Employment"
    LEADERSHIP = "Leadership"
    ROLE_ASSIGNMENT = "RoleAssignment"
    TEAM_MEMBERSHIP = "TeamMembership"
    SKILL_ASSOCIATION = "SkillAssociation"
    EXIT = "Exit"
    METRIC = "Metric"
    METRIC = "Metric"
    REPORTING_LINE = "ReportingLine"
    TYPE_DEFINITION = "TypeDefinition"
    UNKNOWN = "Unknown"
    GENERAL_RELATION = "GeneralRelation"

    # New Intents for Hugging Face Interpreter
    PROJECT_ASSIGNMENT = "ProjectAssignment"
    LOCATION_ASSIGNMENT = "LocationAssignment"
    ACQUISITION = "Acquisition"
    PARTNERSHIP = "Partnership"
    REPORTING = "Reporting"

    # Deprecated/Mapped aliases
    SKILL = SKILL_ASSOCIATION
    MEMBERSHIP = TEAM_MEMBERSHIP
    ORGANIZATIONAL_STRUCTURE = REPORTING_LINE

class InterpretedRelation(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    subject: str = Field(..., description="Label of the subject entity")
    semantic_intent: str = Field(..., description="The classified semantic intent")
    proposed_relation: str = Field(..., description="The proposed relation label")
    object: str = Field(..., description="Label of the object entity")
    confidence: float = Field(..., description="Confidence score (0.0 - 1.0)")
    rationale: str = Field(..., description="Reasoning for the interpretation")
    status: Optional[str] = Field(None, description="Contextual status (e.g., historical, negated)")
    source_relation_id: str = Field(..., description="ID of the raw relation signal")

class RefinedSignalResponse(BaseModel):
    interpreted_relations: List[InterpretedRelation] = []
    entities: List[EntitySignal] = []

# --- Milestone 3: Dynamic Schema Models ---

class SchemaProperty(BaseModel):
    name: str = Field(..., description="Name of the property (e.g., date, revenue)")
    data_type: str = Field(..., description="Inferred data type (string, number, date)")
    description: Optional[str] = None

class SchemaEntityType(BaseModel):
    name: str = Field(..., description="The name of the entity type (e.g., Person, Organization)")
    properties: List[SchemaProperty] = []
    description: Optional[str] = None

class SchemaRelationType(BaseModel):
    name: str = Field(..., description="The name of the relationship (e.g., REPORTS_TO)")
    source_type: str = Field(..., description="Expected source entity type")
    target_type: str = Field(..., description="Expected target entity type")
    description: Optional[str] = None

class DynamicSchema(BaseModel):
    version: str = Field("2.0", description="Schema version")
    node_types: Dict[str, SchemaEntityType] = Field(default_factory=dict, description="Dictionary of node type definitions")
    relationships: Dict[str, SchemaRelationType] = Field(default_factory=dict, description="Dictionary of relationship definitions")

class SyntheticInstance(BaseModel):
    id: str
    type: str # Entity Type
    properties: Dict[str, Any] = {}
    relations: Dict[str, Any] = {} # Key: relation_name, Val: target_id or list of target_ids


