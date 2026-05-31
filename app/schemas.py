"""Shared Pydantic models for structured backlog output."""

from pydantic import BaseModel, Field


class UserStory(BaseModel):
    story_id: str = Field(description="Unique story ID, e.g. US-101")
    title: str = Field(description="Short imperative title for the story")
    as_a: str = Field(description="User role for 'As a ...'")
    i_want: str = Field(description="Capability for 'I want ...'")
    so_that: str = Field(description="Business value for 'So that ...'")
    status: str = Field(default="Defined", description="Story status")
    priority: str = Field(description="High, Medium, or Low")
    estimate: str = Field(description="Story point estimate, e.g. 3")
    acceptance_notes: str = Field(
        description="Bullet-style acceptance criteria or test notes"
    )


class Feature(BaseModel):
    feature_id: str = Field(description="Unique feature ID, e.g. F-01")
    name: str = Field(description="Feature name")
    description: str = Field(description="Brief feature summary")
    user_stories: list[UserStory] = Field(default_factory=list)


class RefinedBacklog(BaseModel):
    project_name: str = Field(
        default="Requirements Backlog",
        description="Short project or initiative name inferred from input",
    )
    summary: str = Field(
        default="",
        description="One-paragraph summary of the refined scope",
    )
    features: list[Feature] = Field(default_factory=list)
