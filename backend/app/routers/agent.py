from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.auth.deps import get_current_user_id
from app.agents.simple_agent import run_agent

router = APIRouter(prefix="/agent", tags=["agent"])

class AgentRunBody(BaseModel):
    message: str

@router.post("/run")
def agent_run(body: AgentRunBody, user_id: str = Depends(get_current_user_id)):
    # NOTE: run_agent(query, user_id) signature
    return run_agent(query=body.message, user_id=user_id)
