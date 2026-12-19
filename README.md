# Local AI Chatbot

A local chat assistant built with Streamlit and Ollama. It runs models on your machine, lets you adjust response temperature, and saves conversations locally so you can return to them later.

## Features

- Select from the Ollama models installed on your machine.
- Adjust response temperature from 0.0 to 2.0.
- Start new conversations and reopen saved ones.
- Clear the current conversation.
- Store chat history in a local SQLite database.

## Requirements

- Python 3.10 or later
- [Ollama](https://ollama.com/download)
- A model downloaded through Ollama

## Setup

Create and activate a virtual environment, then install the Python dependencies:

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Install at least one Ollama model. For example:

```shell
ollama pull gemma3:1b
```

## Run

Make sure Ollama is running, then start the app from the project directory:

```shell
python -m streamlit run app.py
```

Streamlit prints a local URL in the terminal; open it in your browser.

## Using the app

- Choose an installed model in the sidebar.
- Set the temperature. Lower values generally produce more focused responses; higher values produce more varied responses.
- Use **New chat** to start a conversation and **Saved conversations** to reopen one.
- **Clear conversation** removes the messages from the currently open chat but keeps that chat in the saved list.

The app discovers installed models through Ollama. If it cannot retrieve the model list, it displays `gemma3:1b` as a fallback; the model still needs to be installed and Ollama needs to be running to generate responses.

## Conversation storage

Conversation history is stored in `conversations.db` next to `app.py`. The app creates this SQLite database automatically. Back it up to preserve your conversations, or remove it when you want to delete all saved chat history. The database is local to this project and contains your conversation text.

## Troubleshooting

- If the app cannot connect to Ollama, start Ollama and check its available models with `ollama list`.
- If a model is missing, download it with `ollama pull <model-name>`, then refresh the app.
- If Python cannot find a dependency, confirm that the project virtual environment is activated and rerun `python -m pip install -r requirements.txt`.
