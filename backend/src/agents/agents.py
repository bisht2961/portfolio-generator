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


class Agents:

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
        print("Extract Resume Started")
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
        pattern = r"```json\s+(.*?)```"

        match = re.search(pattern, response.content, re.DOTALL)
        if not match:
            raise ValueError("No JSON block found in the LLM output.")

        json_str = match.group(1).strip()
        # Parse the response to extract structured data
        try:
            # First attempt: direct JSON parsing
            extracted_data = json.loads(json_str)
            if extracted_data:
                print("Extract Resume Completed")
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

    def design_style_template(self,state: GraphState) -> GraphState:
        """Agent to create design and style template"""
        print("Design Style Template Started")
        style_prompt = ChatPromptTemplate.from_template("""
        Based on the user's resume information and optional theme preference, 
        create a comprehensive style template for a portfolio website.

        Resume Information:
        {resume_info}

        User Theme Preference: {user_theme}

        Create a style template that includes:
        - Color palette (primary, secondary, accent colors)
        - Typography (fonts for headings, body, etc.)
        - Layout preferences (modern, minimalist, professional, creative)
        - Component styles (buttons, cards, navigation)
        - Responsive design considerations
        - Animation preferences (if any)

        Return the template as JSON with clear specifications for the coder agent.
        """)

        chain = style_prompt | self.creative_llm
        response = chain.invoke({
            "resume_info": str(state["extracted_info"]),
            "user_theme": state.get("user_theme", "professional and modern")
        })

        try:
            style_template = json.loads(response.content)
        except:
            # Create basic template if parsing fails
            style_template = {
                "color_palette": {
                    "primary": "#2563eb",
                    "secondary": "#64748b",
                    "accent": "#f59e0b"
                },
                "typography": {
                    "heading": "font-sans font-bold",
                    "body": "font-sans"
                },
                "layout": "modern",
                "components": {
                    "buttons": "rounded-lg px-4 py-2",
                    "cards": "rounded-xl shadow-lg"
                }
            }
        print("Design Style Template Completed")
        return {**state, "style_template": style_template}

    def generate_portfolio_code(self,state: GraphState) -> GraphState:
        """Agent to generate HTML and Tailwind CSS code"""
        print("Generate Portfolio Started")
        code_prompt = ChatPromptTemplate.from_template("""
        Create a complete portfolio website using HTML and Tailwind CSS based on the resume information and style template.

        Resume Information:
        {resume_info}

        Style Template:
        {style_template}

        Requirements:
        1. Create a responsive single-page application
        2. Use Tailwind CSS for styling (include CDN link)
        3. Include sections: Hero, About, Experience, Education, Skills, Projects, Contact
        4. Make it visually appealing and professional
        5. Ensure proper semantic HTML structure
        6. Include smooth scrolling navigation
        7. Make it mobile-responsive

        Return only the complete HTML code with embedded Tailwind CSS.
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
        print("Generate Portfolio Completed")
        return {**state, "generated_code": response.content}

    def validate_and_fix_code(self,state: GraphState) -> GraphState:
        """Agent to validate and fix generated code"""
        print("Validating Portfolio Started")
        validation_prompt = ChatPromptTemplate.from_template("""
        Validate the following HTML and Tailwind CSS code. Check for:
        1. Syntax errors
        2. Missing Tailwind CDN
        3. Responsive design issues
        4. Broken layout or styling
        5. Accessibility concerns
        6. Performance issues

        If errors are found, provide the fixed complete code.

        Code to validate:
        {generated_code}

        Return the validated/fixed code. If no errors, return the original code.
        """)

        try:
            chain = validation_prompt | self.llm
            response = chain.invoke({"generated_code": state["generated_code"]})
        except Exception as e:
            if "rate limit" in str(e).lower() or "tpm" in str(e).lower():
                chain = validation_prompt | self.fallback_llm
                response = chain.invoke({"generated_code": state["generated_code"]})
            else:
                raise e

        # Check if we need to iterate (simple error detection)
        errors = []
        code_to_check = response.content

        # Simple validation checks
        if "<!DOCTYPE html>" not in code_to_check:
            errors.append("Missing DOCTYPE declaration")
        if 'tailwindcss' not in code_to_check.lower():
            errors.append("Tailwind CSS not properly included")

        new_state = {
            **state,
            "validated_code": code_to_check,
            "errors": errors,
            "iterations": state.get("iterations", 0) + 1
        }

        # If errors found and we haven't exceeded max iterations, loop back
        if errors and new_state["iterations"] < 3:
            return new_state  # This will trigger the loop back to coder agent
        print("Validating Portfolio Started")
        return new_state

    def create_workflow(self):
        """Create the complete agentic workflow"""

        # Define the graph
        workflow = StateGraph(GraphState)

        # Add nodes
        workflow.add_node("resume_extractor",self.extract_resume_info)
        workflow.add_node("style_designer", self.design_style_template)
        workflow.add_node("coder", self.generate_portfolio_code)
        workflow.add_node("validator", self.validate_and_fix_code)

        # Define edges
        workflow.set_entry_point("resume_extractor")
        workflow.add_edge("resume_extractor", "style_designer")
        workflow.add_edge("style_designer", "coder")
        workflow.add_edge("coder", "validator")

        # Add conditional edge for validation feedback loop
        def should_continue(state: GraphState):
            if state.get("errors") and state.get("iterations", 0) < 3:
                return "coder"  # Go back to coder to fix errors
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