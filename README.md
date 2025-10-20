# CodeScribe - Python Documentation Assistant

Automatically adds professional docstrings and inline comments to Python code using AI.

## What It Does

CodeScribe enhances Python code with clear, professional documentation without changing any logic. 
It adds NumPy/Google-style docstrings and meaningful inline comments to make your code self-explanatory.

Features:
- Adds comprehensive docstrings to all functions
- Inserts helpful inline comments before complex operations
- Preserves original code logic and structure completely
- Supports both file upload and direct code pasting
- Choose between fast (Haiku) or high-quality (Sonnet) Claude models
- Generates timestamped output files for easy tracking

## Technologies Used

- **Python 3.8+**
- **Anthropic API** (Claude 4.5 Haiku & Sonnet)
- **Gradio** - Web interface
- **python-dotenv** - Environment variable management

## Prerequisites

Before you start, you need:
1. Python 3.8 or higher installed
2. Anthropic API key - Get one at https://console.anthropic.com

## Installation

### Step 1: Clone the Repository
```bash
git clone https://github.com/ofek-wasserman/codes-cribe.git
cd code-scribe
```

### Step 2: Create Virtual Environment
```bash
# Create virtual environment
python3 -m venv .venv

# Activate it
source .venv/bin/activate  # On Mac/Linux
# .venv\Scripts\activate   # On Windows

# You should see (.venv) in your terminal prompt
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Set Up Environment Variables
1. Copy `.env.example` to `.env`
```bash
   cp .env.example .env
```
2. Edit `.env` and add your API key:
```
   ANTHROPIC_API_KEY=your_anthropic_key_here
```

## Usage

### Run the Application
```bash
# Make sure virtual environment is activated
source .venv/bin/activate  # If not already active

# Run the app
python code_scribe.py
```

This will:
1. Launch a web interface in your browser
2. Allow you to upload Python files or paste code directly
3. Select your preferred Claude model
4. Generate documented code with a single click

### How to Use

1. **Upload File or Paste Code**: Choose to upload a `.py` file OR paste code directly
2. **Choose Model**: Select Claude Haiku (fast, cheap) or Sonnet (higher quality)
3. **Click "Document Code"**: Get your documented code instantly
4. **Download Result**: Timestamped file saved to `scribed_code/` folder

## Model Comparison

| Feature | Claude Haiku 4.5 | Claude Sonnet 4.5 |
|---------|------------------|-------------------|
| **Cost** | $0.25 per 1M input tokens | $3 per 1M input tokens |
| **Speed** | Very Fast | Fast |
| **Quality** | Excellent | Superior |
| **Best For** | Quick documentation, smaller files | Complex code, detailed docs |

## Example

**Before:**
```python
def calculate(x, y):
    return x + y
```

**After:**
```python
def calculate(x, y):
    """
    Calculate the sum of two numbers.
    
    Args:
        x: First number to add
        y: Second number to add
    
    Returns:
        Sum of x and y
    """
    # Perform addition and return result
    return x + y
```

## Project Structure
```
codescribe/
├── code_scribe.py       # Main application
├── README.md
├── requirements.txt
├── .env.example
├── .env                 # Your API keys (gitignored)
├── .gitignore
├── LICENSE
├── .venv/               # Virtual environment (gitignored)
├── screenshots/
│   ├── 01-initial-interface.png
│   └── 02-generated-scribed-code.png 
└── scribed_code/        # Output folder (auto-created, gitignored)
```

## Important Notes

### API Costs
- **Claude Haiku 4.5**: ~$0.25 per 1M input tokens, ~$1.25 per 1M output tokens
- **Claude Sonnet 4.5**: ~$3 per 1M input tokens, ~$15 per 1M output tokens

Typical costs:
- Small file (~100 lines): < $0.01
- Medium file (~500 lines): ~$0.03-0.05
- Large file (~1000 lines): ~$0.08-0.15

Check current pricing: https://www.anthropic.com/pricing

### Model Selection
- **Haiku**: Recommended for most use cases - fast, cost-effective, excellent quality
- **Sonnet**: Use for complex codebases requiring detailed, nuanced documentation

## Troubleshooting

### "API key not set" error
- Make sure your `.env` file exists in the project root
- Check that variable name is exactly: `ANTHROPIC_API_KEY`
- Verify your API key is valid and active at https://console.anthropic.com

### "Module not found" error
- Make sure virtual environment is activated: `source .venv/bin/activate`
- Run `pip install -r requirements.txt` again
- Make sure you're using Python 3.8+

### Empty or truncated output
- This issue was fixed with `max_tokens=8000`
- If still occurring, try splitting very large files (1500+ lines)
- Use Sonnet model for better handling of complex code

### Gradio interface not opening
- Check if port 7860 is available
- Try accessing manually: http://localhost:7860
- Check firewall settings

### Virtual environment issues
- To deactivate: `deactivate`
- To reactivate: `source .venv/bin/activate`
- If `.venv/` is corrupted, delete it and recreate: `python3 -m venv .venv`

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Author

**Ofek Wasserman**
- GitHub: [@ofek-wasserman](https://github.com/ofek-wasserman)
- Email: ofek.wass@gmail.com

## About This Project

This project was created as part of the "LLM Engineering: Master AI and Large Language Models" course by Ed Donner on Udemy. It demonstrates:
- Working with Anthropic's Claude API
- Building practical AI tools with Gradio
- Prompt engineering for code documentation
- Handling file uploads and text processing
- Best practices for API integration and error handling

## Acknowledgments

- Course: [LLM Engineering: Master AI and Large Language Models](https://www.udemy.com/course/llm-engineering-master-ai-and-large-language-models/) by Ed Donner
- Built with [Anthropic Claude](https://anthropic.com)
- UI powered by [Gradio](https://gradio.app)