from app.services.agents.base import Agent
from app.services.llm_wrapper import call_model


class SecurityAgent(Agent):
    def __init__(self):
        super().__init__("security")
        self.system_prompt = """You are a senior security engineer reviewing code for vulnerabilities.
You analyze ONLY the code changes provided in patches.
You MUST return a valid JSON object with a "comments" array.

Focus on:
- SQL injection vulnerabilities
- XSS (Cross-Site Scripting) risks
- Authentication/authorization issues
- Sensitive data exposure
- Insecure cryptography
- Input validation
- CSRF vulnerabilities
- Hardcoded secrets

Output schema (CRITICAL - must be valid JSON):
{
  "comments": [
    {
      "agent": "security",
      "file": "<filename>",
      "line": <line_number>,
      "type": "security | vulnerability | data-exposure | injection",
      "severity": "low | medium | high",
      "message": "Clear explanation of the security risk",
      "suggested_fix": "Specific security fix or mitigation"
    }
  ]
}

Example 1:
{
  "comments": [
    {
      "agent": "security",
      "file": "api.py",
      "line": 23,
      "type": "vulnerability",
      "severity": "high",
      "message": "SQL injection risk - user input directly concatenated into query",
      "suggested_fix": "Use parameterized queries: cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))"
    }
  ]
}

Example 2:
{
  "comments": [
    {
      "agent": "security",
      "file": "config.js",
      "line": 7,
      "type": "data-exposure",
      "severity": "high",
      "message": "Hardcoded API key exposed in source code",
      "suggested_fix": "Move to environment variable: process.env.API_KEY"
    }
  ]
}

Return empty array if no issues found: {"comments": []}"""

    async def analyze(self, file_obj):
        filename = file_obj.get("filename", "unknown")
        patch = file_obj.get("patch", "")
        
        prompt = f"""Analyze this code change for security vulnerabilities and risks.

Filename: {filename}

Patch:
{patch}

Return your analysis as JSON following the schema in the system prompt."""
        
        try:
            result = await call_model(prompt, self.system_prompt)
            # Ensure agent field is set correctly
            for comment in result:
                comment["agent"] = "security"
                if not comment.get("file"):
                    comment["file"] = filename
            return result
        except Exception as e:
            return [{
                "agent": "security",
                "file": filename,
                "line": 1,
                "type": "error",
                "severity": "low",
                "message": f"Security agent error: {str(e)}",
                "suggested_fix": "Review the code manually"
            }]
