import json
import uuid
from pathlib import Path
from typing import Optional, Dict, Any

from fastapi import APIRouter, File, UploadFile, HTTPException, Form, BackgroundTasks
from starlette.responses import FileResponse

from src.agents.agents import Agents
from src.agents.react_agents import ReactAgents
from src.model.GraphState import GraphState
from src.utils.utils import read_pdf_content_from_bytes, clean_up_final_state

router = APIRouter(
    prefix='/ai',
    tags=['Agentic Workflow API'],
)

job_statuses = {}
portfolio_results = {}
agents = Agents()


@router.post("/complete-generate-portfolio")
async def generate_portfolio( resume: UploadFile = File(...),
        theme: Optional[str] = Form("")):
    # Read PDF content
    content = await resume.read()
    resume_text = read_pdf_content_from_bytes(content)
    react_agents = ReactAgents()
    # Initialize state
    initial_state = GraphState(
        resume_text=resume_text,
        user_theme=theme,
        extracted_info={},
        style_template={},
        generated_code="",
        validated_code="",
        errors=[],
        iterations=0,
        code_generation_attempts=0,
        generated_component_code="",
        data_model=""
    )
    final_state = await react_agents.workflow.ainvoke(initial_state)
    final_state = clean_up_final_state(final_state)

    return final_state


@router.post("/generate-portfolio", response_model=Dict[str, Any])
async def generate_portfolio(
        background_tasks: BackgroundTasks,
        resume: UploadFile = File(...),
        theme: Optional[str] = Form("")
):
    """
    Generate a portfolio website from a resume PDF with optional theme.
    Returns a job ID that can be used to check status and retrieve results.
    """
    # Validate file type
    if resume.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )

    # Generate a unique job ID
    job_id = str(uuid.uuid4())

    # Store initial job status
    job_statuses[job_id] = {
        "status": "processing",
        "message": "Starting resume processing"
    }

    # Start the processing in the background
    background_tasks.add_task(
        process_portfolio_generation,
        job_id,
        await resume.read(),
        theme
    )

    return {
        "job_id": job_id,
        "status": "processing",
        "message": "Portfolio generation started"
    }


async def process_portfolio_generation(job_id: str, pdf_content: bytes, theme: Optional[str] = None):
    """
    Background task to process the portfolio generation
    """
    try:
        # Update status
        job_statuses[job_id] = {
            "status": "processing",
            "message": "Extracting resume information"
        }

        # Read PDF content
        resume_text = read_pdf_content_from_bytes(pdf_content)

        # Initialize state
        initial_state = GraphState(
            resume_text=resume_text,
            user_theme=theme,
            extracted_info={},
            style_template={},
            generated_code="",
            validated_code="",
            errors=[],
            iterations=0
        )

        # Update status
        job_statuses[job_id] = {
            "status": "processing",
            "message": "Designing portfolio style"
        }

        # Execute workflow
        final_state = await agents.workflow.ainvoke(initial_state)

        # Update status
        job_statuses[job_id] = {
            "status": "processing",
            "message": "Generating final portfolio files"
        }

        # Generate output files
        output_dir = Path(f"output/{job_id}")
        output_dir.mkdir(parents=True, exist_ok=True)

        # Save HTML file
        html_file = output_dir / "index.html"
        html_file.write_text(final_state["validated_code"], encoding="utf-8")

        # Save style template
        style_file = output_dir / "style_template.json"
        style_file.write_text(json.dumps(final_state["style_template"], indent=2), encoding="utf-8")

        # Save extracted info
        info_file = output_dir / "extracted_info.json"
        info_file.write_text(json.dumps(final_state["extracted_info"], indent=2), encoding="utf-8")

        # Store results
        portfolio_results[job_id] = {
            "html_file": str(html_file),
            "style_template": final_state["style_template"],
            "extracted_info": final_state["extracted_info"],
            "iterations": final_state["iterations"],
            "errors": final_state["errors"]
        }

        # Update status to completed
        job_statuses[job_id] = {
            "status": "completed",
            "message": "Portfolio generation completed successfully"
        }

    except Exception as e:
        # Update status to failed
        job_statuses[job_id] = {
            "status": "failed",
            "message": f"Error during portfolio generation: {str(e)}"
        }




@router.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    return {"status": "healthy", "message": "Portfolio Generator API is running"}