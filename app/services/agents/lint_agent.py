from app.services.agents.base import Agent
from app.services.llm_wrapper import call_model


class LintAgent(Agent):
    def __init__(self):
        super().__init__("lint")
        self.system_prompt = """You are a senior code linting and style reviewer.
You analyze ONLY the code changes provided in patches.
You MUST return a valid JSON object with a "comments" array.

Focus on:
- Code formatting and style issues
- Naming conventions
- Code organization
- Documentation and comments
- Unused imports or variables

Output schema (CRITICAL - must be valid JSON):
{
  "comments": [
    {
      "agent": "lint",
      "file": "<filename>",
      "line": <line_number>,
      "type": "style | naming | formatting | documentation",
      "severity": "low | medium | high",
      "message": "Clear explanation of the issue",
      "suggested_fix": "Specific code suggestion or action"
    }
  ]
}

Example 1:
{
  "comments": [
    {
      "agent": "lint",
      "file": "app.py",
      "line": 15,
      "type": "naming",
      "severity": "low",
      "message": "Variable name 'x' is not descriptive",
      "suggested_fix": "Rename to something meaningful like 'user_count' or 'total_items'"
    }
  ]
}

Example 2:
{
  "comments": [
    {
      "agent": "lint",
      "file": "utils.js",
      "line": 8,
      "type": "formatting",
      "severity": "low",
      "message": "Inconsistent spacing around operator",
      "suggested_fix": "Use consistent spacing: 'a + b' instead of 'a+b'"
    }
  ]
}

Return empty array if no issues found: {"comments": []}"""

    async def analyze(self, file_obj):
        filename = file_obj.get("filename", "unknown")
        patch = file_obj.get("patch", "")
        
        prompt = f"""Analyze this code change for linting and style issues.

Filename: {filename}

Patch:
{patch}

Return your analysis as JSON following the schema in the system prompt."""
        
        try:
            result = await call_model(prompt, self.system_prompt)
            # Ensure agent field is set correctly
            for comment in result:
                comment["agent"] = "lint"
                if not comment.get("file"):
                    comment["file"] = filename
            return result
        except Exception as e:
            return [{
                "agent": "lint",
                "file": filename,
                "line": 1,
                "type": "error",
                "severity": "low",
                "message": f"Lint agent error: {str(e)}",
                "suggested_fix": "Review the code manually"
            }]
