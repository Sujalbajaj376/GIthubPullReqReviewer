import asyncio
from typing import List, Dict
from app.services.agents.lint_agent import LintAgent
from app.services.agents.logic_agent import LogicAgent
from app.services.agents.security_agent import SecurityAgent


async def run_review(parsed_files: List[Dict]) -> List[Dict]:
    """
    Run all agents concurrently across files, merge and deduplicate results.
    """
    agents = [LintAgent(), LogicAgent(), SecurityAgent()]
    results = []

    async def run_agent_on_file(agent, f):
        try:
            return await agent.analyze(f)
        except Exception as e:
            return [
                {
                    "agent": agent.name,
                    "file": f.get("filename"),
                    "line": 0,
                    "type": "error",
                    "severity": "high",
                    "message": f"Agent error: {e}",
                    "suggested_fix": "See agent logs"
                }
            ]

    tasks = []
    for f in parsed_files:
        for a in agents:
            tasks.append(run_agent_on_file(a, f))

    outputs = await asyncio.gather(*tasks)
    for out in outputs:
        if isinstance(out, list):
            results.extend(out)
        else:
            results.append(out)

    # deduplicate
    seen = set()
    deduped = []
    for c in results:
        key = (c.get("file"), c.get("line"), c.get("message"))
        if key in seen:
            continue
        seen.add(key)
        deduped.append(c)

    return deduped
