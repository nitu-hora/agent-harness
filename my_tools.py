from pathlib import Path
from tools import tool
import subprocess

WORKSPACE = Path("workspace").resolve()

@tool
def read_file(name: str, start: int = 0):
    """Read a file from the workspace (README files of the StudyBuddy,
      Ask-DB and DocuChat projects), 2000 characters at a time.
      Use start to begin at a position, e.g. one given by search_files."""
    full = (WORKSPACE / name).resolve()
    if not full.is_relative_to(WORKSPACE):
        return "error: you can only read files inside the workspace folder"
    if not full.is_file():
        return "error: no file called " + name
    text = full.read_text(encoding="utf-8", errors="ignore")
    part = text[start:start + 2000]
    if start + 2000 < len(text):
        part += "\n...(more text: call again with start=" + str(start + 2000) + ")"
    return part

@tool
def search_files(word: str):
    "Find a word in the workspace files (README files of the StudyBuddy, Ask-DB and DocuChat projects). Returns file name, position and matching line. To read around a match, call read_file with that start."
    found = []
    for f in WORKSPACE.rglob("*"):
        if not f.is_file():
            continue
        text = f.read_text(encoding="utf-8", errors="ignore")
        count = 0
        pos = 0
        for line in text.splitlines(keepends=True):
            if word.lower() in line.lower() and count < 3:
                found.append(f.name + " (start=" + str(pos) + "): " + line.strip()[:150])
                count += 1
            pos += len(line)
    if not found:
        return "no files contain " + word
    return "\n".join(found[:10])

ASK_DB = Path("../ask-db").resolve()
ASK_DB_PYTHON = ASK_DB / ".venv" / "Scripts" / "python.exe"
ASK_DB_CODE = "import sys; sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, 'src'); from agent import ask; print('ANSWER:', ask(sys.argv[1], save=False)['answer'])"

@tool
def ask_db(question: str):
    "Ask a plain-English question about the Chinook music store database (artists, albums, tracks, customers, invoices). Returns the answer."
    try:
        done = subprocess.run([str(ASK_DB_PYTHON), "-c", ASK_DB_CODE, question],
                            cwd=ASK_DB, capture_output=True, text=True,
                            encoding="utf-8", errors="ignore", timeout=60)
    except subprocess.TimeoutExpired:
        return "error: Ask-DB took longer than 60 seconds"
    if done.returncode != 0:
        return "error: Ask-DB failed: " + done.stderr.strip()[-300:]
    return done.stdout.split("ANSWER:")[-1].strip()[:2000]

STUDYBUDDY = Path("../studybuddy-ai").resolve()
STUDYBUDDY_PYTHON = r"C:\Users\sapna\AppData\Local\Programs\Python\Python313\python.exe"
STUDYBUDDY_CODE = "import sys; sys.path.insert(0, '.'); from src.rag.pipeline import answer_question; r = answer_question(sys.argv[1]); print('ANSWER:', r.get('answer'))"

@tool
def ask_studybuddy(question: str):
    "Explain a course topic (LLMs, RAG, attention, LoRA, agents) from the IIT Kharagpur Generative AI lecture notes. Only for course topics. Not for questions about how the StudyBuddy, Ask-DB or DocuChat projects are built: for those, use search_files and read_file."
    try:
        done = subprocess.run([STUDYBUDDY_PYTHON, "-c", STUDYBUDDY_CODE, question],
                            cwd=STUDYBUDDY, capture_output=True, text=True,
                            encoding="utf-8", errors="ignore", timeout=90)
    except subprocess.TimeoutExpired:
        return "error: StudyBuddy took longer than 90 seconds"
    if done.returncode != 0:
        return "error: StudyBuddy failed: " + done.stderr.strip()[-300:]
    return done.stdout.split("ANSWER:")[-1].strip()[:2000]
