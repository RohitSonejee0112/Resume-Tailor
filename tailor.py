"""
Resume Maker — Main CLI Script

Paste a JD → AI creates an expert profile → scores the match → tailors resume & cover letter
→ compiles to PDF → saves in 'CompanyName - PositionTitle' folder.

Usage:
    python tailor.py
    python tailor.py --jd-file path/to/jd.txt
    python tailor.py --model llama-3.3-70b-versatile
"""
import sys
import os
import argparse
from pathlib import Path
import csv
from datetime import datetime

# Rich UI
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich import print as rprint

# Fix Windows console encoding for emoji output
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")

from config import (
    TEMPLATE_RESUME,
    TEMPLATE_COVER_LETTER,
    OUTPUT_DIR,
    TRACKER_FILE,
    validate_setup,
    GROQ_MODEL,
)
import config
from llm_client import (
    generate_expert_profile,
    get_match_score,
    tailor_resume,
    tailor_cover_letter,
    suggest_folder_name,
)
from compiler import compile_tex_to_pdf, check_pdflatex_available

console = Console()

def read_jd_from_stdin() -> str:
    """Read a multi-line JD from stdin. User types END on a new line to finish."""
    console.print(Panel("[bold cyan]📋 Paste the Job Description below.[/bold cyan]\n[italic]When done, type END on a new line and press Enter.[/italic]", expand=False))
    
    lines = []
    while True:
        try:
            line = input()
            if line.strip().upper() == "END":
                break
            lines.append(line)
        except EOFError:
            break

    jd = "\n".join(lines).strip()
    if not jd:
        console.print("[bold red]❌ No JD provided. Exiting.[/bold red]")
        sys.exit(1)
    return jd


def read_jd_from_file(filepath: str) -> str:
    """Read JD from a text file."""
    path = Path(filepath)
    if not path.exists():
        console.print(f"[bold red]❌ JD file not found: {path}[/bold red]")
        sys.exit(1)
    return path.read_text(encoding="utf-8").strip()


def confirm_folder_name(suggested: str) -> str:
    """Show suggested folder name and let user confirm or override."""
    console.print(f"\n[bold yellow]📁 Suggested folder name:[/bold yellow] {suggested}")
    user_input = console.input("   [italic]Press Enter to accept, or type a new name:[/italic] ").strip()
    return user_input if user_input else suggested


def extract_projects_context(tailored_resume_tex: str) -> str:
    import re
    match = re.search(
        r"\\section\{Projects\}(.*?)(?=\\section\{|\\end\{document\})",
        tailored_resume_tex,
        re.DOTALL,
    )
    if match:
        return match.group(1).strip()
    return "Projects section not found in tailored resume."


def main():
    parser = argparse.ArgumentParser(description="Tailor your resume & cover letter for a specific job description.")
    parser.add_argument("--jd-file", type=str, help="Path to a .txt file containing the JD (instead of pasting)")
    parser.add_argument("--model", type=str, default=None, help=f"Groq model to use (default: {GROQ_MODEL})")
    args = parser.parse_args()

    if args.model:
        config.GROQ_MODEL = args.model
        console.print(f"[dim]🤖 Using model: {args.model}[/dim]")

    # ── Banner ────────────────────────────────────────────────────────────
    console.print(Panel(
        "[bold white]🚀 AI RESUME TAILOR[/bold white]\n[cyan]Paste a JD → AI evaluates match → tailors docs → compiles PDFs[/cyan]", 
        style="bold blue", expand=False
    ))

    # ── Validate setup ────────────────────────────────────────────────────
    with console.status("[bold green]🔍 Checking setup..."):
        issues = validate_setup()
        has_critical = any(issue.startswith("❌") for issue in issues)

    for issue in issues:
        color = "red" if issue.startswith("❌") else "yellow"
        console.print(f"[{color}]{issue}[/{color}]")

    if has_critical:
        console.print("\n[bold red]❌ Critical issues found. Fix them and try again.[/bold red]")
        sys.exit(1)

    check_pdflatex_available()
    print()

    # ── Read JD ───────────────────────────────────────────────────────────
    if args.jd_file:
        jd_text = read_jd_from_file(args.jd_file)
        console.print(f"[green]📄 Read JD from:[/green] {args.jd_file}")
    else:
        jd_text = read_jd_from_stdin()

    console.print(f"[dim]📏 JD length: {len(jd_text)} characters[/dim]")

    resume_tex = TEMPLATE_RESUME.read_text(encoding="utf-8")
    cover_letter_tex = TEMPLATE_COVER_LETTER.read_text(encoding="utf-8")
    
    # ── Phase 1: Expert Profile ───────────────────────────────────────────
    with console.status("[bold magenta]🧠 Analyzing JD and creating expert profile..."):
        expert_profile = generate_expert_profile(jd_text)
    
    console.print(f"   [green]✅ Role:[/green] [bold]{expert_profile.get('expert_role', '')}[/bold]")
    console.print(f"   [green]✅ Domain:[/green] {expert_profile.get('domain', '')}")

    # ── Phase 1B: Match Score ─────────────────────────────────────────────
    with console.status("[bold cyan]📊 Calculating AI Match Score..."):
        match_data = get_match_score(jd_text, resume_tex)
    
    try:
        score_val = int(match_data.get("score", "0").replace("%", "").strip())
        score_color = "green" if score_val >= 75 else "yellow" if score_val >= 50 else "red"
    except:
        score_val = match_data.get("score", "0")
        score_color = "yellow"

    score_text = (
        f"[bold {score_color}]🏆 Match Score: {score_val}%[/bold {score_color}]\n\n"
        f"💡 [italic]{match_data.get('summary', '')}[/italic]\n"
        f"[bold red]⚠️ Missing Skills:[/bold red] {match_data.get('missing_skills', '')}"
    )
    console.print(Panel(score_text, title="[bold]Job Fit Analysis[/bold]", expand=False, border_style="cyan"))

    # ── Get folder name ───────────────────────────────────────────────────
    suggested_name = f"{expert_profile.get('company_name', 'Company')} - {expert_profile.get('position_title', 'Role')}"
    import re
    invalid_chars = r'[\\/:*?"<>|]'
    suggested_name = re.sub(invalid_chars, " ", suggested_name)
    suggested_name = re.sub(r"\s+", " ", suggested_name).strip()

    folder_name = confirm_folder_name(suggested_name)
    output_folder = OUTPUT_DIR / folder_name
    output_folder.mkdir(parents=True, exist_ok=True)
    console.print(f"[dim]📂 Output folder: {output_folder}[/dim]\n")

    # ── Phase 2A: Tailor Resume ───────────────────────────────────────────
    with console.status("[bold blue]📝 Tailoring Resume... (this takes a moment)"):
        tailored_resume = tailor_resume(jd_text, resume_tex, expert_profile)
    console.print("   [green]✅ Resume tailored![/green]")

    # ── Phase 2B: Tailor Cover Letter ─────────────────────────────────────
    projects_context = extract_projects_context(tailored_resume)
    with console.status("[bold blue]✉️ Tailoring Cover Letter..."):
        tailored_cover_letter = tailor_cover_letter(jd_text, cover_letter_tex, expert_profile, projects_context)
    console.print("   [green]✅ Cover Letter tailored![/green]\n")

    # ── Write Output ──────────────────────────────────────────────────────
    with console.status("[bold yellow]💾 Saving files..."):
        jd_path = output_folder / "jd.txt"
        jd_path.write_text(jd_text, encoding="utf-8")
        
        resume_tex_path = output_folder / "resume.tex"
        resume_tex_path.write_text(tailored_resume, encoding="utf-8")
        
        cl_tex_path = output_folder / "cover_letter.tex"
        cl_tex_path.write_text(tailored_cover_letter, encoding="utf-8")
    
    # ── Compile PDFs ──────────────────────────────────────────────────────
    with console.status("[bold magenta]📄 Compiling LaTeX to PDF..."):
        resume_pdf_ok = compile_tex_to_pdf(resume_tex_path)
        cl_pdf_ok = compile_tex_to_pdf(cl_tex_path)

    # ── Summary ───────────────────────────────────────────────────────────
    console.print("\n[bold green]🎉 Done! All files generated:[/bold green]")
    for f in sorted(output_folder.iterdir()):
        icon = "📄" if f.suffix == ".pdf" else "📝" if f.suffix == ".tex" else "📋"
        console.print(f"   {icon} {f.name}")

    # ── Track Application ─────────────────────────────────────────────────
    try:
        file_exists = TRACKER_FILE.exists()
        with open(TRACKER_FILE, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["Date", "Company", "Position", "Output Folder", "Match Score", "Status"])
            
            today = datetime.now().strftime("%Y-%m-%d")
            writer.writerow([
                today,
                expert_profile.get("company_name", ""),
                expert_profile.get("position_title", ""),
                str(output_folder),
                f"{score_val}%",
                "Tailored"
            ])
        console.print(f"\n[bold cyan]📈 Logged application (Score: {score_val}%) to {TRACKER_FILE.name}[/bold cyan]")
    except Exception as e:
        console.print(f"\n[yellow]⚠️ Could not log application to CSV: {e}[/yellow]")

    if not resume_pdf_ok or not cl_pdf_ok:
        console.print("\n[bold yellow]💡 Tip: PDFs were not compiled. You can:[/bold yellow]")
        console.print("   1. Install MiKTeX (https://miktex.org/download) and rerun")
        console.print("   2. Upload the .tex files to Overleaf manually\n")


if __name__ == "__main__":
    main()
