import os
import json
import re
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import PyPDF2
import docx
from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

load_dotenv()

app = Flask(__name__)
CORS(app)

# ── IBM Watsonx credentials ──────────────────────────────────────────────────
IBM_API_KEY    = os.getenv("IBM_API_KEY",    "CeYXipYj9qEHJ8QmZQ46eTNN5iZKfjSSFqVXPGG_ge13")
IBM_PROJECT_ID = os.getenv("IBM_PROJECT_ID", "a034988e-dfdb-4d4e-b0fb-a2ad4b8d99e6")
IBM_URL        = os.getenv("IBM_URL",        "https://us-south.ml.cloud.ibm.com")

credentials = Credentials(
    url    = IBM_URL,
    api_key= IBM_API_KEY,
)

model = ModelInference(
    model_id   = "ibm/granite-8b-code-instruct",
    credentials= credentials,
    project_id = IBM_PROJECT_ID,
    params={
        GenParams.MAX_NEW_TOKENS: 2048,
        GenParams.TEMPERATURE:    0.3,
        GenParams.TOP_P:          0.9,
        GenParams.STOP_SEQUENCES: ["<|endoftext|>"],
    },
)

# ── Helpers ──────────────────────────────────────────────────────────────────
CAREER_SKILL_MAP = {
    "Data Scientist": [
        "Python", "Machine Learning", "Deep Learning", "Statistics",
        "SQL", "Data Visualization", "TensorFlow", "PyTorch", "NLP",
        "Feature Engineering", "Model Deployment", "A/B Testing",
    ],
    "Software Engineer": [
        "Python", "Java", "C++", "Data Structures", "Algorithms",
        "System Design", "REST APIs", "Git", "Docker", "Kubernetes",
        "CI/CD", "Agile", "Cloud (AWS/Azure/GCP)",
    ],
    "Frontend Developer": [
        "HTML", "CSS", "JavaScript", "React", "TypeScript",
        "Responsive Design", "Git", "REST APIs", "Testing",
        "Performance Optimization", "Accessibility",
    ],
    "Backend Developer": [
        "Python", "Node.js", "Java", "Databases", "REST APIs",
        "GraphQL", "Docker", "Kubernetes", "Cloud Services",
        "Security", "Caching", "Message Queues",
    ],
    "DevOps Engineer": [
        "Linux", "Docker", "Kubernetes", "CI/CD", "Terraform",
        "Ansible", "Cloud Platforms", "Monitoring", "Shell Scripting",
        "Git", "Security Best Practices",
    ],
    "Cybersecurity Analyst": [
        "Network Security", "Penetration Testing", "SIEM",
        "Vulnerability Assessment", "Python", "Linux",
        "Incident Response", "Cryptography", "Compliance (ISO 27001, NIST)",
        "Firewalls & IDS/IPS",
    ],
    "Product Manager": [
        "Product Strategy", "Roadmapping", "User Research",
        "Data Analysis", "Agile/Scrum", "Stakeholder Management",
        "A/B Testing", "Wireframing", "SQL", "Communication",
    ],
    "Cloud Architect": [
        "AWS", "Azure", "GCP", "Networking", "Security",
        "Infrastructure as Code", "Containers", "Serverless",
        "Cost Optimization", "High Availability Design",
    ],
    "Machine Learning Engineer": [
        "Python", "Machine Learning", "Deep Learning", "MLOps",
        "TensorFlow", "PyTorch", "Docker", "Kubernetes",
        "Feature Stores", "Model Monitoring", "Distributed Training",
    ],
    "Full Stack Developer": [
        "HTML", "CSS", "JavaScript", "React", "Node.js",
        "Databases", "REST APIs", "Git", "Docker",
        "Cloud Deployment", "Testing",
    ],
}


def extract_text_from_pdf(file_bytes: bytes) -> str:
    import io
    reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def extract_text_from_docx(file_bytes: bytes) -> str:
    import io
    doc = docx.Document(io.BytesIO(file_bytes))
    return "\n".join(para.text for para in doc.paragraphs)


def build_analysis_prompt(resume_text: str, career_goal: str) -> str:
    required_skills = CAREER_SKILL_MAP.get(career_goal, [])
    skills_list     = ", ".join(required_skills) if required_skills else "general industry skills"
    total_required  = len(required_skills) if required_skills else 10
    return f"""<|system|>
You are an expert career counsellor and technical recruiter. Analyse the resume and return ONLY a valid JSON object — no markdown, no extra text.

PERCENTAGE RULES (follow exactly):
- matched_skills  = required skills the candidate already has
- skill_gaps      = required skills the candidate is missing
- gap_percentage  = round( len(skill_gaps) / {total_required} * 100 )   [integer 0-100]
- readiness_score = round( len(matched_skills) / {total_required} * 100 ) [integer 0-100]
- gap_percentage + readiness_score must equal 100
<|user|>
RESUME:
\"\"\"
{resume_text[:4000]}
\"\"\"

TARGET CAREER: {career_goal}
REQUIRED SKILLS ({total_required} total): {skills_list}

Return ONLY this JSON (no markdown fences):
{{
  "candidate_name": "<name from resume or 'Not specified'>",
  "current_skills": ["<skill1>", "<skill2>"],
  "experience_level": "<Fresher | Junior | Mid-level | Senior>",
  "education": "<highest qualification>",
  "matched_skills": ["<skills from the required list that the candidate HAS>"],
  "skill_gaps": ["<skills from the required list that the candidate is MISSING>"],
  "gap_percentage": <integer: round(len(skill_gaps)/{total_required}*100)>,
  "readiness_score": <integer: round(len(matched_skills)/{total_required}*100)>,
  "learning_path": [
    {{
      "priority": "<High | Medium | Low>",
      "skill": "<skill name — must be from skill_gaps>",
      "resource": "<specific well-known course name>",
      "platform": "<Coursera | edX | YouTube | Udemy | freeCodeCamp | Kaggle | fast.ai | IBM SkillsBuild | HuggingFace | LinkedIn Learning | Pluralsight | etc>",
      "estimated_time": "<e.g. 4 weeks>"
    }}
  ],
  "career_tips": ["<tip1>", "<tip2>", "<tip3>", "<tip4>", "<tip5>"],
  "summary": "<2-3 sentence personalised summary>"
}}
<|assistant|>
"""


# ── Routes ───────────────────────────────────────────────────────────────────
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model": "ibm/granite-8b-code-instruct"})


@app.route("/api/careers", methods=["GET"])
def get_careers():
    return jsonify({"careers": list(CAREER_SKILL_MAP.keys())})


@app.route("/api/analyze", methods=["POST"])
def analyze():
    if "resume" not in request.files:
        return jsonify({"error": "No resume file provided"}), 400

    file        = request.files["resume"]
    career_goal = request.form.get("career_goal", "Software Engineer")

    filename = file.filename.lower()
    raw      = file.read()

    try:
        if filename.endswith(".pdf"):
            resume_text = extract_text_from_pdf(raw)
        elif filename.endswith(".docx"):
            resume_text = extract_text_from_docx(raw)
        elif filename.endswith(".txt"):
            resume_text = raw.decode("utf-8", errors="ignore")
        else:
            return jsonify({"error": "Unsupported file type. Use PDF, DOCX, or TXT."}), 400
    except Exception as exc:
        return jsonify({"error": f"Could not read file: {str(exc)}"}), 500

    if not resume_text.strip():
        return jsonify({"error": "Resume appears to be empty or unreadable."}), 400

    prompt = build_analysis_prompt(resume_text, career_goal)

    try:
        response    = model.generate_text(prompt=prompt)
        raw_text    = response.strip()

        # Extract JSON block if the model wrapped it in markdown fences
        json_match  = re.search(r"\{[\s\S]*\}", raw_text)
        if not json_match:
            return jsonify({"error": "Model did not return valid JSON", "raw": raw_text}), 500

        result = json.loads(json_match.group())
        result["career_goal"]     = career_goal
        result["required_skills"] = CAREER_SKILL_MAP.get(career_goal, [])

        # ── Server-side percentage correction (override LLM if maths is wrong)
        required   = CAREER_SKILL_MAP.get(career_goal, [])
        total      = len(required) if required else 1
        matched    = result.get("matched_skills", [])
        gaps       = result.get("skill_gaps",     [])
        n_matched  = len(matched)
        n_gaps     = len(gaps)

        # Recalculate from actual lists returned by the model
        if n_matched + n_gaps > 0:
            real_readiness = round(n_matched / (n_matched + n_gaps) * 100)
        else:
            real_readiness = round(n_matched / total * 100)
        result["readiness_score"] = real_readiness
        result["gap_percentage"]  = 100 - real_readiness

        return jsonify(result)

    except json.JSONDecodeError as exc:
        return jsonify({"error": f"JSON parse error: {str(exc)}", "raw": raw_text}), 500
    except Exception as exc:
        return jsonify({"error": f"Analysis failed: {str(exc)}"}), 500


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True, port=5000)
