import os
import httpx
from typing import Optional, Dict, List


async def fetch_pr_diff(owner: str, repo: str, pr_number: int) -> Optional[str]:
    """
    Fetch PR diff from GitHub API and return unified diff string.
    
    Args:
        owner: Repository owner (e.g., 'facebook')
        repo: Repository name (e.g., 'react')
        pr_number: Pull request number
    
    Returns:
        Concatenated unified diff string or None if failed
    
    Raises:
        ValueError: If GitHub token not found or API error
    """
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise ValueError("GITHUB_TOKEN not set in environment")
    
    url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/files"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github.v3+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(url, headers=headers)
            
            # Handle specific error cases
            if response.status_code == 404:
                raise ValueError(f"PR #{pr_number} not found in {owner}/{repo}")
            
            if response.status_code == 403:
                # Rate limit or authentication issue
                error_msg = response.json().get("message", "Access forbidden")
                raise ValueError(f"GitHub API error (403): {error_msg}")
            
            if response.status_code == 401:
                raise ValueError("GitHub authentication failed - check GITHUB_TOKEN")
            
            if response.status_code != 200:
                raise ValueError(f"GitHub API error: {response.status_code} - {response.text[:200]}")
            
            files = response.json()
            
            if not files:
                raise ValueError(f"PR #{pr_number} has no file changes")
            
            # Build unified diff from all patches
            unified_diff = _build_unified_diff(files)
            
            return unified_diff
            
        except httpx.TimeoutException:
            raise ValueError("GitHub API request timed out")
        except httpx.RequestError as e:
            raise ValueError(f"Network error contacting GitHub: {str(e)}")


def _build_unified_diff(files: List[Dict]) -> str:
    """
    Build a unified diff string from GitHub API file response.
    
    Args:
        files: List of file objects from GitHub API
    
    Returns:
        Concatenated unified diff string
    """
    diff_parts = []
    
    for file_obj in files:
        filename = file_obj.get("filename", "unknown")
        patch = file_obj.get("patch")
        
        if not patch:
            # File was added/deleted but has no patch (binary, etc.)
            continue
        
        # Ensure patch has proper diff header format
        if not patch.startswith("---"):
            # Add standard diff headers if missing
            diff_parts.append(f"--- a/{filename}")
            diff_parts.append(f"+++ b/{filename}")
        
        diff_parts.append(patch)
        diff_parts.append("")  # Empty line between files
    
    return "\n".join(diff_parts)


async def fetch_pr_files(owner: str, repo: str, pr_number: int) -> Optional[List[Dict]]:
    """
    Fetch PR files with metadata from GitHub API.
    Returns structured file objects ready for agent analysis.
    
    Args:
        owner: Repository owner
        repo: Repository name
        pr_number: Pull request number
    
    Returns:
        List of file objects with filename and patch
    """
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        return None
    
    url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/files"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github.v3+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(url, headers=headers)
            
            if response.status_code != 200:
                return None
            
            files = response.json()
            
            # Transform to our internal format
            result = []
            for file_obj in files:
                filename = file_obj.get("filename", "unknown")
                patch = file_obj.get("patch", "")
                
                if patch:  # Only include files with actual changes
                    result.append({
                        "filename": filename,
                        "patch": patch
                    })
            
            return result if result else None
            
        except Exception:
            return None
