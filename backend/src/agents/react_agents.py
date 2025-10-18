import io
import json
import re

import PyPDF2
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langgraph.constants import END
from langgraph.graph import StateGraph

from src.config.env_config import GROQ_MODEL, GROQ_MODEL_SMALL, GROQ_CREATIVE_MODEL
from src.model.GraphState import GraphState
from src.utils.utils import extract_json_content


class ReactAgents:

    def __init__(self):
        self.llm = ChatGroq(
            model=GROQ_MODEL,
            temperature=0,
        )
        self.fallback_llm = ChatGroq(
            model=GROQ_MODEL_SMALL,
            temperature=0,
        )
        self.creative_llm = ChatGroq(
            model=GROQ_CREATIVE_MODEL,
            temperature=0.7,
        )
        self.workflow = self.create_workflow()


    # --- Define the Agent Nodes ---
    def extract_resume_info(self,state: GraphState) -> GraphState:
        """Agent to extract information from resume PDF"""
        print("📄 Extract Resume Started")
        # print("Resume Text: ",state["resume_text"])
        extract_prompt = ChatPromptTemplate.from_template("""
        Extract the following information from the resume text:
        - Personal Information (name, email, phone, location)
        - Summary/Objective
        - Work Experience (company, position, duration, responsibilities)
        - Education (institution, degree, year)
        - Skills (technical and soft skills)
        - Projects (name, description, technologies)
        - Certifications and Awards

        Resume Text:
        {resume_text}

        Return the information in structured JSON format.
        Output Format:
        ```json
        {{}}
        ```
        """)

        try:
            chain = extract_prompt | self.llm
            response = chain.invoke({"resume_text": state["resume_text"]})
            # print(response.content)
        except Exception as e:
            if "rate limit" in str(e).lower() or "tpm" in str(e).lower():
                chain = extract_prompt | self.fallback_llm
                response = chain.invoke({"resume_text": state["resume_text"]})
            else:
                raise e
        # print("Extract prompt chain response ",response.content)
        json_str = extract_json_content(response.content)
        # Parse the response to extract structured data
        try:
            # First attempt: direct JSON parsing
            extracted_data = json.loads(json_str)
            if extracted_data:
                print("📄 Extract Resume Completed")
                return {**state, "extracted_info": extracted_data}

            # Second attempt: primary LLM (empty JSON case)
            extracted_data = self.parse_with_llm(response.content, self.llm)
            return {**state, "extracted_info": extracted_data}

        except (json.JSONDecodeError, RuntimeError) as e:
            # Handle JSON parsing errors or rate limits
            if isinstance(e, RuntimeError) and "rate limit" in str(e).lower():
                # Third attempt: fallback LLM for rate limits
                try:
                    extracted_data = self.parse_with_llm(response.content, self.fallback_llm)
                    return {**state, "extracted_info": extracted_data}
                except Exception as fallback_error:
                    print(f"Fallback LLM failed: {fallback_error}")
                    raise fallback_error
            else:
                # First attempt at LLM for JSON parsing errors
                try:
                    extracted_data = self.parse_with_llm(response.content, self.llm)
                    return {**state, "extracted_info": extracted_data}
                except RuntimeError:
                    # Rate limit during JSON recovery - use fallback
                    try:
                        extracted_data = self.parse_with_llm(response.content, self.fallback_llm)
                        return {**state, "extracted_info": extracted_data}
                    except Exception as final_error:
                        print(f"All parsing attempts failed: {final_error}")
                        raise final_error

        except Exception as e:
            # Catch any other unexpected errors
            print(f"Unexpected error during parsing: {e}")
            raise e
        print("Extract Resume Completed")
        return {**state, "extracted_info": extracted_data}

    def design_style_template(self, state: GraphState) -> GraphState:
        """Agent to create design and style template for React + Editable Data Model"""
        print("🎨 Design Style Template Started")

        style_prompt = ChatPromptTemplate.from_template("""
        Based on the user's resume information and optional theme preference, create a comprehensive design and style template for a React-based portfolio website.

        Resume Information:
        {resume_info}

        User Theme Preference: {user_theme}

        Your response should be a JSON containing:
        - color_palette:  primary, secondary, accent 
        - typography:  heading_font, body_font 
        - layout_type: (e.g., 'single-page', 'multi-tab', 'one-column')
        - components:  header: true/false, project_cards: true/false, contact_form: true/false 
        - animation_preferences:  use_animations: true/false, types: [] 
        - responsive: true

        Ensure the JSON is well-structured and complete for easy downstream use.
        Output:
        ```json 
        {{}}
        ```
        """)

        chain = style_prompt | self.creative_llm
        response = chain.invoke({
            "resume_info": str(state["extracted_info"]),
            "user_theme": state.get("user_theme", "professional and modern")
        })
        # print(response.content)
        json_str = extract_json_content(response.content)
        try:
            style_template = json.loads(json_str)
        except Exception:
            # Fallback default style template
            style_template = {
                "color_palette": {
                    "primary": "#2563eb",
                    "secondary": "#64748b",
                    "accent": "#f59e0b"
                },
                "typography": {
                    "heading_font": "font-sans font-bold",
                    "body_font": "font-sans"
                },
                "layout_type": "single-page",
                "components": {
                    "header": True,
                    "project_cards": True,
                    "contact_form": True
                },
                "animation_preferences": {
                    "use_animations": False,
                    "types": []
                },
                "responsive": True
            }

        print("🎨 Design Style Template Completed")
        return {**state, "style_template": style_template}

    def generate_portfolio_code(self, state: GraphState) -> GraphState:
        """Agent to generate React Component + data model (single attempt per invocation)"""
        print("⚡ Generate Portfolio Component and Data Model Attempt: ",state['code_generation_attempts'])
        code_prompt = ChatPromptTemplate.from_template("""
        Generate a React functional component named 'Portfolio' and a structured data model (JSON) for a developer portfolio website based on the following information.

        Resume Information:
        {resume_info}

        Style Template:
        {style_template}

        Requirements:
        1. Generate a **React functional component** using Tailwind CSS classes.
        2. The component must be returned as a **single arrow function expression** that accepts `data` as a prop:
        3. Include sections: Hero, About, Experience, Education, Skills, Projects, Contact.
        4. Provide appropriate placeholders where data model fields are mapped to component props.
        6. Generate a sample 'data.json' with realistic sample data based on the resume.
        7. Do NOT generate mailto:, tel:, or other hardcoded link prefixes. Simply output {{data.personal.email}}, {{data.personal.phone}}, etc., as plain text or inside <span>/<p> elements.
        8. Do NOT include import or export statements.
        9. Do NOT wrap the function in const Portfolio = ... or export default ....
        10. Do NOT destructure ({{ data }}) in props. Instead, assume a data variable is globally available (it will be injected automatically by React Live).
        11. The component should dynamically render from the provided data model (e.g., data.personal.name).
        
        Output Format:
        - Return a JSON object with two keys:
        ```json

          {{ "component_code": "() => ( ...JSX... )",, "data_model": {{ ... }} }}
        ```
        """)

        try:
            chain = code_prompt | self.llm
            response = chain.invoke({
                "resume_info": str(state["extracted_info"]),
                "style_template": str(state["style_template"])
            })
        except Exception as e:
            if "rate limit" in str(e).lower() or "tpm" in str(e).lower():
                chain = code_prompt | self.fallback_llm
                response = chain.invoke({
                    "resume_info": str(state["extracted_info"]),
                    "style_template": str(state["style_template"])
                })
            else:
                raise e
        try:
            json_str = extract_json_content(response.content)
            generated = json.loads(json_str)
            component_code = generated["component_code"]
            data_model = generated["data_model"]

            # print(response.content)
            print("✅ Generation attempt succeeded")
            return {
                **state,
                "generated_component_code": component_code,
                "data_model": data_model
            }
        except Exception as e:
            print(f"⚠️ Generation attempt failed: {str(e)}")
            # Do not add generated_component_code in case of failure
            return {
                **state
            }

    def validate_and_fix_code(self, state: GraphState) -> GraphState:
        """Agent to validate and fix generated code"""
        print("🔍 Validating Portfolio Code")

        validation_prompt = ChatPromptTemplate.from_template("""
        Validate the following React component code and Tailwind CSS usage. Check for:
        1. Syntax errors
        2. Missing Tailwind CDN link (or usage of Tailwind classes)
        3. Responsive design issues
        4. Broken layout or styling
        5. Accessibility concerns
        6. Performance issues

        If errors are found, provide the fixed complete code.

        Code to validate:
        {generated_component_code}

        Return a JSON object with two keys:
        ```json
        {{
          "validated_component_code": "<full validated/fixed component code>",
          "errors": ["list of detected errors"]
        }}
        ```
        """)

        try:
            chain = validation_prompt | self.llm
            response = chain.invoke({
                "generated_component_code": state.get("generated_component_code", "")
            })
        except Exception as e:
            if "rate limit" in str(e).lower() or "tpm" in str(e).lower():
                chain = validation_prompt | self.fallback_llm
                response = chain.invoke({
                    "generated_component_code": state.get("generated_component_code", "")
                })
            else:
                raise e

        try:
            json_str = extract_json_content(response.content)
            validation_result = json.loads(json_str)
            validated_code = validation_result.get("validated_component_code", "")
            errors = validation_result.get("errors", [])
        except Exception:
            # Fallback in case of invalid response
            validated_code = state.get("generated_component_code", "")
            errors = ["Failed to parse validation response"]

        return {
            **state,
            "validated_component_code": validated_code,
            "errors": errors,
            "iterations": state.get("iterations", 0) + 1
        }

    def create_workflow(self):
        """Create the complete agentic workflow"""

        # Define the graph
        workflow = StateGraph(GraphState)

        # Add nodes
        workflow.add_node("resume_extractor",self.extract_resume_info)
        workflow.add_node("style_designer", self.design_style_template)

        def increment_attempts(state: GraphState) -> GraphState:
            state["code_generation_attempts"] = state.get("code_generation_attempts", 0) + 1
            return state

        workflow.add_node("increment_attempts", increment_attempts)
        workflow.add_node("coder", self.generate_portfolio_code)
        workflow.add_node("validator", self.validate_and_fix_code)

        # Define edges
        workflow.set_entry_point("resume_extractor")
        workflow.add_edge("resume_extractor", "style_designer")
        workflow.add_edge("style_designer", "increment_attempts")
        workflow.add_edge("increment_attempts", "coder")
        workflow.add_edge("coder", "validator")

        # Add conditional edge for validation feedback loop
        def should_continue(state: GraphState):
            if state.get("generated_component_code") == "" and state["code_generation_attempts"] < 3:
                return "increment_attempts"
            return END

        workflow.add_conditional_edges("validator", should_continue)

        return workflow.compile()

    def parse_with_llm(self,text, llm_instance):
        """Helper function to parse text using specified LLM"""
        structure_prompt = ChatPromptTemplate.from_template("""
                                       Convert the following text into structured JSON format:
                                       {unstructured_text}

                                       Format should include: personal_info, summary, experience, education, skills, projects, certifications
                                       """)
        try:
            structure_chain = structure_prompt | llm_instance
            structured_response = structure_chain.invoke({"unstructured_text": text})
            pattern = r"```json\s+(.*?)```"

            match = re.search(pattern, structured_response.content, re.DOTALL)
            if not match:
                raise ValueError("No JSON block found in the LLM output.")

            json_str = match.group(1).strip()
            return json.loads(json_str)
        except Exception as e:
            if "rate limit" in str(e).lower() or "tpm" in str(e).lower():
                raise RuntimeError("Rate limit exceeded") from e
            else:
                raise e