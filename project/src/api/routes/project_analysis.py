"""User-entered project screening endpoint."""

from fastapi import APIRouter

from ..models.project_analysis import ProjectAnalysisInput, ProjectAnalysisResult
from ..services.project_analysis_service import analyze_project

router = APIRouter(prefix="/projects", tags=["User-Entered Project Screening"])


@router.post(
    "/analyse",
    response_model=ProjectAnalysisResult,
    summary="Screen user-entered project details using explicit rules",
)
def analyse_project_endpoint(project: ProjectAnalysisInput) -> ProjectAnalysisResult:
    return analyze_project(project)
