"""
Streamlit Web GUI for AI Resume Tailor
"""
import streamlit as st
import os
import re
import csv
from datetime import datetime
from pathlib import Path

from config import (
    TEMPLATE_RESUME,
    TEMPLATE_COVER_LETTER,
    OUTPUT_DIR,
    TRACKER_FILE,
    validate_setup,
    GROQ_MODEL,
)
from llm_client import (
    generate_expert_profile,
    get_match_score,
    tailor_resume,
    tailor_cover_letter,
)
from compiler import compile_tex_to_pdf, check_pdflatex_available

st.set_page_config(page_title="AI Resume Tailor", page_icon="🚀", layout="centered")

def init_tracker():
    if not TRACKER_FILE.exists():
        with open(TRACKER_FILE, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "Company", "Position", "Output Folder", "Match Score", "Status"])

def log_application(company, position, folder, score):
    init_tracker()
    try:
        with open(TRACKER_FILE, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([datetime.now().strftime("%Y-%m-%d"), company, position, folder, score, "Tailored"])
    except Exception as e:
        st.error(f"Could not log to tracker: {e}")

def main():
    st.title("🚀 AI Resume Tailor")
    st.markdown(f"**Powered by Meta Llama 3.3 70B via Groq (`{GROQ_MODEL}`)**")

    # Setup Check
    issues = validate_setup()
    if any(i.startswith("❌") for i in issues):
        st.error("Critical Setup Issues Found:")
        for i in issues:
            st.write(i)
        st.stop()
    
    if not check_pdflatex_available():
        st.warning("pdflatex not found! The tool will generate .tex files, but cannot compile them to PDF automatically. Please install MiKTeX.")

    # Input
    jd_text = st.text_area("📋 Paste the Job Description here:", height=300)
    
    if st.button("✨ Tailor My Resume & Cover Letter", type="primary"):
        if not jd_text.strip():
            st.error("Please paste a Job Description first!")
            st.stop()

        resume_tex = TEMPLATE_RESUME.read_text(encoding="utf-8")
        cover_letter_tex = TEMPLATE_COVER_LETTER.read_text(encoding="utf-8")

        # Phase 1: Expert Profile
        with st.spinner("🧠 Analyzing JD & Building Expert Profile..."):
            expert_profile = generate_expert_profile(jd_text)
            company = expert_profile.get("company_name", "Company")
            role = expert_profile.get("position_title", "Role")
            st.success(f"**Identified Role:** {role} at {company}")

        # Phase 1B: Match Score
        with st.spinner("📊 Calculating AI Match Score..."):
            match_data = get_match_score(jd_text, resume_tex)
            score_val = match_data.get("score", "0").replace("%", "").strip()
            try:
                score_int = int(score_val)
            except:
                score_int = 0
            
            st.subheader("Job Fit Analysis")
            col1, col2 = st.columns([1, 3])
            col1.metric("Match Score", f"{score_int}%")
            col2.info(match_data.get("summary", ""))
            if match_data.get("missing_skills") and match_data.get("missing_skills").lower() != "none":
                st.error(f"**Missing Skills:** {match_data.get('missing_skills')}")

        # Setup Folder
        invalid_chars = r'[\\/:*?"<>|]'
        suggested_name = re.sub(invalid_chars, " ", f"{company} - {role}")
        suggested_name = re.sub(r"\s+", " ", suggested_name).strip()
        output_folder = OUTPUT_DIR / suggested_name
        output_folder.mkdir(parents=True, exist_ok=True)

        # Phase 2A: Resume
        with st.spinner("📝 Rewriting Resume... (This takes a moment)"):
            tailored_resume = tailor_resume(jd_text, resume_tex, expert_profile)
        
        # Extract Projects Context for CL
        match = re.search(r"\\section\{Projects\}(.*?)(?=\\section\{|\\end\{document\})", tailored_resume, re.DOTALL)
        projects_context = match.group(1).strip() if match else "Projects not found."

        # Phase 2B: Cover Letter
        with st.spinner("✉️ Writing Cover Letter..."):
            tailored_cover_letter = tailor_cover_letter(jd_text, cover_letter_tex, expert_profile, projects_context)

        # Save & Compile
        with st.spinner("💾 Saving and Compiling PDFs..."):
            jd_path = output_folder / "jd.txt"
            jd_path.write_text(jd_text, encoding="utf-8")
            
            resume_tex_path = output_folder / "resume.tex"
            resume_tex_path.write_text(tailored_resume, encoding="utf-8")
            
            cl_tex_path = output_folder / "cover_letter.tex"
            cl_tex_path.write_text(tailored_cover_letter, encoding="utf-8")

            resume_pdf_ok = compile_tex_to_pdf(resume_tex_path)
            cl_pdf_ok = compile_tex_to_pdf(cl_tex_path)

        log_application(company, role, str(output_folder), f"{score_int}%")

        st.success(f"🎉 All done! Files are automatically saved and organized locally at:")
        st.code(str(output_folder.absolute()), language="bash")

        # Since it runs locally on Windows, we can just open the folder for them!
        if sys.platform == "win32":
            if st.button("📂 Open Output Folder"):
                os.startfile(output_folder)
        else:
            st.info("Check the folder above to find your tailored PDFs and LaTeX files!")

if __name__ == "__main__":
    main()
