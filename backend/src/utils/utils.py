import io
import re
from copy import deepcopy
import PyPDF2
from src.model.GraphState import GraphState


def read_pdf_content(pdf_file) -> str:
    """Helper function to read PDF content"""
    pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_file.read()))
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() + "\n"
    return text


def read_pdf_content_from_bytes(pdf_content: bytes) -> str:
    """Helper function to read PDF content from bytes"""
    import PyPDF2
    import io

    pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_content))
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() + "\n"
    return text

def clean_up_final_state(state: dict) -> dict:
    remove_keys = [
        'resume_text',
        "extracted_info",
        "style_template",
        "generated_code",
        "errors",
        "iterations",
        "validated_code",
        "code_generation_attempts",
        "generated_component_code"
    ]

    clean_state = deepcopy(state)

    raw_code = clean_state.get("generated_component_code", "")

    # 1. Remove imports and exports
    code_no_imports = re.sub(r"import\s+.*;\n?", "", raw_code)
    code_no_exports = re.sub(r"export\s+default\s+", "", code_no_imports)

    # 2. Remove data.json import, replace with "data"
    code_no_data_import = re.sub(r"import\s+data\s+from\s+['\"].*['\"];\n?", "", code_no_exports)
    code_with_data = code_no_data_import.replace("data.", "data.")  # noop, but ensures no missing refs

    # 3. Ensure we call render() at the end if a component exists
    if "Portfolio" in code_with_data and "render(" not in code_with_data:
        code_with_data += "\n\nrender(<Portfolio />);"

    clean_state["html"] = code_with_data.strip()

    # 4. Drop unneeded keys
    for key in remove_keys:
        clean_state.pop(key, None)

    return clean_state


def extract_json_content(content):
    pattern = r"```json\s+(.*?)```"

    match = re.search(pattern, content, re.DOTALL)
    if not match:
        raise ValueError("No JSON block found in the LLM output.")

    return match.group(1).strip()