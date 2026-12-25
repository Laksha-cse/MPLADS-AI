from pydantic import BaseModel, Field, ConfigDict, model_validator


class ProjectAnalysisInput(BaseModel):
    """User-entered project details for a transparent, rule-based screening."""
    model_config = ConfigDict(str_strip_whitespace=True)

    project_name: str = Field(..., min_length=2, max_length=200)
    district: str = Field(..., min_length=2, max_length=120)
    sanctioned_amount: float = Field(..., gt=0, le=1_000_000_000)
    disbursed_amount: float = Field(..., ge=0, le=1_000_000_000)
    progress_percentage: float = Field(..., ge=0, le=100)
    months_since_start: int = Field(..., ge=0, le=600)

    @model_validator(mode="after")
    def disbursal_cannot_exceed_sanction(self):
        if self.disbursed_amount > self.sanctioned_amount:
            raise ValueError("Disbursed amount cannot exceed sanctioned amount.")
        return self


class ProjectAnalysisSignal(BaseModel):
    code: str
    title: str
    explanation: str
    level: str


class ProjectAnalysisResult(BaseModel):
    analysis_type: str = "user_input_rule_based_screening"
    project_name: str
    district: str
    sanctioned_amount: float
    disbursed_amount: float
    remaining_amount: float
    disbursed_percentage: float
    progress_percentage: float
    months_since_start: int
    status: str
    summary: str
    signals: list[ProjectAnalysisSignal]
    rules_applied: list[str]
    disclaimer: str
