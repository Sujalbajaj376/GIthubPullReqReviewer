import os
import json
import re
import asyncio
import httpx
from typing import List, Dict, Optional


async def call_model(prompt: str, system_prompt: Optional[str] = None, max_retries: int = 2) -> List[Dict]:
    """
    Call Google Gemini API with retry mechanism and JSON repair.
    
    Args:
        prompt: User prompt with code diff
        system_prompt: System instructions for the agent
        max_retries: Number of retry attempts on failure
    
    Returns:
        List of review comment dictionaries
    """
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    use_mock = os.getenv("USE_MOCK", "true").lower() == "true"
    
    # Fallback to mock if no API key
    if not api_key or use_mock:
        return await _call_model_mock(prompt)
    
    # Combine system prompt and user prompt for Gemini
    full_prompt = prompt
    if system_prompt:
        full_prompt = f"{system_prompt}\n\n{prompt}"
    
    last_error = None
    
    for attempt in range(max_retries + 1):
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                
                payload = {
                    "contents": [{
                        "parts": [{
                            "text": full_prompt
                        }]
                    }],
                    "generationConfig": {
                        "temperature": 0.1,
                        "maxOutputTokens": 2048
                    }
                }
                
                response = await client.post(url, json=payload)
                response.raise_for_status()
                
                result = response.json()
                content = result["candidates"][0]["content"]["parts"][0]["text"]
            
            # Parse and validate JSON
            result = _parse_and_validate_json(content)
            if result:
                return result
                
            # If parsing failed, try JSON repair
            repaired = _repair_json(content)
            if repaired:
                return repaired
                
        except Exception as e:
            last_error = e
            if attempt < max_retries:
                await asyncio.sleep(1 * (attempt + 1))  # Exponential backoff
                continue
            else:
                # Final attempt failed
                return _create_fallback_response(str(e))
    
    return _create_fallback_response(str(last_error))


def _parse_and_validate_json(content: str) -> Optional[List[Dict]]:
    """Parse JSON and validate structure."""
    try:
        # Try to parse directly
        data = json.loads(content)
        
        # If it's wrapped in an object with a key, extract the array
        if isinstance(data, dict):
            # Look for common wrapper keys
            for key in ['comments', 'reviews', 'items', 'results', 'data']:
                if key in data and isinstance(data[key], list):
                    data = data[key]
                    break
            
            # If still a dict, try to extract first list value
            if isinstance(data, dict):
                for value in data.values():
                    if isinstance(value, list):
                        data = value
                        break
        
        # Ensure it's a list
        if not isinstance(data, list):
            data = [data] if isinstance(data, dict) else []
        
        # Validate each item has required fields
        validated = []
        for item in data:
            if isinstance(item, dict) and 'message' in item:
                validated.append({
                    "agent": item.get("agent", "unknown"),
                    "file": item.get("file", "unknown"),
                    "line": item.get("line", 1),
                    "type": item.get("type", "suggestion"),
                    "severity": item.get("severity", "low"),
                    "message": item.get("message", "No message provided"),
                    "suggested_fix": item.get("suggested_fix", "")
                })
        
        return validated if validated else None
        
    except json.JSONDecodeError:
        return None


def _repair_json(content: str) -> Optional[List[Dict]]:
    """Attempt to repair malformed JSON."""
    try:
        # Remove markdown code blocks
        content = re.sub(r'```json\s*', '', content)
        content = re.sub(r'```\s*', '', content)
        
        # Try to extract JSON array
        match = re.search(r'\[.*\]', content, re.DOTALL)
        if match:
            json_str = match.group(0)
            data = json.loads(json_str)
            return _parse_and_validate_json(json.dumps(data))
        
        # Try to extract JSON object
        match = re.search(r'\{.*\}', content, re.DOTALL)
        if match:
            json_str = match.group(0)
            data = json.loads(json_str)
            return _parse_and_validate_json(json.dumps(data))
            
    except Exception:
        pass
    
    return None


def _create_fallback_response(error_msg: str) -> List[Dict]:
    """Create a fallback response when LLM fails."""
    return [
        {
            "agent": "system",
            "file": "unknown",
            "line": 1,
            "type": "error",
            "severity": "low",
            "message": f"LLM API error: {error_msg[:200]}",
            "suggested_fix": "Please check your API configuration and try again."
        }
    ]


async def _call_model_mock(prompt: str) -> List[Dict]:
    """Mock LLM for testing without API calls."""
    await asyncio.sleep(0.1)
    
    # Extract filename from prompt if possible
    filename = "unknown"
    if "Filename:" in prompt:
        match = re.search(r'Filename:\s*(\S+)', prompt)
        if match:
            filename = match.group(1)
    
    return [
        {
            "agent": "mock",
            "file": filename,
            "line": 1,
            "type": "suggestion",
            "severity": "low",
            "message": f"Mock review for {filename}",
            "suggested_fix": "This is a mocked response. Set USE_MOCK=false for real reviews."
        }
    ]
