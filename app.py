
import json
import sqlite3
import time
import uuid
from contextlib import closing
from pathlib import Path

import streamlit as st
import ollama

# --------------------------------
# 1. APPLICATION CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="My Local AI Chatbot",
    page_icon="🤖",
    layout="centered"
)

SYSTEM_PROMPT = """
You are a helpful AI assistant.
Answer questions clearly and accurately.
If you do not know an answer, say so.
Use simple language when explaining technical topics.
"""

CONVERSATIONS_DB = Path(__file__).with_name("conversations.db")


def new_conversation_messages():
    return [{"role": "system", "content": SYSTEM_PROMPT}]


def initialize_conversation_store():
    with closing(sqlite3.connect(CONVERSATIONS_DB)) as connection:
        with connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS conversations (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    messages TEXT NOT NULL,
                    updated_at REAL NOT NULL
                )
                """
            )


def load_conversations():
    with closing(sqlite3.connect(CONVERSATIONS_DB)) as connection:
        rows = connection.execute(
            """
            SELECT id, title, messages
            FROM conversations
            ORDER BY updated_at DESC
            """
        ).fetchall()

    return [
        {"id": chat_id, "title": title, "messages": json.loads(messages)}
        for chat_id, title, messages in rows
    ]


def save_conversation(chat_id, messages):
    first_user_message = next(
        (message["content"] for message in messages if message["role"] == "user"),
        None
    )
    title = first_user_message or "New chat"
    if len(title) > 48:
        title = f"{title[:45]}..."

    with closing(sqlite3.connect(CONVERSATIONS_DB)) as connection:
        with connection:
            connection.execute(
                """
                INSERT INTO conversations (id, title, messages, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    title = excluded.title,
                    messages = excluded.messages,
                    updated_at = excluded.updated_at
                """,
                (chat_id, title, json.dumps(messages), time.time())
            )


def start_new_chat():
    chat_id = uuid.uuid4().hex
    st.session_state.current_chat_id = chat_id
    st.session_state.chat_picker = chat_id
    st.session_state.messages = new_conversation_messages()


# --------------------------------
# 2. APPLICATION TITLE
# --------------------------------

st.title("🤖 My Local AI Assistant")

st.caption(
    "Powered by a locally running AI model using Ollama"
)

# --------------------------------
# 3. LOAD SAVED CONVERSATIONS
# --------------------------------

initialize_conversation_store()
conversations = load_conversations()
conversations_by_id = {chat["id"]: chat for chat in conversations}

if "current_chat_id" not in st.session_state:
    if conversations:
        st.session_state.current_chat_id = conversations[0]["id"]
        st.session_state.messages = conversations[0]["messages"]
    else:
        st.session_state.current_chat_id = uuid.uuid4().hex
        st.session_state.messages = new_conversation_messages()

chat_ids = [chat["id"] for chat in conversations]
if st.session_state.current_chat_id not in chat_ids:
    chat_ids.append(st.session_state.current_chat_id)

if (
    "chat_picker" not in st.session_state
    or st.session_state.chat_picker not in chat_ids
):
    st.session_state.chat_picker = st.session_state.current_chat_id

# --------------------------------
# SIDEBAR SETTINGS
# --------------------------------

with st.sidebar:

    st.header("Conversations")
    st.button("New chat", on_click=start_new_chat)

    selected_chat_id = st.selectbox(
        "Saved conversations",
        chat_ids,
        format_func=lambda chat_id: conversations_by_id.get(
            chat_id, {"title": "New chat"}
        )["title"],
        key="chat_picker"
    )

    if selected_chat_id != st.session_state.current_chat_id:
        st.session_state.current_chat_id = selected_chat_id
        st.session_state.messages = conversations_by_id[selected_chat_id]["messages"]

    st.divider()
    st.header("Settings")

    try:
        installed_models = ollama.list().models
        model_names = []

        for model in installed_models:
            name = getattr(model, "model", None) or getattr(model, "name", None)
            if name and name not in model_names:
                model_names.append(name)

    except Exception:
        model_names = []

    if not model_names:
        model_names = ["gemma3:1b"]

    if (
        "selected_model" not in st.session_state
        or st.session_state.selected_model not in model_names
    ):
        st.session_state.selected_model = model_names[0]

    MODEL_NAME = st.selectbox(
        "Model",
        model_names,
        key="selected_model"
    )

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=2.0,
        value=0.7,
        step=0.1,
        help="Lower values make responses more focused; higher values make them more varied."
    )

    st.caption(f"{len(model_names)} model(s) available")

    if st.button("Clear conversation"):
        st.session_state.messages = new_conversation_messages()
        save_conversation(
            st.session_state.current_chat_id,
            st.session_state.messages
        )
        st.rerun()

# --------------------------------
# 5. DISPLAY PREVIOUS MESSAGES
# --------------------------------

for message in st.session_state.messages:

    if message["role"] == "system":
        continue

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --------------------------------
# 6. ACCEPT USER INPUT
# --------------------------------

user_input = st.chat_input(
    "Ask me anything..."
)

# --------------------------------
# 7. CONNECT TO LOCAL AI MODEL
# --------------------------------

if user_input:

    # Save user message
    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input
        }
    )
    save_conversation(
        st.session_state.current_chat_id,
        st.session_state.messages
    )

    # Display user message
    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("AI is thinking..."):

            try:
                response = ollama.chat(
                    model=MODEL_NAME,
                    messages=st.session_state.messages,
                    options={"temperature": temperature}
                )

                ai_response = response.message.content

            except Exception as error:

                st.error(
                    f"Unable to connect to Ollama: {error}"
                )

                st.info(
                    "Make sure Ollama is running "
                    "and the selected model is downloaded."
                )

            else:
                st.markdown(ai_response)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": ai_response
                    }
                )
                save_conversation(
                    st.session_state.current_chat_id,
                    st.session_state.messages
                )

