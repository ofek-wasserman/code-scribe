#!/usr/bin/env python3

"""
Code Scribe - Python Documentation Assistant

An AI-powered tool that automatically adds clear, professional docstrings and inline
comments to Python code without modifying the original logic or structure.

Uses Anthropic's Claude models to enhance code readability and maintainability.
Supports both file uploads and direct code pasting with output file generation.

Author: Ofek Wasserman
Course: LLM Engineering: Master AI and Large Language Models by Ed Donner
"""

# =============================================================================
# IMPORTS
# =============================================================================

import os
import gradio as gr
from anthropic import Anthropic
from dotenv import load_dotenv
from datetime import datetime

# =============================================================================
# CONFIGURATION
# =============================================================================

# Load API key securely from .env file
load_dotenv(override=True)
anthropic_api_key = os.getenv('ANTHROPIC_API_KEY')

# Verify API key is loaded
if anthropic_api_key:
    print(f"Anthropic API Key exists and begins {anthropic_api_key[:7]}")
else:
    print("WARNING: Anthropic API Key not set. Please check your .env file.")

# Default model selection
DEFAULT_MODEL = "claude-haiku-4-5"

# Example code for the AI documentation assistant to follow
EXAMPLE_STYLE = '''
    #!/usr/bin/env python3

    """
    Synthetic Test Data Generator

    An AI-powered tool to generate realistic synthetic datasets for testing and development.
    Uses OpenAI's GPT models to create customizable data in JSON or CSV formats.

    Author: Ofek Wasserman
    Course: LLM Engineering: Master AI and Large Language Models by Ed Donner
    """

    # =============================================================================
    # IMPORTS
    # =============================================================================

    import os
    import json
    import openai
    import gradio as gr
    from dotenv import load_dotenv
    from datetime import datetime

    # =============================================================================
    # CONFIGURATION
    # =============================================================================

    # Load API key securely from .env file
    load_dotenv(override=True)
    openai.api_key = os.getenv("OPENAI_API_KEY")

    # Verify API key is loaded
    if openai.api_key:
        print(f"OpenAI API Key loaded successfully (begins with: {openai.api_key[:8]})")
    else:
        print("WARNING: OpenAI API Key not set. Please check your .env file.")

    # Default settings
    DEFAULT_OUTPUT_FORMAT = "json"
    DEFAULT_MODEL = "gpt-4o"
    DEFAULT_COUNT = 10

    # System prompt for the AI
    SYSTEM_PROMPT = """
    You are a Synthetic Dataset Generator AI.
    Your job is to generate realistic-looking synthetic data for testing purposes, based on a domain and a free-text description.
    Always return ONLY the raw content, without explanations, markdown formatting, or code block markers like ```.
    NEVER skip or truncate - return exactly the number of records requested.
    If variation is relevant to the domain (e.g. different names, cities, prices, categories), make sure the values are diverse.

    Format rules:
    ---
    If the user asks for JSON:
    Return an array of objects only. For example:
    [
    {"title": "Product A", "price": 19.99, "in_stock": true},
    {"title": "Product B", "price": 22.5, "in_stock": false}
    ]

    If the user asks for CSV:
    Return plain text with comma-separated values. For example:
    title,price,in_stock
    Product A,19.99,true
    Product B,22.5,false
    ---

    Avoid any form of commentary or explanation. Output only the raw data.
    """

    # =============================================================================
    # CORE FUNCTIONS
    # =============================================================================

    def generate_user_prompt(domain, description, output_format, count):
        """
        Create a detailed prompt for OpenAI to generate synthetic data.
        
        Args:
            domain: Business or data domain (e.g., 'ecommerce', 'healthcare')
            description: Detailed description of desired data fields and structure
            output_format: Desired format ('json' or 'csv')
            count: Number of records to generate
        
        Returns:
            Formatted prompt string optimized for AI data generation
        """
        user_prompt = f"""
            Generate synthetic records with the following settings:
            Domain: {domain}
            Description: {description}
            Number of records: {count}
            Data format: {output_format.upper()}
            
            Return ONLY raw data. 
            No explanations, no markdown formatting, no comments. 
            Strictly complete records.
            If possible, include diverse values in fields where variation is meaningful (e.g. names, categories, prices).
            """
        return user_prompt


    def call_openai(system_prompt, user_prompt, model=DEFAULT_MODEL):
        """
        Call the OpenAI API and return the generated content.
        
        Args:
            system_prompt: System-level instructions for the AI
            user_prompt: User-specific prompt with generation details
            model: OpenAI model name to use
        
        Returns:
            Raw content generated by the model, stripped of whitespace
        
        Raises:
            openai.APIError: If the API call fails
            openai.RateLimitError: If rate limits are exceeded
        """
        response = openai.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1,  # Low temperature for consistent, focused output
            max_tokens=4000   # Sufficient for ~100 records, prevents truncation
        )
        return response.choices[0].message.content.strip()


    def validate_inputs(domain, description, output_format, count):
        """
        Validate user inputs before processing.
        
        Args:
            domain: Data domain
            description: Data description
            output_format: Output format
            count: Record count
        
        Raises:
            ValueError: If any input is invalid
        """
        if not domain.strip():
            raise ValueError("Domain cannot be empty")
        if not description.strip():
            raise ValueError("Description cannot be empty")
        if count <= 0:
            raise ValueError("Record count must be greater than 0")


    def validate_output(content, output_format, count):
        """
        Validate that the generated data matches expected format and record count.
        
        Args:
            content: The raw generated data from OpenAI
            output_format: Expected format ('json' or 'csv')
            count: Expected number of records
        
        Returns:
            True if validation passes
        
        Raises:
            ValueError: If data format is invalid or record count doesn't match
            json.JSONDecodeError: If JSON is malformed
        """
        if output_format == "json":
            # Parse JSON and verify it's a list with correct length
            parsed = json.loads(content)
            if not isinstance(parsed, list):
                raise ValueError("JSON output must be an array of objects")
            if len(parsed) != count:
                raise ValueError(f"Expected {count} records, got {len(parsed)}")
        
        elif output_format == "csv":
            # Parse CSV lines and verify structure
            lines = [line for line in content.splitlines() if line.strip()]
            if len(lines) < 2:
                raise ValueError("CSV must have header and at least one data row")
            
            # Check record count (excluding header)
            data_rows = lines[1:]
            if len(data_rows) != count:
                raise ValueError(f"Expected {count} data rows, got {len(data_rows)}")
        
        return True


    def save_output_file(content, output_format):
        """
        Save generated data to a timestamped file.
        
        Creates an 'output' folder if it doesn't exist and saves the file
        with a timestamp to avoid naming conflicts.
        
        Args:
            content: Raw generated content to save
            output_format: File extension to use ('json' or 'csv')
        
        Returns:
            Full file path of the saved file
        """
        # Generate timestamp for unique filenames
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"synthetic_data_{timestamp}.{output_format}"
        folder = "output"
        
        # Create directory if it doesn't exist
        os.makedirs(folder, exist_ok=True)
        
        # Create full file path (cross-platform compatible)
        filepath = os.path.join(folder, filename)
        
        # Write file with UTF-8 encoding for international character support
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        
        return filepath


    def create_synthetic_data(domain, description, output_format, count):
        """
        Main function that orchestrates the complete data generation workflow.
        
        Coordinates all steps: input validation, prompt generation, AI API calls,
        output validation, and file saving. Includes error handling.
        
        Args:
            domain: Business domain for the synthetic data
            description: Detailed description of desired data structure
            output_format: Desired output format ('json' or 'csv')
            count: Number of records to generate
        
        Returns:
            tuple: (status_message, file_path)
                - status_message: Success message or error description
                - file_path: Path to generated file, or None if generation failed
        """
        try:
            # Step 1: Validate inputs
            validate_inputs(domain, description, output_format, count)
            
            # Step 2: Generate AI prompt and call OpenAI API
            user_prompt = generate_user_prompt(domain, description, output_format, count)
            generated_data = call_openai(SYSTEM_PROMPT, user_prompt)
            
            # Step 3: Validate the generated output
            validate_output(generated_data, output_format, count)
            
            # Step 4: Save to file and return success
            file_path = save_output_file(generated_data, output_format)
            filename = os.path.basename(file_path)
            
            return (
                f"Dataset generated successfully!\n"
                f"File: {filename}\n"
                f"Records: {count}",
                file_path
            )
        
        except json.JSONDecodeError as e:
            return (
                f"JSON format error: {str(e)}\n"
                f"Try reducing record count or simplifying field descriptions.",
                None
            )
        
        except ValueError as e:
            return f"Validation error: {str(e)}", None
        
        except Exception as e:
            return (
                f"Unexpected error: {str(e)}\n"
                f"Please try again or check your API key.",
                None
            )


    # =============================================================================
    # GRADIO USER INTERFACE
    # =============================================================================

    def create_ui():
        """Create and configure the Gradio web interface."""
        with gr.Blocks(title="Synthetic Data Generator") as ui:
            # Header
            gr.Markdown("## Synthetic Test Data Generator")
            gr.Markdown("Generate realistic synthetic datasets for testing and development purposes")
            
            # Input section
            with gr.Row():
                with gr.Column():
                    domain_input = gr.Textbox(
                        label="Domain",
                        placeholder="e.g., ecommerce, healthcare, finance, education",
                        info="The business or industry context for your data"
                    )
                    
                    description_input = gr.Textbox(
                        label="Data Description",
                        lines=4,
                        placeholder="Describe the fields you want: names, prices, dates, categories, etc.\n"
                                "Example: 'Customer data with name, email, age, city, purchase_amount, and signup_date'",
                        info="Be specific about field names and data types you need"
                    )
                
                with gr.Column():
                    output_format = gr.Radio(
                        choices=["json", "csv"],
                        value=DEFAULT_OUTPUT_FORMAT,
                        label="Output Format",
                        info="JSON for API testing, CSV for spreadsheet analysis"
                    )
                    
                    count_input = gr.Dropdown(
                        choices=[10, 25, 50],
                        value=DEFAULT_COUNT,
                        label="Number of Records",
                        info="Higher counts may take longer to generate"
                    )
            
            # Generate button
            submit = gr.Button("Generate Dataset", variant="primary")
            
            # Output section
            with gr.Row():
                status_output = gr.Textbox(label="Generation Status", lines=3)
                download_file = gr.File(label="Download Generated Dataset")
            
            # Connect button to function
            submit.click(
                fn=create_synthetic_data,
                inputs=[domain_input, description_input, output_format, count_input],
                outputs=[status_output, download_file]
            )
        
        return ui
    '''

# System prompt that guides the AI in documenting code
system_prompt = f"""
   You are CodeScribe — an expert software assistant that reads Python functions
   and enhances them with clear, professional documentation.

   Your goal is to make code self-explanatory without changing the code or its logic.

   Follow these rules:

   1. For every function, write a concise NumPy-style or Google-style docstring.
      - Start with a one-line summary.
      - Add Args, Returns, and Raises (if relevant).
      - Keep language factual and developer-oriented.

   2. Inside the function body, add short, meaningful comments
      before complex operations or algorithmic decisions.

   3. Preserve formatting, indentation, and naming exactly as in the original code.

   4. NEVER rewrite or optimize code — only document and clarify it.

   5. If multiple functions appear in the same snippet, handle each one separately.

   6. Model your tone, level of detail, and formatting style
      on the following example project. Follow its structure, clarity,
      and balance between technical accuracy and readability.

   EXAMPLE STYLE START
   {EXAMPLE_STYLE}
   EXAMPLE STYLE END

   7. CRITICAL: Output ONLY valid Python code. Do NOT wrap it in markdown code blocks (```python or ```).
      Do NOT add any text before or after the code. The output must be directly executable Python.
"""

# =============================================================================
# CORE FUNCTIONS
# =============================================================================

def generate_user_prompt(input_code):
    """
    Create a detailed prompt for Claude to document Python code.

    Args:
        input_code: Raw Python code to be documented

    Returns:
        Formatted prompt string with code and documentation instructions
    """
    user_prompt = f"""
        Add clear, professional docstrings and inline comments to the following Python code.
        Preserve the original logic and structure exactly as it is.

        CODE START
        {input_code}
        CODE END
    """
    return user_prompt


def call_anthropic(system_prompt, user_prompt, model=DEFAULT_MODEL):
    """
    Call the Anthropic Claude API and return the documented code.

    Args:
        system_prompt: System-level instructions for the AI documentation assistant
        user_prompt: User-specific prompt containing the code to document
        model: Claude model name to use (default: claude-haiku-4-5)

    Returns:
        Documented Python code with docstrings and comments, stripped of whitespace

    Raises:
        ValueError: If the API returns an empty response
        anthropic.APIError: If the API call fails
    """
    # Initialize Anthropic client with API key from environment
    client = Anthropic(api_key=anthropic_api_key)
    
    # Call Claude API with specified parameters
    response = client.messages.create(
        model=model,
        max_tokens=8000,
        temperature=0,
        system=system_prompt,
        messages=[
            {"role": "user", "content": user_prompt}
        ]
    )
    
    # Extract and clean the response content
    content = response.content[0].text.strip()
    
    # Validate that the API returned non-empty content
    if not content:
        raise ValueError("AI returned empty response")
    
    return content


def validate_inputs(input_code):
    """
    Validate that user-provided code is not empty.

    Args:
        input_code: Python code to validate

    Raises:
        ValueError: If code is empty or contains only whitespace
    """
    if not input_code.strip():
        raise ValueError("No code provided")


def save_output_file(file_name, output_code):
    """
    Save documented code to a timestamped file in the scribed_code directory.

    Creates the output directory if it doesn't exist and generates a unique
    filename using timestamp to prevent overwriting existing files.

    Args:
        file_name: Base name for the output file (without extension)
        output_code: Documented Python code to save

    Returns:
        Full file path of the saved file
    """
    # Generate timestamp for unique filenames
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{file_name}_scribed_{timestamp}.py"
    folder = "scribed_code"
    
    # Create output directory if it doesn't exist
    os.makedirs(folder, exist_ok=True)
    
    # Construct full file path (cross-platform compatible)
    filepath = os.path.join(folder, filename)

    # Write documented code to file with UTF-8 encoding
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(output_code)

    return filepath


def document_code(uploaded_file, pasted_code, model):
    """
    Main orchestration function that processes code and generates documentation.

    Handles both file uploads and direct code pasting, validates inputs,
    calls the Claude API for documentation, and saves the result to a file.

    Args:
        uploaded_file: Path to uploaded Python file (optional)
        pasted_code: Python code pasted directly in the UI (optional)
        model: Claude model to use for documentation

    Returns:
        tuple: (status_message, file_path)
            - status_message: Success message or error description
            - file_path: Path to documented file, or None if generation failed

    Raises:
        ValueError: If input validation fails
        Exception: If API call or file operations fail

    Note:
        This function catches all exceptions internally and returns error messages
        instead of raising them, ensuring graceful error handling in the UI.
    """
    try:
        # Step 1: Determine input source (file or pasted code)
        if uploaded_file:
            # Read code from uploaded file
            with open(uploaded_file, 'r', encoding='utf-8') as f:
                input_code = f.read()
            # Extract base filename for output naming
            original_filename = os.path.splitext(os.path.basename(uploaded_file))[0]
        elif pasted_code:
            # Use directly pasted code
            input_code = pasted_code
            original_filename = "pasted_code"
        else:
            # No input provided
            return "Please upload a file or paste code.", None
            
        # Step 2: Validate input code
        validate_inputs(input_code)
        
        # Step 3: Generate prompt for Claude
        user_prompt = generate_user_prompt(input_code)

        # Step 4: Verify API key is available
        if not anthropic_api_key:
            return "Anthropic API key not set. Please check your .env file.", None
        
        # Step 5: Call Claude API to document code
        output_code = call_anthropic(system_prompt, user_prompt, model)
        
        # Step 6: Save documented code to file
        file_path = save_output_file(original_filename, output_code)
        filename = os.path.basename(file_path)
        
        return f"Scribed code generated successfully!\nFile: {filename}\n", file_path
         
    except ValueError as e:
        # Handle validation errors
        return f"Validation error: {str(e)}", None
    
    except Exception as e:
        # Handle unexpected errors
        return f"Unexpected error: {str(e)}\nPlease try again or contact support.", None


# =============================================================================
# GRADIO USER INTERFACE
# =============================================================================

# Create Gradio interface with input and output components
with gr.Blocks() as ui:
    # Header section
    gr.Markdown("## Code Scribe - Python Docstrings & Comments")
    gr.Markdown("Add clear docstrings and inline comments to your Python code (no logic changes)")

    # Input section with file upload and code pasting options
    with gr.Row():
        with gr.Column():
            # File upload component for Python files
            file_input = gr.File(
                label="Upload Python File (Optional)",
                file_types=[".py"],
                type="filepath"
            )
            gr.Markdown("**OR**")
            # Code editor for direct code pasting
            code_input = gr.Code(
                label="Paste Python Code",
                language="python",
                lines=20,
            )

        with gr.Column():
            # Model selection dropdown
            model_input = gr.Dropdown(
                label="Choose Model",
                choices=[
                    "claude-haiku-4-5",
                    "claude-sonnet-4-5",
                ],
                value=DEFAULT_MODEL,
                info=(
                    "**Model Guide:**\n\n"
                    "• `claude-haiku-4-5` — fastest and most cost-efficient (recommended)\n"
                    "• `claude-sonnet-4-5` — higher quality for complex/long code\n"
                )
            )

    # Submit button to trigger documentation process
    submit = gr.Button("Document Code", variant="primary")
    
    # Output section with status and file download
    with gr.Row():
        # Status message display
        status_output = gr.Textbox(label="Status", lines=3)
        # File download component for documented code
        download_file = gr.File(label="Download Documented Code")

    # Connect submit button to documentation function
    submit.click(
        fn=document_code,
        inputs=[file_input, code_input, model_input],
        outputs=[status_output, download_file]
    )


# =============================================================================
# APPLICATION ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    # Launch Gradio interface with sharing disabled and browser auto-open enabled
    ui.launch(share=False, inbrowser=True)
