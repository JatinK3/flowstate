from typing import Optional
from pydantic import BaseModel, Field

class TaskCreate(BaseModel):
    id: Optional[int] = Field(None, description="The id of the task")
    title: str = Field(..., description="The title of the task")
    description: str = Field(..., description="The description of the task")
    status: Optional[str] = Field('draft', description="The status of the task")

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, description="The title of the task")
    description: Optional[str] = Field(None, description="The description of the task")
    # Status is intentionally excluded to enforce state-driven updates
