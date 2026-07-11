"""
End-to-end test for the IBM Granite analysis pipeline.
Run: python test_pipeline.py
"""
import json
import re
import warnings
warnings.filterwarnings("ignore")

from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

creds = Credentials(
    url    = "https://us-south.ml.cloud.ibm.com",
    api_key= "CeYXipYj9qEHJ8QmZQ46eTNN5iZKfjSSFqVXPGG_ge13",
)
model = ModelInference(
    model_id   = "ibm/granite-8b-code-instruct",
    credentials= creds,
    project_id = "a034988e-dfdb-4d4e-b0fb-a2ad4b8d99e6",
    params={
        GenParams.MAX_NEW_TOKENS: 1500,
        GenParams.TEMPERATURE:    0.3,
        GenParams.TOP_P:          0.9,
    },
)

resume_text = (
    "John Doe | john.doe@email.com\n"
    "Education: B.Tech Computer Science, 2022\n"
    "Skills: Python, Java, HTML, CSS, JavaScript, MySQL, Git, Flask, Excel\n"
    "Experience: Junior Developer Intern - TechCorp (2022)\n"
    " - Built REST APIs with Flask, SQL reporting, HTML/CSS dashboards\n"
    "Projects: Student Management System (Python/MySQL), Portfolio Website\n"
    "Certifications: Python for Everybody (Coursera), SQL Basics (LinkedIn)\n"
)

career_goal     = "Data Scientist"
required_skills = [
    "Python","Machine Learning","Deep Learning","Statistics","SQL",
    "Data Visualization","TensorFlow","PyTorch","NLP",
    "Feature Engineering","Model Deployment","A/B Testing",
]

prompt = (
    "<|system|>\n"
    "You are an expert career counsellor. Analyse the resume and return ONLY valid JSON with no markdown fences.\n"
    "<|user|>\n"
    f"RESUME:\n{resume_text}\n\n"
    f"TARGET CAREER: {career_goal}\n"
    f"REQUIRED SKILLS: {', '.join(required_skills)}\n\n"
    "Return ONLY a JSON object with these keys: candidate_name, current_skills (array), "
    "experience_level, education, skill_gaps (array), matched_skills (array), "
    "gap_percentage (int), readiness_score (int), "
    "learning_path (array of {priority,skill,resource,platform,estimated_time}), "
    "career_tips (array of strings), summary (string).\n"
    "<|assistant|>\n"
)

print("Sending request to IBM Granite...")
raw = model.generate_text(prompt=prompt).strip()
print(f"\nRAW response (first 600 chars):\n{raw[:600]}\n")

json_match = re.search(r"\{[\s\S]*\}", raw)
if not json_match:
    print("ERROR: No JSON object found in response")
    raise SystemExit(1)

result = json.loads(json_match.group())
print("JSON parsed successfully!")
print(f"  Candidate      : {result.get('candidate_name')}")
print(f"  Experience     : {result.get('experience_level')}")
print(f"  Readiness      : {result.get('readiness_score')}%")
print(f"  Gap %          : {result.get('gap_percentage')}%")
print(f"  Matched skills : {result.get('matched_skills')}")
print(f"  Skill gaps     : {result.get('skill_gaps')}")
print(f"  Learning items : {len(result.get('learning_path', []))}")
print(f"  Tips           : {len(result.get('career_tips', []))}")
print(f"\nSummary: {result.get('summary')}")
print("\nPipeline test PASSED")
