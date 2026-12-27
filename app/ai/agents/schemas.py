from pydantic import BaseModel, Field


class ResearchPlanOutput(BaseModel):
    rewritten_query: str = Field(min_length=1)
    questions: list[str] = Field(min_length=1, max_length=5)
    plan_steps: list[str] = Field(min_length=1, max_length=8)


class EvidenceFinding(BaseModel):
    claim: str
    evidence: str
    source_refs: list[str] = Field(default_factory=list)


class AnalysisOutput(BaseModel):
    summary: str
    key_findings: list[EvidenceFinding] = Field(default_factory=list, max_length=12)
    limitations: list[str] = Field(default_factory=list, max_length=10)


class DraftOutput(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    body: str = Field(min_length=1)


class ReviewOutput(BaseModel):
    approved: bool
    issues: list[str] = Field(default_factory=list, max_length=10)
    additional_questions: list[str] = Field(default_factory=list, max_length=5)
