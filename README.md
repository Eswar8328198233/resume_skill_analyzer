# Resume Skill Gap Analysis & Career Recommendation System

An AI-powered platform that analyzes resumes, identifies skill gaps, and recommends personalized learning paths using **IBM Granite 8b Code Instruct** on **Watsonx.ai**.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📄 Resume Upload | Supports PDF, DOCX, and TXT formats |
| 🎯 Career Targeting | 10 career tracks to analyze against |
| 🤖 AI Analysis | IBM Granite LLM identifies matched & missing skills |
| 📊 Readiness Score | Visual gauge showing career readiness percentage |
| 🗺️ Learning Path | Prioritized, resource-linked learning recommendations |
| 💡 Career Tips | Actionable career advice from the AI |

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set environment variables
Create a `.env` file (or export directly):
```
IBM_API_KEY=CeYXipYj9qEHJ8QmZQ46eTNN5iZKfjSSFqVXPGG_ge13
IBM_PROJECT_ID=a034988e-dfdb-4d4e-b0fb-a2ad4b8d99e6
IBM_URL=https://us-south.ml.cloud.ibm.com
```

### 3. Start the backend
```bash
python app.py
```
The API will start on **http://localhost:5000**

### 4. Open the frontend
Open `index.html` in your browser (double-click or use a local server):
```bash
# Optional: serve with Python
python -m http.server 8080
```
Then visit **http://localhost:8080**

---

## 🗂️ Project Structure

```
resume-skill/
├── app.py           # Flask backend with IBM Watsonx integration
├── index.html       # Frontend single-page application
├── requirements.txt # Python dependencies
└── README.md        # This file
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/careers` | List available career tracks |
| POST | `/api/analyze` | Analyze resume (multipart form-data) |

### POST `/api/analyze`
**Form fields:**
- `resume` — file (PDF / DOCX / TXT)
- `career_goal` — string (e.g. `"Data Scientist"`)

**Response:**
```json
{
  "candidate_name": "John Doe",
  "current_skills": ["Python", "SQL", "Excel"],
  "experience_level": "Junior",
  "education": "B.Tech Computer Science",
  "skill_gaps": ["Machine Learning", "TensorFlow", "MLOps"],
  "matched_skills": ["Python", "SQL"],
  "gap_percentage": 65,
  "readiness_score": 35,
  "learning_path": [
    {
      "priority": "High",
      "skill": "Machine Learning",
      "resource": "Machine Learning Specialization",
      "platform": "Coursera",
      "estimated_time": "3 months"
    }
  ],
  "career_tips": ["Build a portfolio with 2-3 ML projects", "..."],
  "summary": "John has a solid Python foundation but needs..."
}
```

---

## 🎓 Supported Career Tracks

- Data Scientist
- Software Engineer
- Frontend Developer
- Backend Developer
- DevOps Engineer
- Cybersecurity Analyst
- Product Manager
- Cloud Architect
- Machine Learning Engineer
- Full Stack Developer

---

## 🔧 Tech Stack

| Layer | Technology |
|---|---|
| LLM | IBM Granite 8b Code Instruct |
| AI Platform | IBM Watsonx.ai |
| Backend | Python 3.10+ / Flask |
| Frontend | Vanilla HTML5 + CSS3 + JavaScript |
| PDF Parsing | PyPDF2 |
| DOCX Parsing | python-docx |
