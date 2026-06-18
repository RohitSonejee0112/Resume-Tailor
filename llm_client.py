"""
Groq API client for the Resume Maker tool.
Two-phase approach:
  1. Analyze JD → Create domain expert profile
  2. Use expert profile to tailor resume & cover letter
"""
import re
import sys
import time
import groq
from config import GROQ_API_KEY, GROQ_MODEL
from prompts import (
    PHASE1_EXPERT_PROMPT,
    PHASE1B_MATCH_SCORE_PROMPT,
    PHASE2_RESUME_PROMPT,
    PHASE2_COVER_LETTER_PROMPT,
    FOLDER_NAME_PROMPT,
)

def _call_groq(prompt: str, max_retries: int = 4) -> str:
    """Send a prompt to Groq and return the text response. Retries on rate limits."""
    client = groq.Groq(api_key=GROQ_API_KEY)
    
    for attempt in range(1, max_retries + 1):
        try:
            print(f"   ⚡ Sending request to Groq ({GROQ_MODEL})...")
            completion = client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
            )
            return completion.choices[0].message.content.strip()
        except Exception as e:
            error_str = str(e).lower()
            if "429" in error_str or "rate limit" in error_str:
                wait = 15 * attempt  # Backoff
                print(f"   ⏳ Rate limit reached (429). Waiting {wait}s to cool down... (attempt {attempt}/{max_retries})")
                time.sleep(wait)
                if attempt == max_retries:
                    print(f"\n❌ Groq Rate Limit Error: {e}")
                    sys.exit(1)
            else:
                print(f"\n❌ Groq API Error: {e}")
                sys.exit(1)

def _parse_expert_profile(raw: str) -> dict:
    """Parse the Phase 1 expert profile response into a dict."""
    fields = {
        "expert_role": "EXPERT_ROLE",
        "domain": "DOMAIN",
        "key_skills": "KEY_SKILLS",
        "key_technologies": "KEY_TECHNOLOGIES",
        "soft_skills": "SOFT_SKILLS",
        "company_name": "COMPANY_NAME",
        "position_title": "POSITION_TITLE",
    }
    
    profile = {}
    for key, tag in fields.items():
        pattern = f"<{tag}>(.*?)</{tag}>"
        match = re.search(pattern, raw, re.DOTALL)
        profile[key] = match.group(1).strip() if match else ""
        
    return profile

def generate_expert_profile(jd_text: str) -> dict:
    """Phase 1: Analyze JD and return an expert profile dict."""
    prompt = PHASE1_EXPERT_PROMPT.format(jd_text=jd_text)
    raw = _call_groq(prompt)
    return _parse_expert_profile(raw)

def get_match_score(jd_text: str, master_resume_tex: str) -> dict:
    """Phase 1B: Compare JD to Master Resume and return a match score dict."""
    prompt = PHASE1B_MATCH_SCORE_PROMPT.format(jd_text=jd_text, resume_tex=master_resume_tex)
    raw = _call_groq(prompt)
    
    score_dict = {"score": "0", "summary": "", "missing_skills": ""}
    for line in raw.split("\n"):
        if line.startswith("SCORE:"):
            score_dict["score"] = line.replace("SCORE:", "").strip()
        elif line.startswith("SUMMARY:"):
            score_dict["summary"] = line.replace("SUMMARY:", "").strip()
        elif line.startswith("MISSING_SKILLS:"):
            score_dict["missing_skills"] = line.replace("MISSING_SKILLS:", "").strip()
            
    return score_dict

def tailor_resume(jd_text: str, master_resume_tex: str, expert_profile: dict) -> str:
    """Phase 2A: Tailor the resume using the expert profile."""
    prompt = PHASE2_RESUME_PROMPT.format(
        jd_text=jd_text,
        resume_tex=master_resume_tex,
        expert_role=expert_profile.get("expert_role", ""),
        domain=expert_profile.get("domain", ""),
        key_skills=expert_profile.get("key_skills", ""),
        key_technologies=expert_profile.get("key_technologies", ""),
        soft_skills=expert_profile.get("soft_skills", ""),
    )
    return _call_groq(prompt)

def tailor_cover_letter(jd_text: str, master_cl_tex: str, expert_profile: dict) -> str:
    """Phase 2B: Tailor the cover letter using the expert profile."""
    prompt = PHASE2_COVER_LETTER_PROMPT.format(
        jd_text=jd_text,
        master_cover_letter_tex=master_cl_tex,
        expert_role=expert_profile.get("expert_role", ""),
        company_name=expert_profile.get("company_name", ""),
        position_title=expert_profile.get("position_title", ""),
    )
    return _call_groq(prompt)

def suggest_folder_name(expert_profile: dict) -> str:
    """Generate a clean folder name for the job application."""
    prompt = FOLDER_NAME_PROMPT.format(
        company_name=expert_profile.get("company_name", ""),
        position_title=expert_profile.get("position_title", ""),
    )
    folder_name = _call_groq(prompt, max_retries=2)
    
    # Fallback if generation fails or is too long
    if not folder_name or len(folder_name) > 100 or "<" in folder_name:
        company = expert_profile.get('company_name', 'Company').strip()
        role = expert_profile.get('position_title', 'Role').strip()
        folder_name = f"{company} - {role}"
        
    # Sanitize for Windows/Linux filesystems
    folder_name = re.sub(r'[<>:"/\\|?*]', '', folder_name)
    return folder_name.strip()
