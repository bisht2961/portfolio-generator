from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Dict
import os
from src.config.env_config import GROQ_API_KEY
os.environ["GROQ_API_KEY"] = GROQ_API_KEY



# Define the shared state between agents
class PortfolioState(TypedDict):
    resume_json: Dict
    cleaned_data: Dict
    layout: Dict
    styling: Dict
    code: str

# Initialize LLM
llm = ChatGroq(
    model="qwen/qwen3-32b",
    temperature=0,
    max_tokens=None,
    reasoning_format="parsed",
    timeout=None,
    max_retries=2,
)
# --- Agent 1: Data Agent ---
def data_agent(state: PortfolioState):
    prompt = f"""
    Normalize the following resume JSON so all fields follow a consistent schema.
    Input: {state['resume_json']}
    Output schema: 
    {{
      "name": str,
      "title": str,
      "email": str,
      "links": dict,
      "summary": str,
      "skills": list[str],
      "experience": list[dict],
      "projects": list[dict],
      "education": list[dict]
    }}
    """
    response = llm.invoke(prompt)
    state["cleaned_data"] = response.content
    return state

# --- Agent 2: UI Layout Agent ---
def layout_agent(state: PortfolioState):
    prompt = f"""
    Based on this resume JSON: {state['cleaned_data']}, 
    propose a UI layout for a portfolio website.
    Example: one-page-scroll, sidebar-nav, etc.
    """
    response = llm.invoke(prompt)
    state["layout"] = response.content
    return state

# --- Agent 3: Styling Agent ---
def styling_agent(state: PortfolioState):
    prompt = f"""
    Choose a modern theme (colors, fonts, background style) for this portfolio.
    Resume data: {state['cleaned_data']}
    """
    response = llm.invoke(prompt)
    state["styling"] = response.content
    return state

# --- Agent 4: Code Generation Agent ---
def code_agent(state: PortfolioState):
    prompt = f"""
    You are a professional web designer. Your task is to create a **modern personal portfolio website** 
    as a single `index.html` file using TailwindCSS (via CDN).

    ## Requirements
    - Use a clean, responsive design (works on desktop and mobile).
    - Include these sections (only if data exists):
      1. Header (name, title, social links)
      2. About
      3. Skills (show as badges/pills)
      4. Projects (cards with name, description, tech stack, link)
      5. Experience (role, company, duration, description)
      6. Education (degree, institution, duration)
      7. Contact (email or links)
    - Use modern UI practices:
      - Centered header with bold typography
      - Grid or card layout for projects
      - Skill tags styled as rounded badges
      - Consistent spacing and padding
    - Add subtle animations:
      - Fade-in on scroll using Tailwind + CSS transitions
      - Hover effects on links/buttons
    - Color scheme:
      - Background: light gray (#f9fafb)
      - Text: dark gray (#111827)
      - Primary accent: blue (#2563eb)
    - Output ONLY the complete HTML5 document.

    ## Data
    Resume JSON:
    {state['cleaned_data']}
    """
    response = llm.invoke(prompt)
    state["code"] = response.content
    return state



# --- Build LangGraph ---
workflow = StateGraph(PortfolioState)
workflow.add_node("data_agent", data_agent)
workflow.add_node("layout_agent", layout_agent)
workflow.add_node("styling_agent", styling_agent)
workflow.add_node("code_agent", code_agent)

workflow.set_entry_point("data_agent")
workflow.add_edge("data_agent", "layout_agent")
workflow.add_edge("layout_agent", "styling_agent")
workflow.add_edge("styling_agent", "code_agent")
workflow.add_edge("code_agent", END)

app = workflow.compile()

if __name__ == "__main__":
    initial_state = {
        "resume_json": {
            "name": "Alice Johnson",
            "title": "Full Stack Developer",
            "email": "alice@example.com",
            "skills": ["Python", "React", "AWS"],
            "projects": [{"name": "Portfolio Generator", "description": "Generated portfolios",
                          "link": "https://github.com/alice"}]
        }
    }

    result = app.invoke(initial_state)
    print(result["code"])  # → React app code
