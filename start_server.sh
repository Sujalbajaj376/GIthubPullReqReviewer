#!/bin/bash
cd /Users/sujalbajaj/Desktop/LYZR/pr-review-agent

# Start server in background
nohup /Users/sujalbajaj/Desktop/LYZR/pr-review-agent/venv/bin/python \
  -m uvicorn app.main:app --host 127.0.0.1 --port 8000 \
  > server.log 2>&1 &

PID=$!
echo "🚀 PR Review Agent Started"
echo ""
echo "Server PID: $PID"
echo "Server URL: http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo ""
echo "View logs: tail -f server.log"
echo "Stop server: kill $PID"
echo ""
sleep 2

# Test health
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
  echo "✅ Server is running successfully!"
else
  echo "⚠️  Server may still be starting... Check server.log"
fi
