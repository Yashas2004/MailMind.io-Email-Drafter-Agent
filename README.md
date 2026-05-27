# MailMind / Email Drafter Agent

**MailMind** is an AI-powered email drafting assistant built with **Streamlit**, **LangChain**, and **LangGraph**. It provides a polished web UI for generating professional emails, refining drafts, and saving them locally.

## 🚀 Features

- Modern Streamlit-based UI with a professional dark theme
- Chat-style conversation flow for email drafting
- AI agent powered by OpenAI via LangChain and LangGraph
- Tool-based email generation workflow:
  - recipient selection
  - subject creation
  - content generation
  - draft preview
  - save draft to file
  - clear draft state
- Local draft saving in `drafts/`
- Configurable via `.env`
- CLI fallback mode for backward compatibility

## 📁 Project Structure

- `app.py` — main Streamlit web app and UI logic
- `agent.py` — LangGraph agent orchestration and prompt workflow
- `tools.py` — LangChain tools for draft management
- `config.py` — configuration loading, validation, and logging setup
- `utils.py` — utility helpers for files and timestamps
- `Drafter.py` — CLI fallback interface
- `requirements.txt` — Python dependencies
- `drafts/` — saved draft output files
- `logs/` — application logs

## ✅ Prerequisites

- Python 3.10 or later
- OpenAI API key
- Recommended: virtual environment

## ⚙️ Setup Instructions

1. Clone or download the repository.
2. Create and activate a Python virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\activate
```

3. Install dependencies:

```powershell
pip install -r requirements.txt
```

4. Create a `.env` file in the project root with at least:

```env
OPENAI_API_KEY=your_openai_api_key_here
MODEL_NAME=gpt-4o
LOG_LEVEL=INFO
LOG_FILE=logs/email_drafter.log
OUTPUT_DIR=drafts
```

5. Create the `drafts/` and `logs/` directories if they do not already exist.

## ▶️ Run the Web App

Start the Streamlit app:

```powershell
python -m streamlit run app.py
```

Then open the displayed URL, usually:

```text
http://localhost:8501
```

## 🧪 CLI Mode

If you prefer a terminal-based fallback, run:

```powershell
python Drafter.py
```

It provides a simple chat-style CLI interface but the Streamlit app is recommended for the best experience.

## 📝 How It Works

1. **User submits a request** in the Streamlit UI.
2. **`agent.py`** builds the current prompt and runs the LangGraph workflow.
3. **`tools.py`** contains helper tools for:
   - `set_recipient()`
   - `set_subject()`
   - `update_content()`
   - `get_current_draft()`
   - `save_draft()`
   - `clear_draft()`
4. The UI shows the draft preview and allows saving or clearing the draft.

## 📌 Notes

- Drafts are saved into the configured `OUTPUT_DIR`, default is `drafts/`.
- Logs are written to `logs/email_drafter.log` by default.
- If port `8501` is already in use, stop the existing Streamlit process or run on another port:

```powershell
python -m streamlit run app.py --server.port 8502
```

## 🔧 Configuration

The following values can be customized through `.env`:

- `OPENAI_API_KEY` — required
- `MODEL_NAME` — default: `gpt-4o`
- `LOG_LEVEL` — default: `INFO`
- `LOG_FILE` — default: `logs/email_drafter.log`
- `OUTPUT_DIR` — default: `drafts`

## 💡 Recommendations

- Keep your OpenAI API key secure.
- Use the Streamlit UI for the full experience.
- Review generated drafts before sending.
- Use the `drafts/` folder to archive generated emails.

## 🧾 Dependencies

Key packages used in this project:

- `streamlit==1.31.1`
- `langchain==0.1.14`
- `langchain-core>=0.1.46`
- `langchain-openai==0.1.6`
- `langgraph==0.0.37`
- `python-dotenv==1.0.0`
- `openai>=1.24.0,<2.0.0`
- `requests==2.31.0`

## 📂 Ignored Files

The repository ignores:

- `venv/`
- `logs/`
- `drafts/`
- `.vscode/`
- `.streamlit/`
- temporary Python files and caches
- `.env` files

## 🙌 Final Notes

This project is designed to be a complete AI-assisted email drafting tool with a refined Streamlit interface and a clean separation between UI, agent logic, and tool logic. For best results, keep your `.env` configuration up to date and run the app via Streamlit.
