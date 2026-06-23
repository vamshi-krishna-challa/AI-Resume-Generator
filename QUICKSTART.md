# ⚡ QUICK START GUIDE

Get the Resume Generator running in 5 minutes!

---

## 🚀 Super Quick Start (Copy & Paste)

### For macOS/Linux:

```bash
# 1. Navigate to project directory
cd enterprise-resume-generator

# 2. Create & activate virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set API key
export ANTHROPIC_API_KEY="sk-ant-your-actual-key-here"

# 5. Start API
python main.py
```

**That's it! API is now running at http://localhost:8000**

---

### For Windows (PowerShell):

```powershell
# 1. Navigate to project
cd enterprise-resume-generator

# 2. Create & activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set API key
$env:ANTHROPIC_API_KEY = "sk-ant-your-actual-key-here"

# 5. Start API
python main.py
```

---

## ✅ Verify It's Working

Open browser: **http://localhost:8000/docs**

You should see the beautiful interactive API documentation! 🎉

---

## 🔑 Get Your First Token (In New Terminal)

```bash
# Activate virtual environment first!
source venv/bin/activate  # or .\venv\Scripts\Activate.ps1 on Windows

# Get a token
curl -X POST http://localhost:8000/token \
  -H "Content-Type: application/json" \
  -d '{"api_key": "demo-key-12345"}'
```

**Response:**
```json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "expires_in": 3600
}
```

**Copy the token value (without quotes)**

---

## 📝 Generate Your First Resume

### Option 1: Using cURL

```bash
# Save your token
TOKEN="your-token-here"

# Generate resume
curl -X POST http://localhost:8000/generate \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d @sample_profile.json \
  > resume_output.json

# View result
cat resume_output.json | python -m json.tool
```

### Option 2: Using Python

```python
import requests
import json

# Your token
TOKEN = "your-token-here"

# Load sample profile
with open('sample_profile.json', 'r') as f:
    profile = json.load(f)

# Generate resume
response = requests.post(
    'http://localhost:8000/generate',
    json=profile,
    headers={'Authorization': f'Bearer {TOKEN}'}
)

# Save result
with open('resume.json', 'w') as f:
    json.dump(response.json(), f, indent=2)

print("Resume generated! Check resume.json")
```

### Option 3: Use Postman

1. Open Postman
2. Create POST request to `http://localhost:8000/generate`
3. Add header: `Authorization: Bearer YOUR_TOKEN`
4. Copy sample_profile.json content into Body
5. Click Send!

---

## 📊 Understanding the Response

The response contains:

```json
{
  "request_id": "unique-id",
  "status": "success",
  
  "profile_analysis": {
    "candidate_level": "Senior",
    "primary_domain": "Data Analytics",
    "years_experience": 8,
    "experience_score": 85
  },
  
  "ats_optimization": {
    "ats_score": 82,
    "missing_keywords": [...],
    "industry_alignment_score": 88
  },
  
  "resume_content": {
    "professional_summary": "...",
    "experience_bullets": {...},
    "skills_section": [...]
  },
  
  "review": {
    "professionalism_score": 92,
    "is_ready": true,
    "grammar_issues": [],
    "consistency_issues": []
  },
  
  "overall_quality_score": 87.0,
  "recommendations_for_user": [...]
}
```

**Key Fields:**
- `overall_quality_score`: 0-100 rating of resume quality
- `is_ready`: true = can send to employers!
- `ats_score`: How well optimized for automated screening
- `recommendations_for_user`: What to improve

---

## 🐛 Troubleshooting Quick Fixes

### "ModuleNotFoundError: No module named 'fastapi'"
```bash
pip install -r requirements.txt
```

### "Error: ANTHROPIC_API_KEY not found"
```bash
# Check if set
echo $ANTHROPIC_API_KEY

# If empty, set it
export ANTHROPIC_API_KEY="sk-ant-..."
```

### "401 Unauthorized"
- Make sure you're using the token (not the API key!)
- Token must be in format: `Authorization: Bearer <token>`
- Token expires in 1 hour - get a new one if it's been a while

### "Port 8000 already in use"
```bash
# Use different port
python main.py --port 8001

# Or kill existing process
lsof -i :8000
kill -9 <PID>
```

### "API is slow"
- Claude API takes 15-30 seconds - this is normal!
- First request might be slower
- Slower profiles take longer

---

## 🎯 What Each Part Does

```
You:
│
├─→ Run: python main.py
│   └─ Starts FastAPI server on port 8000
│
├─→ Call: POST /token (with API key)
│   └─ Returns: JWT token (valid 1 hour)
│
├─→ Call: POST /generate (with token + profile)
│   ├─ Agent 1: Analyzes career profile
│   ├─ Agent 2: Optimizes for ATS
│   ├─ Agent 3: Writes resume content
│   ├─ Agent 4: Reviews quality
│   └─ Returns: Complete resume data
│
└─→ Use: Resume data for job applications!
```

---

## 📚 Next Steps

1. **Customize Sample Profile**
   - Edit sample_profile.json with real data
   - Add your experiences, education, skills

2. **Integrate Into Application**
   - Use the API from your frontend/app
   - Display results to your users
   - Build on top of this foundation

3. **Deploy to Production**
   - Follow README.md deployment section
   - Use Docker or cloud platform
   - Setup monitoring and logging

4. **Extend Functionality**
   - Modify agent prompts for different output
   - Add new agents for other tasks
   - Integrate with database for persistence

---

## 💡 Pro Tips

### Tip 1: Environment File
Create `.env` file instead of exporting variables:

```bash
# .env
ANTHROPIC_API_KEY=sk-ant-...
SECRET_KEY=my-secret-key
```

Then start API:
```bash
python main.py
```
(FastAPI auto-loads .env)

### Tip 2: Save Token to File
```bash
# Get token and save
curl -X POST http://localhost:8000/token \
  -H "Content-Type: application/json" \
  -d '{"api_key": "demo-key-12345"}' | \
  python -c "import sys, json; print(json.load(sys.stdin)['token'])" > token.txt

# Use it
TOKEN=$(cat token.txt)
curl -X POST http://localhost:8000/generate \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d @sample_profile.json
```

### Tip 3: Pretty Print JSON
```bash
curl ... | python -m json.tool > resume.json
cat resume.json
```

### Tip 4: Test Different Profiles
Create multiple profiles:
```bash
cp sample_profile.json profile_john.json
cp sample_profile.json profile_jane.json
# Edit each, then test with each
```

---

## 🔗 Useful Links

| Resource | URL |
|----------|-----|
| **API Documentation** | http://localhost:8000/docs |
| **Anthropic Docs** | https://docs.anthropic.com/claude/reference/ |
| **FastAPI Docs** | https://fastapi.tiangolo.com/ |
| **JWT Info** | https://jwt.io/ |

---

## ✨ You're Ready!

You now have a production-ready AI Resume Generator running locally!

**Next:** Customize it, test it, deploy it, and build great applications with it!

Questions? Check out the full README.md and EXPLANATION.md for detailed info.

Happy building! 🚀
