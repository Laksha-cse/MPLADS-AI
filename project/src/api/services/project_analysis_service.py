"""Transparent screening rules for project details entered by a user."""

from ..models.project_analysis import (
    ProjectAnalysisInput,
    ProjectAnalysisResult,
    ProjectAnalysisSignal,
)


def analyze_project(project: ProjectAnalysisInput) -> ProjectAnalysisResult:
    disbursed_percentage = project.disbursed_amount / project.sanctioned_amount * 100
    signals: list[ProjectAnalysisSignal] = []

    # These are explicit screening thresholds for this feature, not model outputs.
    if project.months_since_start <= 12:
        expected_progress = 10
    elif project.months_since_start <= 18:
        expected_progress = 25
    else:
        expected_progress = 50
    if project.months_since_start > 6 and project.progress_percentage < expected_progress:
        signals.append(ProjectAnalysisSignal(
            code="LOW_PROGRESS_FOR_AGE",
            title="Reported progress is below the screening threshold",
            explanation=(
                f"For a project {project.months_since_start} months old, this screening uses "
                f"{expected_progress}% as its minimum progress reference; the entered progress is "
                f"{project.progress_percentage:g}%. Check the approved schedule and latest site records."
            ),
            level="review",
        ))

    progress_gap = disbursed_percentage - project.progress_percentage
    if disbursed_percentage >= 25 and progress_gap >= 25:
        signals.append(ProjectAnalysisSignal(
            code="DISBURSAL_PROGRESS_GAP",
            title="Disbursal share is ahead of reported physical progress",
            explanation=(
                f"Entered disbursal is {disbursed_percentage:.1f}% of the sanctioned amount, "
                f"{progress_gap:.1f} percentage points above the entered physical progress. "
                "Reconcile payment records, work stages, and measurement documents."
            ),
            level="review",
        ))

    if signals:
        status = "Review suggested"
        summary = f"{len(signals)} rule-based screening signal(s) need human verification."
    else:
        status = "No configured warning"
        summary = "The entered values did not trigger the screening rules listed below. This is not a certification that the project is on track."

    return ProjectAnalysisResult(
        project_name=project.project_name,
        district=project.district,
        sanctioned_amount=project.sanctioned_amount,
        disbursed_amount=project.disbursed_amount,
        remaining_amount=project.sanctioned_amount - project.disbursed_amount,
        disbursed_percentage=round(disbursed_percentage, 1),
        progress_percentage=project.progress_percentage,
        months_since_start=project.months_since_start,
        status=status,
        summary=summary,
        signals=signals,
        rules_applied=[
            "Progress reference: after 6 months, less than 10% at months 7–12, less than 25% at months 13–18, or less than 50% after 18 months triggers review.",
            "Disbursal-progress gap: disbursal at least 25% of sanction and at least 25 percentage points above reported physical progress triggers review.",
        ],
        disclaimer=(
            "This is a rule-based screening of values entered by the user. It is not the existing AI/model output, "
            "does not read or verify official project records, and is not evidence of fraud or wrongdoing. "
            "Verify against official records and site evidence before taking action."
        ),
    )

