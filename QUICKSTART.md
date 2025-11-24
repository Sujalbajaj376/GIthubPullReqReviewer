# 🚀 PR Review Agent - Quick Start

## Start Server

```bash
cd /Users/sujalbajaj/Desktop/LYZR/pr-review-agent
./start_server.sh
```

Server runs at: **http://localhost:8000**

## Stop Server

```bash
# Find the process
lsof -ti:8000 | xargs kill

# Or check server.log for PID and kill it
kill <PID>
```

---

## API Usage

### 1. Health Check
```bash
curl http://localhost:8000/health
```

### 2. Code Review
```bash
curl -X POST http://localhost:8000/api/review \
  -H 'Content-Type: application/json' \
  -d '{
  "diff": "--- a/auth.py\n+++ b/auth.py\n@@ -1,2 +1,2 @@\n-password = os.getenv(\"SECRET\")\n+password = \"hardcoded123\"\n"
}'
```

### 3. Interactive API Docs
Open in browser: **http://localhost:8000/docs**

---

## What You Get

✅ **Google Gemini 2.5 Flash** - Free AI-powered reviews  
✅ **Multi-Agent Analysis** - Lint, Logic, Security specialists  
✅ **Real-time Feedback** - Instant code quality insights  
✅ **GitHub PR Support** - Auto-fetch and review pull requests

---

## Example Response

```json
{
  "status": "completed",
  "comments": [
    {
      "agent": "security",
      "file": "auth.py",
      "line": 2,
      "type": "data-exposure",
      "severity": "high",
      "message": "Hardcoded password exposed in source code",
      "suggested_fix": "Use environment variables: os.getenv('SECRET')"
    }
  ]
}
```

🎉 **Ready for production!**
