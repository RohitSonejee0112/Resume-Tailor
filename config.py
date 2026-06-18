"""
Configuration for the AI Job Application Tailor.
"""
import os
import shutil
from pathlib import Path
from dotenv import load_dotenv

# Load .env file if present
load_dotenv(Path(__file__).parent / ".env")

# ── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent.resolve()
TEMPLATE_RESUME = BASE_DIR / "resume.tex"
TEMPLATE_COVER_LETTER = BASE_DIR / "cover_letter.tex"
OUTPUT_DIR = BASE_DIR / "job_applications"
TRACKER_FILE = BASE_DIR / "job_applications_tracker.csv"

# ── Groq API Settings ────────────────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# ── LaTeX Compiler ───────────────────────────────────────────────────────────
def find_pdflatex() -> str | None:
    """Find pdflatex in PATH. Returns path or None."""
    return shutil.which("pdflatex")

PDFLATEX_PATH = find_pdflatex()

# ── Validation ───────────────────────────────────────────────────────────────
def validate_setup() -> list[str]:
    """Check setup and return list of issues (empty = all good)."""
    issues = []
    
    if not GROQ_API_KEY or GROQ_API_KEY == "your_groq_api_key_here":
        issues.append(
            "❌ GROQ_API_KEY not set. Add it to your .env file:\n"
            "   GROQ_API_KEY=your_key_here\n"
            "   Get your free key at: https://console.groq.com/keys"
        )
        
    if not TEMPLATE_RESUME.exists():
        issues.append(f"❌ Master resume not found: {TEMPLATE_RESUME}")
    if not TEMPLATE_COVER_LETTER.exists():
        issues.append(f"❌ Master cover letter not found: {TEMPLATE_COVER_LETTER}")
        
    if not PDFLATEX_PATH:
        issues.append(
            "⚠️  pdflatex not found. PDFs will not be compiled.\n"
            "   Install MiKTeX (Windows) or TeX Live (Mac/Linux).\n"
            "   (The .tex files will still be generated — you can use Overleaf.)"
        )
        
    return issues
