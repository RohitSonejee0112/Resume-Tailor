"""
Two-phase prompt templates for the Resume Maker tool.

Phase 1: Analyze JD → Create a domain expert persona
Phase 2: Use that expert persona to tailor the resume & cover letter
"""

# ─────────────────────────────────────────────────────────────────────────────
# PHASE 1: Domain Expert Creation
# ─────────────────────────────────────────────────────────────────────────────
PHASE1_EXPERT_PROMPT = """You are a career strategy AI. Given the following Job Description, create a concise domain expert persona.

## Job Description:
{jd_text}

## Your Task:
Analyze this JD deeply and output a structured expert profile in the following format:

EXPERT_ROLE: [The senior role title this expert would hold, e.g., "Senior Cloud Software Architect"]
DOMAIN: [The primary industry/field, e.g., "Enterprise Cloud Software & Commodity Risk Analytics"]
KEY_SKILLS: [Comma-separated list of the most important technical skills from the JD]
KEY_TECHNOLOGIES: [Comma-separated list of specific technologies, tools, frameworks mentioned or implied]
SOFT_SKILLS: [Comma-separated list of important soft skills/qualities the JD values]
COMPANY_NAME: [Extract the company name from the JD]
POSITION_TITLE: [Extract the exact position/role title from the JD]
HIRING_PRIORITIES: [What does this company MOST care about? 2-3 sentences on what would make a candidate stand out]
INDUSTRY_CONTEXT: [Brief context about the industry/team and what problems they solve]

Be precise and thorough. This expert profile will be used to tailor a resume and cover letter."""

# ─────────────────────────────────────────────────────────────────────────────
# PHASE 1B: Match Score Generation
# ─────────────────────────────────────────────────────────────────────────────
PHASE1B_MATCH_SCORE_PROMPT = """You are an expert technical recruiter and AI match-making assistant.
I will provide you with a candidate's Master Resume (LaTeX) and a Job Description.

## MASTER RESUME:
{resume_tex}

## JOB DESCRIPTION:
{jd_text}

## Your Task:
Analyze how well the candidate's master resume aligns with the job description. Output your response EXACTLY in the following format with no other text:

SCORE: [A number from 0 to 100 representing the match percentage]
SUMMARY: [A 1-sentence summary of why this score was given]
MISSING_SKILLS: [A comma-separated list of 2-3 important skills from the JD that are completely missing from the master resume, or "None" if perfectly matched]
"""

# ─────────────────────────────────────────────────────────────────────────────
# PHASE 2A: Resume Tailoring
# ─────────────────────────────────────────────────────────────────────────────
PHASE2_RESUME_PROMPT = """You are a {expert_role} with deep expertise in {domain}.

You understand exactly what hiring managers in this field look for:
- Key skills they value: {key_skills}
- Key technologies: {key_technologies}
- Soft skills: {soft_skills}
- What makes candidates stand out: {hiring_priorities}
- Industry context: {industry_context}

## Your Task:
You are tailoring a resume for the position of **{position_title}** at **{company_name}**.

Below is the candidate's MASTER resume in LaTeX format. It contains **7 projects** in the "Projects" section.

### CRITICAL INSTRUCTIONS:
1. **SELECT exactly 3 projects** that are MOST relevant to this specific JD. REMOVE the other 4 projects entirely.
2. **REWORD the 3 selected projects** to emphasize skills, technologies, and keywords from the JD. Make the bullet points speak directly to what this role needs. Do NOT fabricate experience — only reframe existing work.
3. **EDIT the Professional Summary** to be laser-focused on this specific role and company.
4. **EDIT the Technical Skills** section to reorder/reword skills to match the JD's priorities.
5. **EDIT the subtitle line** in the header (the \\textit line with "Master's Student | ...") to match this specific role.
6. **DO NOT CHANGE**: Name, contact info, education details, work experience section, or any LaTeX commands/structure.
7. **PRESERVE ALL LaTeX FORMATTING EXACTLY**: Every \\resumeSubheading, \\resumeItem, \\resumeItemListStart, \\resumeItemListEnd, \\vspace, backslash, ampersand escaping (\\&), percentage signs, curly braces, etc. must remain syntactically correct.
8. **IMPORTANT: ALWAYS escape ampersands** (`\\&`) when used as "and" in regular text (e.g., "Research \\& Development"). Do NOT leave them unescaped (`&`) unless they are explicitly separating table columns.
9. **Return ONLY the complete, compilable LaTeX file**. No markdown fences, no explanations, no comments about your changes. Just pure LaTeX starting from %--- and ending with \\end{{document}}.

## MASTER RESUME (LaTeX):
{resume_tex}

## JOB DESCRIPTION (for reference):
{jd_text}

Output the COMPLETE modified LaTeX file now:"""

# ─────────────────────────────────────────────────────────────────────────────
# PHASE 2B: Cover Letter Tailoring
# ─────────────────────────────────────────────────────────────────────────────
PHASE2_COVER_LETTER_PROMPT = """You are a {expert_role} with deep expertise in {domain}.

You understand exactly what hiring managers in this field look for:
- Key skills they value: {key_skills}
- Key technologies: {key_technologies}
- Soft skills: {soft_skills}
- What makes candidates stand out: {hiring_priorities}
- Industry context: {industry_context}

## Your Task:
You are writing a tailored cover letter for the position of **{position_title}** at **{company_name}**.

Below is the candidate's MASTER cover letter in LaTeX format. Use it as a structural template.

### CRITICAL INSTRUCTIONS:
1. **REWRITE the subject line** ("Re: Application for...") to match this specific role.
2. **UPDATE the header subtitle** (the \\textit line) to match this role.
3. **UPDATE the addressee section** with the correct company name, team name (if known from JD), and location (if known). If not known, use a reasonable generic like "Hiring Manager" and the company name.
4. **REWRITE the body paragraphs** to:
   - Express genuine excitement for THIS specific role and company
   - Highlight the 3 most relevant experiences/projects that match the JD
   - Use keywords and terminology from the JD naturally
   - Show understanding of what the team/company does
5. **KEEP the same overall structure**: header, date, addressee, subject line, greeting, 3-4 body paragraphs (intro, bullet points of relevant experience, closing interest), signature.
6. **KEEP exactly 3 bullet points** in the itemize section, each highlighting a different relevant strength.
7. **DO NOT CHANGE**: Name, contact info, location line, or any LaTeX commands/structure.
8. **PRESERVE ALL LaTeX FORMATTING EXACTLY**: Every command, backslash, escaping, curly braces, etc. must remain syntactically correct.
9. **Return ONLY the complete, compilable LaTeX file**. No markdown fences, no explanations. Just pure LaTeX starting from %--- and ending with \\end{{document}}.

## MASTER COVER LETTER (LaTeX):
{cover_letter_tex}

## JOB DESCRIPTION (for reference):
{jd_text}

## SELECTED PROJECTS (from the tailored resume — reference these in the cover letter):
{selected_projects_context}

Output the COMPLETE modified LaTeX file now:"""

# ─────────────────────────────────────────────────────────────────────────────
# PHASE 3: Folder Name Extraction
# ─────────────────────────────────────────────────────────────────────────────
FOLDER_NAME_PROMPT = """Extract the company name and position title from this job description.

Job Description:
{jd_text}

Return ONLY a single line in this exact format (no other text):
CompanyName - PositionTitle

Rules:
- Use the official company name (e.g., "SAP", "Google", "Microsoft")
- Use the exact position title from the JD
- Replace any characters that are invalid in folder names (/ \\ : * ? " < > |) with spaces
- Keep it concise but descriptive

Example outputs:
SAP - Working Student Cloud Software Development
Google - Software Engineer Intern
BMW - Data Science Working Student

Your response (one line only):"""
