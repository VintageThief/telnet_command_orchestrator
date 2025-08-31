from pydantic import BaseModel
from typing import List

class CommandRequest(BaseModel):
    userId: int
    commands: List[str]

class CommandResponseSync(BaseModel):
    executionId: str
    result: List[str]
    userId: int
    status: str

class CommandResponseAsync(BaseModel):
    executionId: str

class CommandStatusResponse(BaseModel):
    executionId: str
    result: List[str]
    userId: int
    status: str

class CommandListResponse(BaseModel):
    executions: List[CommandStatusResponse]
    total: int
    page: int
    size: int