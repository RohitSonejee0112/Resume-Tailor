# 🚀 AI-Powered Job Application Tailor

![Groq](https://img.shields.io/badge/Powered%20by-Groq-f55036?style=for-the-badge) ![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white) ![LaTeX](https://img.shields.io/badge/LaTeX-008080?style=for-the-badge&logo=latex&logoColor=white)

An automated Python CLI tool that parses job descriptions and dynamically tailors your master LaTeX resume and cover letter using **Meta's Llama 3.3 70B** model via the lightning-fast **Groq API**.

## ✨ Features
- **Instant Tailoring**: Uses Groq's LPUs to generate expert profiles and tailor documents in seconds.
- **JD Match Scoring**: Evaluates your master resume against the JD, provides a Match %, and lists missing skills *before* tailoring.
- **Modern Web GUI**: A sleek, browser-based interface built with Streamlit for a true 1-click tailoring experience.
- **Terminal CLI Option**: Prefer the terminal? Enjoy a gorgeous CLI experience with color-coded panels built on `Rich`.
- **LaTeX Compilation**: Automatically compiles your tailored `.tex` files into beautiful PDFs.
- **Job Tracker**: Automatically logs every application (Date, Company, Role, Score, Status) to a CSV spreadsheet.
- **Zero Cost**: Runs entirely on Groq's free API tier.

## 🛠️ Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/ai-resume-tailor.git
   cd ai-resume-tailor
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Get your free Groq API Key:**
   - Go to [console.groq.com/keys](https://console.groq.com/keys) and create a free account.
   - Generate a new API key.

4. **Configure the environment:**
   - Copy `.env.example` to `.env`
   - Paste your API key into `.env`.

5. **Install a LaTeX Compiler:**
   - **Windows:** Install [MiKTeX](https://miktex.org/download)
   - **Mac:** Install [MacTeX](https://www.tug.org/mactex/)
   - **Linux:** `sudo apt-get install texlive-full`

## 🚀 Usage

You can run the tool in two ways: either via the gorgeous new Web Interface or the classic Terminal CLI.

### Option A: Web App Interface (Recommended)
Run the Streamlit application to open the tool in your browser:
```bash
streamlit run app.py
```
*Just paste your JD into the web form and click the "Tailor My Resume" button!*

### Option B: Terminal CLI
Run the standard Python script and paste your Job Description when prompted:
```bash
python tailor.py
```
*(When finished pasting, type `END` on a new line and press Enter.)*

Your tailored PDFs and LaTeX files will be generated inside the `job_applications/` folder!

## 💡 Example Transformation

Curious how the AI actually rewrites your master resume to match a job description? 

👉 **[Click here to see a full-length, real-world example!](EXAMPLE.md)**
