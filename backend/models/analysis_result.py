from pydantic import BaseModel, ConfigDict

from backend.models.requirement import Requirement
from backend.models.user_story import UserStory
from backend.models.analysis_issue import AnalysisIssue
from backend.models.clarification_question import ClarificationQuestion


class AnalysisResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    requirements: list[Requirement]
    user_stories: list[UserStory]
    issues: list[AnalysisIssue]
    clarification_questions: list[ClarificationQuestion]