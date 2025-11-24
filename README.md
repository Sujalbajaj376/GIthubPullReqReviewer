# Automated GitHub Pull Request Review Agent
PR Review Agent
================

Automated GitHub Pull Request Review Agent — FastAPI backend prototype with **real AI** and **GitHub integration**.

Features
 - FastAPI HTTP endpoint to analyze PR diffs or fetch PR files from GitHub
 - Multi-agent architecture (Lint, Logic, Security)
 - Real LLM integration with OpenAI GPT models
 - GitHub PR auto-fetching via REST API
 - Orchestrator to run agents in parallel and deduplicate comments

Quickstart
----------

1. Create and activate a virtual environment (macOS / zsh):

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and set values:

```bash
cp .env.example .env
# Edit .env and configure:
# - GITHUB_TOKEN (for PR fetching)
# - OPENAI_API_KEY (for real AI reviews)
# - USE_MOCK=false (to enable real AI)
```

Run locally
-----------

Start the server with uvicorn:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Demo
----

**Method 1: Direct Diff**
```bash
python scripts/demo_request.py
```

**Method 2: GitHub PR**
```bash
curl -X POST http://localhost:8000/api/review \
  -H 'Content-Type: application/json' \
  -d '{
    "owner": "octocat",
    "repo": "Hello-World",
    "pr_number": 1
  }'
```

**Method 3: Interactive Swagger UI**
- Open: http://localhost:8000/docs
- Try the `/api/review` endpoint

API Usage
---------

### Option 1: Review GitHub PR

```json
POST /api/review
{
  "owner": "facebook",
  "repo": "react",
  "pr_number": 12345
}
```

### Option 2: Review Raw Diff

```json
POST /api/review
{
  "diff": "--- a/file.py\n+++ b/file.py\n@@ ... @@\n"
}
```

### Response Format

```json
{
  "status": "completed",
  "comments": [
    {
      "agent": "security",
      "file": "src/app.py",
      "line": 42,
      "type": "vulnerability",
      "severity": "high",
      "message": "SQL injection risk detected",
      "suggested_fix": "Use parameterized queries"
    }
  ]
}
```

GitHub PR Integration
---------------------

**Setup:**

1. Get GitHub token: https://github.com/settings/tokens
2. Add to `.env`: `GITHUB_TOKEN=your_token_here`
3. Restart server
4. Send PR review request with owner/repo/pr_number

**What happens:**
- Fetches PR files from GitHub API
- Extracts unified diffs from each file
- Runs all 3 agents (Lint, Logic, Security) in parallel
- Returns structured review comments

See `GITHUB_PR_GUIDE.md` for complete documentation.

Real AI Reviews
---------------

**Setup:**

1. Get OpenAI API key: https://platform.openai.com/api-keys
2. Add to `.env`:
   ```
   OPENAI_API_KEY=sk-your-key-here
   USE_MOCK=false
   OPENAI_MODEL=gpt-4o-mini
   ```
3. Restart server

**What you get:**
- Real AI-powered code analysis
- Detects actual bugs, security issues, and style problems
- Actionable suggestions
- ~$0.00015 per review (using gpt-4o-mini)

See `REAL_LLM_GUIDE.md` for complete documentation.

Architecture
------------

```
User Request
    ↓
FastAPI Endpoint (/api/review)
    ↓
GitHub Fetcher (if owner/repo/pr provided)
    ↓
Diff Parser
    ↓
Orchestrator (runs agents in parallel)
    ↓
┌─────────┬──────────┬──────────┐
│  Lint   │  Logic   │ Security │
│  Agent  │  Agent   │  Agent   │
└────┬────┴────┬─────┴────┬─────┘
     │         │          │
     └─────────┼──────────┘
               ↓
         LLM Wrapper (OpenAI/Mock)
               ↓
      Merge & Deduplicate
               ↓
         JSON Response
```

Documentation
-------------

- `README.md` - This file (quick start)
- `GITHUB_PR_GUIDE.md` - GitHub integration guide
- `REAL_LLM_GUIDE.md` - AI integration guide
- `TEST_GUIDE.md` - Testing instructions
- `HOW_IT_WORKS.md` - Architecture details
- `UPGRADE_SUMMARY.md` - Recent changes

Testing
-------

**Test Scripts:**
```bash
# Test basic functionality
python scripts/test_interactive.py

# Test real LLM
python scripts/demo_real_llm.py

# Test GitHub PR fetching
python scripts/test_github_pr.py
```

**Manual Testing:**
```bash
# Health check
curl http://localhost:8000/health

# Direct diff
curl -X POST http://localhost:8000/api/review \
  -H 'Content-Type: application/json' \
  -d '{"diff":"--- a/test.py\n+++ b/test.py\n@@ -1 +1 @@\n-x=1\n+x=2\n"}'

# GitHub PR
curl -X POST http://localhost:8000/api/review \
  -H 'Content-Type: application/json' \
  -d '{"owner":"octocat","repo":"Hello-World","pr_number":1}'
```

Production Notes
----------------

**Features:**
- ✅ Async/await for performance
- ✅ Error handling and retries
- ✅ JSON parsing and repair
- ✅ Rate limit handling
- ✅ Concurrent agent execution
- ✅ Result deduplication

**Security:**
- Store API keys in environment variables
- Use HTTPS in production
- Add authentication to endpoints
- Implement rate limiting

**Cost Optimization:**
- Use `gpt-4o-mini` for development (~$0.00015/review)
- Use `gpt-4` for critical reviews only (~$0.003/review)
- Cache results to avoid re-analyzing same diffs
- Set up usage monitoring

Deployment
----------

**Docker:**
```bash
docker build -t pr-review-agent .
docker run -p 8000:8000 --env-file .env pr-review-agent
```

**Cloud:**
- Deploy to AWS Lambda, Google Cloud Run, or Azure Functions
- Use managed secrets for API keys
- Set up auto-scaling for high traffic

Troubleshooting
---------------

**"Address already in use":**
```bash
lsof -ti:8000 | xargs kill -9
```

**"GITHUB_TOKEN not set":**
Add token to `.env` and restart server

**"OpenAI API error":**
Check API key and quota at https://platform.openai.com/usage

**No comments returned:**
- Check if USE_MOCK=true (switch to false for real reviews)
- Verify diff format is correct
- Check server logs for errors

Contributing
------------

This is a prototype for the Lyzr assignment. Key areas for enhancement:
- Add more agent types (performance, accessibility, etc.)
- Implement caching layer
- Add webhook support for automatic PR reviews
- Create GitHub App integration
- Add support for GitLab, Bitbucket
- Implement comment posting back to GitHub

License
-------

MIT License - Built for Lyzr coding assignment

---

**Ready to demo!** 🚀 See documentation files for detailed guides.

An intelligent multi-agent system that automatically analyzes GitHub Pull Requests and provides comprehensive code reviews covering logic, security, performance, and readability.

## 🚀 Features

- **Multi-Agent Architecture**: Specialized agents for different review aspects
  - Logic Agent: Analyzes code correctness and logic flows
  - Security Agent: Identifies security vulnerabilities
  - Performance Agent: Reviews performance implications
  - Readability Agent: Checks code quality and maintainability

- **GitHub Integration**: Seamless PR analysis via GitHub API
- **LLM-Powered**: Uses OpenAI GPT-4 for intelligent code understanding
- **RESTful API**: FastAPI-based backend with clean endpoints
- **Structured Reviews**: Generates actionable, well-formatted review comments

## 📋 Prerequisites

- Python 3.10+
- OpenAI API key
- GitHub Personal Access Token
- Git

## 🛠️ Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd pr-review-agent
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env and add your API keys
```

## 🔑 Configuration

Edit `.env` file with your credentials:

- `OPENAI_API_KEY`: Your OpenAI API key
- `GITHUB_TOKEN`: GitHub Personal Access Token with `repo` scope
- `OPENAI_MODEL`: Model to use (default: gpt-4-turbo-preview)

## 🏃‍♂️ Running the Application

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

Interactive API documentation: `http://localhost:8000/docs`

## 📡 API Endpoints

### 1. Health Check
```http
GET /health
```

### 2. Review Pull Request
```http
POST /api/v1/review/pr
Content-Type: application/json

{
  "repo_url": "https://github.com/owner/repo",
  "pr_number": 123
}
```

### 3. Review Diff (Manual Input)
```http
POST /api/v1/review/diff
Content-Type: application/json

{
  "diff_content": "diff --git a/file.py ...",
  "file_path": "path/to/file.py",
  "language": "python"
}
```

## 🏗️ Project Structure

```
pr-review-agent/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration settings
│   ├── models/
│   │   ├── __init__.py
│   │   ├── schemas.py          # Pydantic models
│   │   └── review.py           # Review data models
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base_agent.py       # Base agent class
│   │   ├── logic_agent.py      # Logic review agent
│   │   ├── security_agent.py   # Security review agent
│   │   ├── performance_agent.py # Performance review agent
│   │   └── readability_agent.py # Readability review agent
│   ├── services/
│   │   ├── __init__.py
│   │   ├── github_service.py   # GitHub API integration
│   │   ├── diff_parser.py      # Diff parsing logic
│   │   └── orchestrator.py     # Agent orchestration
│   └── api/
│       ├── __init__.py
│       └── routes/
│           ├── __init__.py
│           ├── health.py       # Health check endpoints
│           └── review.py       # Review endpoints
├── tests/
│   ├── __init__.py
│   └── test_agents.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 🧪 Testing

Run tests:
```bash
pytest tests/ -v
```

## 📝 Example Usage

### Using cURL
```bash
curl -X POST "http://localhost:8000/api/v1/review/pr" \
  -H "Content-Type: application/json" \
  -d '{
    "repo_url": "https://github.com/owner/repo",
    "pr_number": 123
  }'
```

### Using Python
```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/review/pr",
    json={
        "repo_url": "https://github.com/owner/repo",
        "pr_number": 123
    }
)

print(response.json())
```

## 🎯 Review Output Format

```json
{
  "pr_number": 123,
  "repository": "owner/repo",
  "total_issues": 5,
  "review_summary": {
    "logic_issues": 2,
    "security_issues": 1,
    "performance_issues": 1,
    "readability_issues": 1
  },
  "reviews": [
    {
      "agent": "security",
      "severity": "high",
      "file": "app/auth.py",
      "line": 45,
      "issue": "Potential SQL injection vulnerability",
      "suggestion": "Use parameterized queries instead of string concatenation",
      "code_snippet": "..."
    }
  ]
}
```

## 🤝 Contributing

This is an assignment project for Lyzr. Feel free to suggest improvements!

## 📄 License

MIT License

## 👤 Author

Sujal Bajaj

---

Built with ❤️ using FastAPI, LangChain, and OpenAI
