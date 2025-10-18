from typing import TypedDict, Union, Optional, Dict, Any, List


# Define the state. We use a simple TypedDict and will update keys directly.
class GraphState(TypedDict):
    """
    Represents the state of the graph for generating a single HTML file.
    """
    resume_text: str
    user_theme: Optional[str]
    extracted_info: Dict[str, Any]
    style_template: Dict[str, Any]
    generated_code: str
    validated_code: str
    errors: List[str]
    iterations: int
    code_generation_attempts: int
    generated_component_code: str
    data_model: str