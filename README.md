# Multi-Agent Customer Support System (CrewAI + Streamlit)

A sequential multi-agent customer support application built with **CrewAI** and **Streamlit**. When a user submits a customer support query, three specialized AI agents process the request in sequence—generating both a direct knowledge-based response and a real-time web-researched response, saving the session record to `answers.txt`, and displaying both answers side by side in the web interface.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Architecture & Agent Workflow](#architecture--agent-workflow)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation & Setup](#installation--setup)
- [Running the Application](#running-the-application)
- [How It Works Internally](#how-it-works-internally)
- [Security & Best Practices](#security--best-practices)

---

## Project Overview

Customer support questions often benefit from two complementary perspectives:
1. **Immediate foundational guidance** based on established general knowledge.
2. **Up-to-date, web-verified instructions** pulled from live search results.

This application orchestrates both approaches automatically using CrewAI's `Process.sequential` execution pipeline and presents the results through an interactive Streamlit dashboard.

---

## Architecture & Agent Workflow

```text
User Query (Streamlit UI)
        │
        ▼
┌───────────────────────────────┐
│ 1. Assistant                  │  ──► Answers directly from its own knowledge
└───────────────────────────────┘
        │
        ▼
┌───────────────────────────────┐
│ 2. Web Search Assistant       │  ──► Searches the web via SerperDevTool & answers
└───────────────────────────────┘
        │
        ▼
┌───────────────────────────────┐
│ 3. Entry Agent                │  ──► Writes Query + Answer 1 + Answer 2 to answers.txt
└───────────────────────────────┘      and returns both answers to the UI
```

### The Three Agents

| Order | Agent Name | Role & Responsibilities | Tools Assigned |
| :--- | :--- | :--- | :--- |
| **1** | **Assistant** | Answers the customer's query directly and clearly using only its built-in knowledge. | None |
| **2** | **Web Search Assistant** | Searches the web for current, accurate information and writes an answer grounded in search results. | `SerperDevTool` |
| **3** | **Entry Agent** | Receives the query and outputs from both earlier agents via task context, saves everything into `answers.txt`, and returns both answers clearly. | None (Context Consumer) |

---

## Project Structure

```text
buildathon-support-crew/
├── app.py              # Single-file Streamlit UI + CrewAI 3-agent sequential workflow
├── answers.txt         # Auto-generated output containing the latest query & both answers (git-ignored)
├── .gitignore          # Excludes venv, secrets (.env), cache files, and answers.txt
└── README.md           # Project documentation
```

---

## Prerequisites

- **Python 3.10 – 3.12** (recommended for prebuilt binary wheel support with CrewAI dependencies)
- **OpenAI API Key** — Obtain from [platform.openai.com](https://platform.openai.com)
- **Serper API Key** — Obtain from [serper.dev](https://serper.dev) for web search functionality

---

## Installation & Setup

### 1. Clone or Navigate to the Project Folder

```bash
git clone <your-github-repo-url>
cd buildathon-support-crew
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

- **Windows (Command Prompt):**
  ```cmd
  venv\Scripts\activate.bat
  ```
- **Windows (PowerShell):**
  ```powershell
  venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  source venv/bin/activate
  ```

### 4. Install Dependencies

```bash
pip install crewai crewai-tools streamlit
```

### 5. Configure Environment Variables

Set your API keys in your terminal session before launching the app (never hard-code API keys in `app.py`):

- **Windows (Command Prompt):**
  ```cmd
  set OPENAI_API_KEY=your-openai-key
  set SERPER_API_KEY=your-serper-key
  ```
- **Windows (PowerShell):**
  ```powershell
  $env:OPENAI_API_KEY="your-openai-key"
  $env:SERPER_API_KEY="your-serper-key"
  ```
- **macOS / Linux:**
  ```bash
  export OPENAI_API_KEY="your-openai-key"
  export SERPER_API_KEY="your-serper-key"
  ```

---

## Running the Application

1. Start the Streamlit server from inside the `buildathon-support-crew` directory:
   ```bash
   streamlit run app.py
   ```
2. Open your browser at `http://localhost:8501`.
3. Enter a customer support query (for example: *"How do I reset my password?"*) and click **Run Support Crew**.
4. Wait for the sequential agents to complete execution. Once finished:
   - **1. Assistant Answer** and **2. Web Search Assistant Answer** appear side by side in the UI.
   - `answers.txt` is created/updated in the project root with the query and both responses.
5. To stop the application, press `Ctrl + C` in the terminal and run `deactivate` to exit the virtual environment.

---

## How It Works Internally

- **Environment Validation (`validate_env_keys`):** Checks for `OPENAI_API_KEY` and `SERPER_API_KEY` at startup and displays a clear warning banner if either key is missing.
- **Sequential Crew Execution (`Process.sequential`):** Tasks run strictly in order (`direct_answer_task` $\rightarrow$ `web_search_task` $\rightarrow$ `save_and_return_task`).
- **Task Context Chaining:** `save_and_return_task` specifies `context=[direct_answer_task, web_search_task]`, allowing the **Entry Agent** to access both prior responses.
- **Deterministic File Persistence:** After `crew.kickoff()` completes, `app.py` writes the cleanly formatted query, Assistant answer, and Web Search answer to `answers.txt` using UTF-8 encoding and renders both columns in Streamlit.

---

## Security & Best Practices

- **No Hard-Coded Credentials:** All API keys are read strictly via `os.getenv(...)`.
- **Clean Git History:** `.gitignore` prevents accidental commits of `venv/`, `.env` files, Python cache artifacts, and generated `answers.txt` logs.