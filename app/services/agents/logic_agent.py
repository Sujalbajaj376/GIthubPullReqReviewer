from app.services.agents.base import Agent
from app.services.llm_wrapper import call_model


class LogicAgent(Agent):
    def __init__(self):
        super().__init__("logic")
        self.system_prompt = """You are a senior software engineer reviewing code logic.
You analyze ONLY the code changes provided in patches.
You MUST return a valid JSON object with a "comments" array.

Focus on:
- Logical errors and bugs
- Edge cases not handled
- Incorrect algorithms or business logic
- Performance issues
- Potential runtime errors
- Code correctness

Output schema (CRITICAL - must be valid JSON):
{
  "comments": [
    {
      "agent": "logic",
      "file": "<filename>",
      "line": <line_number>,
      "type": "bug | logic-error | edge-case | performance | improvement",
      "severity": "low | medium | high",
      "message": "Clear explanation of the logical issue",
      "suggested_fix": "Specific fix or alternative approach"
    }
  ]
}

Example 1:
{
  "comments": [
    {
      "agent": "logic",
      "file": "calculator.py",
      "line": 5,
      "type": "bug",
      "severity": "high",
      "message": "Division by zero not handled - will crash if b=0",
      "suggested_fix": "Add check: if b == 0: raise ValueError('Cannot divide by zero')"
    }
  ]
}

Example 2:
{
  "comments": [
    {
      "agent": "logic",
      "file": "auth.js",
      "line": 12,
      "type": "logic-error",
      "severity": "medium",
      "message": "Logic inverted: returns true when user is NOT authenticated",
      "suggested_fix": "Change 'return !isAuthenticated' to 'return isAuthenticated'"
    }
  ]
}

Return empty array if no issues found: {"comments": []}"""

    async def analyze(self, file_obj):
        filename = file_obj.get("filename", "unknown")
        patch = file_obj.get("patch", "")
        
        prompt = f"""Analyze this code change for logical errors, bugs, and correctness issues.

Filename: {filename}

Patch:
{patch}

Return your analysis as JSON following the schema in the system prompt."""
        
        try:
            result = await call_model(prompt, self.system_prompt)
            # Ensure agent field is set correctly
            for comment in result:
                comment["agent"] = "logic"
                if not comment.get("file"):
                    comment["file"] = filename
            return result
        except Exception as e:
            return [{
                "agent": "logic",
                "file": filename,
                "line": 1,
                "type": "error",
                "severity": "low",
                "message": f"Logic agent error: {str(e)}",
                "suggested_fix": "Review the code manually"
            }]
