
from uuid import uuid4

from fastapi import FastAPI, HTTPException

from .models import MeetingRequest, FollowUpRequest, ApprovalRequest
from .analyzer import analyze_transcript
from .knowledge_client import check_existing_features
from .scope import create_sow, compare_followup
from .database import (
    initialize_database,
    save_project,
    get_project,
    save_followup,
    update_approval
)

app = FastAPI(
    title="BusinessLabs Meeting-to-SOW Agent",
    version="1.1.0",
    description="Meeting analysis, SOW generation and scope tracking."
)

initialize_database()


@app.get("/")
async def home():
    return {"message": "Meeting-to-SOW Agent is running"}


@app.get("/health")
async def health():
    return {"status": "healthy", "database": "initialized"}


@app.post("/meetings/analyze")
async def analyze_meeting(request: MeetingRequest):
    analysis = analyze_transcript(request.transcript)

    knowledge_query = " ".join(
        analysis.goals +
        [item.description for item in analysis.requirements]
    )

    knowledge_result = await check_existing_features(knowledge_query)

    project_name = request.project_name or "New Client Project"

    sow = create_sow(
        client_name=request.client_name,
        project_name=project_name,
        analysis=analysis,
        knowledge_result=knowledge_result
    )

    project_id = uuid4().hex[:10]

    save_project(
        project_id=project_id,
        client_name=request.client_name,
        project_name=project_name,
        analysis=analysis.model_dump(),
        sow=sow.model_dump(mode="json")
    )

    return {
        "project_id": project_id,
        "analysis": analysis,
        "knowledge_check": knowledge_result,
        "sow": sow
    }


@app.get("/projects/{project_id}")
async def get_project_details(project_id: str):
    project = get_project(project_id)

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return project


@app.post("/projects/{project_id}/follow-up")
async def follow_up(project_id: str, request: FollowUpRequest):
    project = get_project(project_id)

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    original_scope = project["sow"]["included_scope"]

    comparison = compare_followup(
        original_scope,
        request.transcript
    )

    save_followup(
        project_id,
        request.transcript,
        comparison
    )

    return comparison


@app.post("/projects/{project_id}/approve")
async def approve_project(
    project_id: str,
    request: ApprovalRequest
):
    if not get_project(project_id):
        raise HTTPException(status_code=404, detail="Project not found")

    update_approval(
        project_id,
        request.approved,
        request.comments
    )

    return {
        "project_id": project_id,
        "approved": request.approved,
        "status": "approved" if request.approved else "rejected",
        "message": (
            "SOW approval recorded."
            if request.approved
            else "SOW rejected. Revisions are required."
        )
    }
