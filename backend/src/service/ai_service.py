import json
import re
import tempfile

from fastapi import UploadFile

from src.agents.agents import Agents
from src.agents.react_agents import ReactAgents
from src.model.GraphState import GraphState
from src.utils.utils import read_pdf_content


async def get_portfolio(resume: UploadFile,theme_prompt:str):
    # Read PDF content
    resume_text = read_pdf_content(resume.read())
    # agents = Agents()
    agents = ReactAgents()
    # Initialize state
    initial_state = GraphState(
        resume_text=resume_text,
        user_theme=theme_prompt,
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

    # Execute workflow
    final_state = await agents.workflow.ainvoke(initial_state)
    print(final_state)
    return {
        "portfolio_code": final_state["validated_code"],
        "style_template": final_state["style_template"],
        "extracted_info": final_state["extracted_info"],
        "iterations": final_state["iterations"],
        "errors": final_state["errors"]
    }




