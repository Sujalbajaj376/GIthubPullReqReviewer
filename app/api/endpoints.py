from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.utils.diff_parser import parse_unified_diff
from app.services.orchestrator import run_review
from app.services.github import fetch_pr_diff, fetch_pr_files

router = APIRouter()


class ReviewRequest(BaseModel):
    diff: Optional[str] = None
    owner: Optional[str] = None
    repo: Optional[str] = None
    pr_number: Optional[int] = None


@router.post("/review")
async def review(req: ReviewRequest):
    """
    Review code changes from either raw diff or GitHub PR.
    
    Input options:
    1. {"diff": "..."}  - Direct diff review
    2. {"owner": "...", "repo": "...", "pr_number": 123}  - Fetch from GitHub
    
    Returns:
        {"status": "completed", "comments": [...]}
    
    Raises:
        HTTPException: 400 for invalid input, 502 for GitHub API errors
    """
    files = None
    
    # Option 1: GitHub PR fetching
    if req.owner and req.repo and req.pr_number is not None:
        try:
            # Try structured file approach first (better for parsing)
            files = await fetch_pr_files(req.owner, req.repo, req.pr_number)
            
            if files is None:
                # Fallback to unified diff approach
                unified_diff = await fetch_pr_diff(req.owner, req.repo, req.pr_number)
                if unified_diff:
                    files = parse_unified_diff(unified_diff)
                else:
                    raise HTTPException(
                        status_code=502,
                        detail=f"Failed to fetch PR #{req.pr_number} from {req.owner}/{req.repo}. Check GITHUB_TOKEN and PR existence."
                    )
                    
        except ValueError as e:
            # GitHub API errors (404, 403, auth failures, etc.)
            raise HTTPException(
                status_code=502,
                detail={"error": str(e), "pr": f"{req.owner}/{req.repo}#{req.pr_number}"}
            )
        except Exception as e:
            raise HTTPException(
                status_code=502,
                detail={"error": f"Unexpected error fetching PR: {str(e)}"}
            )
    
    # Option 2: Direct diff input
    elif req.diff:
        try:
            files = parse_unified_diff(req.diff)
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to parse diff: {str(e)}"
            )
    
    # Option 3: Invalid input
    else:
        raise HTTPException(
            status_code=400,
            detail="Provide either 'diff' (string) or 'owner', 'repo', and 'pr_number' for GitHub PR fetching"
        )
    
    # Validate we have files to analyze
    if not files:
        raise HTTPException(
            status_code=400,
            detail="No file changes found to review"
        )
    
    # Run multi-agent review
    try:
        comments = await run_review(files)
        return {"status": "completed", "comments": comments}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Review processing error: {str(e)}"
        )
