# """Minimal chat-only Streamlit application for authenticated FMM users."""

# from __future__ import annotations

# import sys
# from pathlib import Path
# from typing import Any

# import streamlit as st

# REPO_ROOT = Path(__file__).resolve().parents[1]
# if str(REPO_ROOT) not in sys.path:
#     sys.path.insert(0, str(REPO_ROOT))

# from frontend.api_client import ApiError, FmmApiClient  # noqa: E402
# from frontend.ui import api_base_url, get_client  # noqa: E402
# from frontend.voice import (  # noqa: E402
#     audio_fingerprint,
#     merge_transcript,
#     transcribe_recording,
# )


# def _render_theme_control(*, sidebar: bool) -> str:
#     radio = st.sidebar.radio if sidebar else st.radio
#     return radio(
#         "Appearance",
#         ["Light", "Night"],
#         horizontal=not sidebar,
#         key="user_theme",
#         label_visibility="visible",
#     )


# def _apply_theme(theme: str) -> None:
#     if theme == "Night":
#         color_scheme = "only dark"
#         colors = {
#             "background": "#0b1220",
#             "panel": "#111c2f",
#             "text": "#e5eaf2",
#             "muted": "#a7b3c5",
#             "border": "#2b3a50",
#             "input": "#0f1a2c",
#             "input_text": "#f1f5f9",
#             "assistant": "#111c2f",
#             "user": "#172a46",
#             "accent": "#60a5fa",
#             "accent_text": "#08111f",
#             "button": "#172338",
#             "button_text": "#e5eaf2",
#         }
#     else:
#         color_scheme = "only light"
#         colors = {
#             "background": "#ffffff",
#             "panel": "#f8fafc",
#             "text": "#1f2937",
#             "muted": "#526071",
#             "border": "#d5dbe3",
#             "input": "#ffffff",
#             "input_text": "#111827",
#             "assistant": "#f8fafc",
#             "user": "#eef5ff",
#             "accent": "#155eef",
#             "accent_text": "#ffffff",
#             "button": "#ffffff",
#             "button_text": "#1f2937",
#         }

#     st.markdown(
#         f"""
#         <style>
#         :root,
#         html,
#         body,
#         #root,
#         .stApp,
#         [data-testid="stAppViewContainer"],
#         [data-testid="stMain"],
#         header[data-testid="stHeader"] {{
#             color-scheme: {color_scheme} !important;
#             background-color: {colors["background"]} !important;
#             color: {colors["text"]} !important;
#         }}
#         .stApp [data-testid="stMarkdownContainer"],
#         .stApp [data-testid="stMarkdownContainer"] *,
#         .stApp [data-testid="stMarkdownContainer"] p,
#         .stApp [data-testid="stMarkdownContainer"] li,
#         .stApp h1, .stApp h2, .stApp h3, .stApp h4,
#         .stApp label,
#         .stApp [data-testid="stWidgetLabel"],
#         .stApp [data-testid="stWidgetLabel"] * {{
#             color: {colors["text"]} !important;
#             -webkit-text-fill-color: {colors["text"]} !important;
#         }}
#         .stApp [data-testid="stCaptionContainer"],
#         .stApp [data-testid="stCaptionContainer"] *,
#         .stApp [data-testid="stCaptionContainer"] p {{
#             color: {colors["muted"]} !important;
#             -webkit-text-fill-color: {colors["muted"]} !important;
#         }}
#         [data-testid="stSidebar"] {{
#             background-color: {colors["panel"]} !important;
#             border-right: 1px solid {colors["border"]};
#         }}
#         [data-baseweb="radio"],
#         [data-baseweb="radio"] *,
#         [role="radiogroup"],
#         [role="radiogroup"] label,
#         [role="radiogroup"] label * {{
#             color: {colors["text"]} !important;
#             -webkit-text-fill-color: {colors["text"]} !important;
#         }}
#         [data-testid="stChatMessage"] {{
#             background-color: {colors["assistant"]} !important;
#             border: 1px solid {colors["border"]};
#             border-radius: 0.75rem;
#         }}
#         [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {{
#             background-color: {colors["user"]} !important;
#         }}
#         .stApp input, .stApp textarea {{
#             color: {colors["input_text"]} !important;
#             -webkit-text-fill-color: {colors["input_text"]} !important;
#             background-color: {colors["input"]} !important;
#             border-color: {colors["border"]} !important;
#         }}
#         .stApp input::placeholder, .stApp textarea::placeholder {{
#             color: {colors["muted"]} !important;
#             -webkit-text-fill-color: {colors["muted"]} !important;
#             opacity: 1;
#         }}
#         .stApp [data-testid="stAudioInput"] {{
#             max-width: 100%;
#             box-sizing: border-box;
#             color-scheme: {color_scheme} !important;
#             background-color: {colors["panel"]} !important;
#             border: 1px solid {colors["border"]} !important;
#             border-radius: 0.65rem;
#             padding: 0.5rem;
#         }}
#         .stApp [data-testid="stAudioInput"] *,
#         .stApp [data-testid="stAudioInput"] label,
#         .stApp [data-testid="stAudioInput"] p {{
#             max-width: 100%;
#             box-sizing: border-box;
#             color: {colors["text"]} !important;
#         }}
#         .stApp [data-testid="stButton"] button {{
#             color: {colors["button_text"]} !important;
#             -webkit-text-fill-color: {colors["button_text"]} !important;
#             background-color: {colors["button"]} !important;
#             border-color: {colors["border"]} !important;
#         }}
#         .stApp [data-testid="stButton"] button *,
#         .stApp [data-testid="stFormSubmitButton"] button:not([kind="primaryFormSubmit"]) *,
#         .stApp [data-testid="stFormSubmitButton"] button:not([kind="primaryFormSubmit"]) {{
#             color: {colors["button_text"]} !important;
#             -webkit-text-fill-color: {colors["button_text"]} !important;
#         }}
#         .stApp button[kind="primaryFormSubmit"],
#         .stApp button[kind="primaryFormSubmit"] p,
#         .stApp button[kind="primaryFormSubmit"] span {{
#             color: {colors["accent_text"]} !important;
#             -webkit-text-fill-color: {colors["accent_text"]} !important;
#         }}
#         .stApp button[kind="primaryFormSubmit"] {{
#             background-color: {colors["accent"]} !important;
#             border-color: {colors["accent"]} !important;
#         }}
#         .stApp [data-testid="stExpander"] {{
#             background-color: {colors["panel"]} !important;
#             border-color: {colors["border"]} !important;
#         }}
#         .stApp [data-testid="stExpander"] summary,
#         .stApp [data-testid="stExpander"] summary *,
#         .stApp [data-testid="stExpander"] [data-testid="stMarkdownContainer"] * {{
#             color: {colors["text"]} !important;
#             -webkit-text-fill-color: {colors["text"]} !important;
#         }}
#         .block-container {{
#             max-width: 980px;
#             padding-top: 2rem;
#             padding-bottom: 3rem;
#         }}
#         </style>
#         """,
#         unsafe_allow_html=True,
#     )


# def _render_login() -> None:
#     _, login_column, _ = st.columns([1, 1.15, 1])
#     with login_column:
#         st.title("FMM Assistant")
#         st.write("Sign in to ask questions and view your conversations.")

#         with st.form("user_login_form"):
#             username = st.text_input("Username", autocomplete="username")
#             password = st.text_input(
#                 "Password",
#                 type="password",
#                 autocomplete="current-password",
#             )
#             submitted = st.form_submit_button(
#                 "Sign in",
#                 use_container_width=True,
#                 type="primary",
#             )

#     if submitted:
#         if not username.strip() or not password:
#             st.error("Enter your username and password.")
#         else:
#             client = FmmApiClient(api_base_url())
#             try:
#                 result = client.login(username.strip(), password)
#             except ApiError as exc:
#                 st.error(f"Sign-in failed: {exc}")
#             else:
#                 token = result.get("access_token")
#                 if not token:
#                     st.error("Sign-in succeeded but the API returned no access token.")
#                 else:
#                     st.session_state["token"] = token
#                     st.session_state["user"] = result.get("user")
#                     st.rerun()


# def _current_user() -> dict[str, Any]:
#     token = st.session_state.get("token")
#     if not token:
#         _render_login()
#         st.stop()

#     user = st.session_state.get("user")
#     if not user:
#         try:
#             user = get_client().me()
#         except ApiError as exc:
#             st.session_state.pop("token", None)
#             st.session_state.pop("user", None)
#             st.error(f"Your session is no longer valid: {exc}")
#             _render_login()
#             st.stop()
#         st.session_state["user"] = user
#     return user


# def _sign_out() -> None:
#     for key in (
#         "token",
#         "user",
#         "user_chat_session_id",
#         "user_chat_prompt",
#         "user_voice_transcript",
#         "user_voice_applied",
#         "user_voice_fingerprint",
#     ):
#         st.session_state.pop(key, None)
#     st.rerun()


# def _render_citations(citations: list[dict[str, Any]]) -> None:
#     if not citations:
#         return

#     with st.expander(f"Sources ({len(citations)})"):
#         for citation in citations:
#             marker = citation.get("marker") or f"S{citation.get('index', '')}"
#             title = citation.get("title") or citation.get("filename") or "FMM document"
#             page_start = citation.get("page_start")
#             page_end = citation.get("page_end")
#             page = (
#                 f"Page {page_start}"
#                 if page_start == page_end or page_end is None
#                 else f"Pages {page_start}-{page_end}"
#             )
#             heading = citation.get("heading") or citation.get("section_number")
#             detail = " · ".join(str(item) for item in (page, heading) if item)
#             st.markdown(f"**[{marker}] {title}**")
#             if detail:
#                 st.caption(detail)
#             excerpt = citation.get("excerpt")
#             if excerpt:
#                 st.write(str(excerpt))
#             st.divider()


# def _render_message(message: dict[str, Any]) -> None:
#     role = "assistant" if message.get("role") == "assistant" else "user"
#     with st.chat_message(role):
#         st.markdown(str(message.get("content") or ""))
#         citations = message.get("citations") or []
#         if role == "assistant" and isinstance(citations, list):
#             _render_citations(citations)


# def _load_sessions(client: Any) -> list[dict[str, Any]] | None:
#     try:
#         items = client.chat_sessions(limit=100).get("items", [])
#     except ApiError as exc:
#         st.sidebar.error(f"Could not load conversations: {exc}")
#         return None
#     return items if isinstance(items, list) else []


# def _load_messages(client: Any, session_id: str) -> list[dict[str, Any]] | None:
#     try:
#         detail = client.chat_session(session_id)
#     except ApiError as exc:
#         st.error(f"Could not open this conversation: {exc}")
#         if exc.status_code == 404:
#             st.session_state["user_chat_session_id"] = None
#         return None
#     messages = detail.get("messages", [])
#     return messages if isinstance(messages, list) else []


# def _render_sidebar(user: dict[str, Any], client: Any) -> None:
#     with st.sidebar:
#         st.title("FMM Assistant")
#         st.caption(f"Signed in as {user.get('full_name') or user.get('username')}")
#         if st.button("New conversation", use_container_width=True, type="primary"):
#             st.session_state["user_chat_session_id"] = None
#             st.session_state["user_chat_prompt"] = ""
#             st.rerun()

#         st.divider()
#         st.subheader("Your conversations")
#         sessions = _load_sessions(client)
#         current_id = st.session_state.get("user_chat_session_id")
#         known_ids = {str(item.get("id")) for item in sessions or []}
#         if sessions is not None and current_id and str(current_id) not in known_ids:
#             st.session_state["user_chat_session_id"] = None
#             current_id = None

#         if sessions == []:
#             st.caption("Your saved conversations will appear here.")
#         for item in sessions or []:
#             session_id = str(item.get("id"))
#             title = str(item.get("title") or "New conversation").strip()
#             if len(title) > 40:
#                 title = title[:37].rstrip() + "..."
#             if st.button(
#                 f"{'● ' if session_id == str(current_id) else ''}{title}",
#                 key=f"user_session_{session_id}",
#                 use_container_width=True,
#                 type="secondary",
#                 help=str(item.get("title") or "Open conversation"),
#             ):
#                 st.session_state["user_chat_session_id"] = session_id
#                 st.rerun()

#         st.divider()
#         if st.button("Sign out", use_container_width=True):
#             _sign_out()


# def _render_composer(client: Any, session_id: str | None) -> None:
#     try:
#         voice = client.voice_capability()
#     except ApiError as exc:
#         voice = {}
#         st.warning(f"Could not check microphone availability: {exc}")

#     voice_available = bool(voice.get("available"))
#     if voice_available:
#         st.caption(f"Microphone available · {voice.get('model') or 'local transcription'}")
#     else:
#         st.caption("Microphone dictation is unavailable. You can still type your question.")

#     recording = st.audio_input(
#         "Speak your question",
#         key="user_chat_mic",
#         disabled=not voice_available,
#         help="Record a question. Review its transcription in the box below before sending.",
#     )
#     if recording is not None and voice_available:
#         audio_bytes = recording.getvalue()
#         fingerprint = audio_fingerprint(audio_bytes)
#         if fingerprint != st.session_state.get("user_voice_fingerprint"):
#             try:
#                 with st.spinner("Transcribing your question..."):
#                     transcript = transcribe_recording(client, audio_bytes)
#             except ApiError as exc:
#                 st.session_state["user_voice_fingerprint"] = fingerprint
#                 st.error(f"Could not transcribe the recording: {exc}")
#             else:
#                 st.session_state["user_voice_fingerprint"] = fingerprint
#                 if transcript:
#                     st.session_state["user_voice_transcript"] = transcript
#                     st.rerun()
#                 else:
#                     st.warning("No speech was detected. Try again or type your question.")

#     pending = st.session_state.pop("user_voice_transcript", None)
#     if pending:
#         previous = str(st.session_state.get("user_chat_prompt", "") or "")
#         updated = merge_transcript(
#             previous,
#             str(pending),
#             st.session_state.get("user_voice_applied"),
#         )
#         st.session_state["user_chat_prompt"] = updated
#         st.session_state["user_voice_applied"] = updated

#     if st.session_state.pop("clear_user_chat_prompt", False):
#         st.session_state["user_chat_prompt"] = ""

#     with st.form("user_chat_form", clear_on_submit=False):
#         prompt = st.text_area(
#             "Your question",
#             key="user_chat_prompt",
#             height=90,
#             max_chars=4000,
#             placeholder="Ask about an FMM procedure, rule or field...",
#         )
#         submitted = st.form_submit_button("Send", type="primary")

#     if submitted:
#         if not prompt.strip():
#             st.warning("Type or dictate a question before sending.")
#             return
#         try:
#             with st.spinner("Searching approved sources..."):
#                 response = client.chat(
#                     prompt.strip(),
#                     session_id=session_id,
#                 )
#         except ApiError as exc:
#             st.error(f"Your question could not be answered: {exc}")
#         else:
#             st.session_state["user_chat_session_id"] = response.get("session_id")
#             st.session_state["clear_user_chat_prompt"] = True
#             st.rerun()


# st.set_page_config(page_title="FMM Assistant", page_icon="F", layout="wide")

# if not st.session_state.get("token"):
#     theme = _render_theme_control(sidebar=False)
#     _apply_theme(theme)
#     _render_login()
#     st.stop()

# user = _current_user()
# client = get_client()
# with st.sidebar:
#     theme = _render_theme_control(sidebar=True)
# _apply_theme(theme)
# _render_sidebar(user, client)

# st.title("Ask the FMM Assistant")
# st.caption("Answers are based on approved FMM documents and include source references.")

# session_id = st.session_state.get("user_chat_session_id")
# messages: list[dict[str, Any]] | None = []
# if session_id:
#     messages = _load_messages(client, str(session_id))

# if messages is not None and not messages:
#     st.info(
#         "Ask about an FMM procedure, operating rule, warning, or field. "
#         "For safety-critical work, verify the answer against its cited source."
#     )
# elif messages:
#     for message in messages:
#         _render_message(message)

# st.divider()
# _render_composer(client, str(session_id) if session_id else None)
"""Minimal chat-only Streamlit application for authenticated FMM users."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import streamlit as st

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from frontend.api_client import ApiError, FmmApiClient  # noqa: E402
from frontend.ui import api_base_url, get_client  # noqa: E402
from frontend.voice import (  # noqa: E402
    audio_fingerprint,
    merge_transcript,
    transcribe_recording,
)


def _render_theme_control(*, sidebar: bool) -> str:
    radio = st.sidebar.radio if sidebar else st.radio
    return radio(
        "Appearance",
        ["Light", "Night"],
        horizontal=not sidebar,
        key="user_theme",
        label_visibility="visible",
    )


def _apply_theme(theme: str) -> None:
    """Apply a soft neumorphic theme with separate light and dark palettes."""
    if theme == "Night":
        color_scheme = "dark"
        colors = {
            "background": "#171b24",
            "surface": "#202633",
            "surface_alt": "#1b222e",
            "text": "#edf2fa",
            "muted": "#a4afc1",
            "border": "#303b4d",
            "input_text": "#f3f6fc",
            "accent": "#8bb8ff",
            "accent_hover": "#a4c7ff",
            "accent_text": "#142033",
            "user": "#26364d",
            "shadow_dark": "rgba(5, 8, 14, .62)",
            "shadow_light": "rgba(67, 82, 106, .20)",
            "focus": "rgba(139, 184, 255, .38)",
        }
    else:
        color_scheme = "light"
        colors = {
            "background": "#e9eef5",
            "surface": "#e9eef5",
            "surface_alt": "#f0f4f9",
            "text": "#263449",
            "muted": "#68778c",
            "border": "#d7e0eb",
            "input_text": "#263449",
            "accent": "#386fd4",
            "accent_hover": "#285fc4",
            "accent_text": "#ffffff",
            "user": "#dce8f8",
            "shadow_dark": "rgba(163, 176, 195, .72)",
            "shadow_light": "rgba(255, 255, 255, .92)",
            "focus": "rgba(56, 111, 212, .22)",
        }

    st.markdown(
        f"""
        <style>
        [data-testid="stHeader"] {{
            display: none !important;
        }}

        :root {{
            color-scheme: {color_scheme};
            --bg: {colors["background"]};
            --surface: {colors["surface"]};
            --surface-alt: {colors["surface_alt"]};
            --text: {colors["text"]};
            --muted: {colors["muted"]};
            --border: {colors["border"]};
            --input-text: {colors["input_text"]};
            --accent: {colors["accent"]};
            --accent-hover: {colors["accent_hover"]};
            --accent-text: {colors["accent_text"]};
            --user: {colors["user"]};
            --shadow-dark: {colors["shadow_dark"]};
            --shadow-light: {colors["shadow_light"]};
            --focus: {colors["focus"]};
            --neo-raised: 7px 7px 16px var(--shadow-dark),
                          -7px -7px 16px var(--shadow-light);
            --neo-raised-small: 4px 4px 10px var(--shadow-dark),
                                -4px -4px 10px var(--shadow-light);
            --neo-inset: inset 4px 4px 9px var(--shadow-dark),
                         inset -4px -4px 9px var(--shadow-light);
        }}

        html, body, .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stHeader"] {{
            color-scheme: {color_scheme} !important;
            background: var(--bg) !important;
            color: var(--text) !important;
        }}

        .stApp {{
            background: var(--bg) !important;
        }}

        .block-container {{
            max-width: 1080px;
            padding-top: 2.1rem;
            padding-bottom: 3.5rem;
        }}

        .stApp [data-testid="stMarkdownContainer"],
        .stApp [data-testid="stMarkdownContainer"] *,
        .stApp h1, .stApp h2, .stApp h3, .stApp h4,
        .stApp label, .stApp [data-testid="stWidgetLabel"],
        .stApp [data-testid="stWidgetLabel"] * {{
            color: var(--text) !important;
            -webkit-text-fill-color: var(--text) !important;
        }}

        .stApp p, .stApp li {{
            line-height: 1.65;
        }}

        .stApp [data-testid="stCaptionContainer"],
        .stApp [data-testid="stCaptionContainer"] *,
        .stApp small {{
            color: var(--muted) !important;
            -webkit-text-fill-color: var(--muted) !important;
        }}

        /* Sidebar: softly raised from the page rather than a flat panel. */
        [data-testid="stSidebar"] {{
            background: var(--bg) !important;
            border-right: 1px solid var(--border);
            box-shadow: 5px 0 18px var(--shadow-dark);
        }}
        [data-testid="stSidebar"] > div:first-child {{
            background: var(--bg) !important;
        }}
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
            padding-left: 2px;
        }}

        /* Neumorphic conversation surfaces. */
        [data-testid="stChatMessage"] {{
            background: var(--surface) !important;
            border: 1px solid color-mix(in srgb, var(--border) 72%, transparent) !important;
            border-radius: 20px !important;
            padding: 1rem 1.15rem !important;
            margin: .8rem 0 !important;
            box-shadow: var(--neo-raised-small) !important;
        }}
        [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {{
            background: var(--user) !important;
        }}

        /* Text inputs sit slightly recessed into the page. */
        .stApp input, .stApp textarea,
        .stApp [data-baseweb="select"] > div {{
            color: var(--input-text) !important;
            -webkit-text-fill-color: var(--input-text) !important;
            background: var(--surface) !important;
            border: 1px solid var(--border) !important;
            border-radius: 14px !important;
            box-shadow: var(--neo-inset) !important;
            transition: box-shadow .18s ease, border-color .18s ease;
        }}
        .stApp input:focus, .stApp textarea:focus,
        .stApp [data-baseweb="select"] > div:focus-within {{
            border-color: var(--accent) !important;
            box-shadow: var(--neo-inset), 0 0 0 3px var(--focus) !important;
            outline: none !important;
        }}
        .stApp input::placeholder, .stApp textarea::placeholder {{
            color: var(--muted) !important;
            -webkit-text-fill-color: var(--muted) !important;
            opacity: .9;
        }}

        /* Audio recorder follows the active theme. */
        .stApp [data-testid="stAudioInput"] {{
            max-width: 100%;
            box-sizing: border-box;
            color-scheme: {color_scheme} !important;
            color: var(--text) !important;
            background: var(--surface) !important;
            border: 1px solid var(--border) !important;
            border-radius: 18px !important;
            padding: .85rem 1rem !important;
            box-shadow: var(--neo-raised-small) !important;
            overflow: hidden;
        }}
        .stApp [data-testid="stAudioInput"] *,
        .stApp [data-testid="stAudioInput"] label,
        .stApp [data-testid="stAudioInput"] p {{
            max-width: 100%;
            box-sizing: border-box;
            color: var(--text) !important;
            -webkit-text-fill-color: var(--text) !important;
        }}
        /* Recorder controls and icons: explicitly override browser/OS defaults. */
        .stApp [data-testid="stAudioInput"] button,
        .stApp [data-testid="stAudioInput"] [role="button"] {{
            color: var(--text) !important;
            -webkit-text-fill-color: var(--text) !important;
            color-scheme: {color_scheme} !important;
            background: var(--surface-alt) !important;
            border: 1px solid var(--border) !important;
            border-radius: 12px !important;
            box-shadow: var(--neo-raised-small) !important;
        }}
        .stApp [data-testid="stAudioInput"] button:hover,
        .stApp [data-testid="stAudioInput"] [role="button"]:hover {{
            border-color: var(--accent) !important;
            background: var(--user) !important;
        }}
        .stApp [data-testid="stAudioInput"] svg {{
            color: var(--accent) !important;
            fill: none !important;
            stroke: var(--accent) !important;
        }}
        .stApp [data-testid="stAudioInput"] audio {{
            width: 100%;
            max-width: 100%;
            color-scheme: {color_scheme} !important;
            filter: none !important;
        }}
        .stApp [data-testid="stAudioInput"] [data-testid] {{
            color-scheme: {color_scheme} !important;
        }}

        /* Raised buttons with a clear primary action. */
        .stApp [data-testid="stButton"] button,
        .stApp [data-testid="stFormSubmitButton"] button {{
            color: var(--text) !important;
            -webkit-text-fill-color: var(--text) !important;
            background: var(--surface) !important;
            border: 1px solid var(--border) !important;
            border-radius: 13px !important;
            min-height: 2.65rem;
            box-shadow: var(--neo-raised-small) !important;
            transition: transform .16s ease, box-shadow .16s ease,
                        background .16s ease, border-color .16s ease;
        }}
        .stApp [data-testid="stButton"] button:hover,
        .stApp [data-testid="stFormSubmitButton"] button:hover {{
            border-color: var(--accent) !important;
            transform: translateY(-1px);
        }}
        .stApp [data-testid="stButton"] button:active,
        .stApp [data-testid="stFormSubmitButton"] button:active {{
            transform: translateY(1px);
            box-shadow: var(--neo-inset) !important;
        }}
        .stApp button[kind="primary"],
        .stApp button[kind="primaryFormSubmit"] {{
            color: var(--accent-text) !important;
            -webkit-text-fill-color: var(--accent-text) !important;
            background: var(--accent) !important;
            border: 1px solid var(--accent) !important;
            box-shadow: 3px 3px 9px var(--shadow-dark),
                        -3px -3px 9px var(--shadow-light) !important;
            font-weight: 650 !important;
        }}
        .stApp button[kind="primary"]:hover,
        .stApp button[kind="primaryFormSubmit"]:hover {{
            background: var(--accent-hover) !important;
            border-color: var(--accent-hover) !important;
        }}
        .stApp button[kind="primary"] *,
        .stApp button[kind="primaryFormSubmit"] * {{
            color: var(--accent-text) !important;
            -webkit-text-fill-color: var(--accent-text) !important;
        }}

        /* Appearance selector: make Streamlit's native radio widget theme-independent. */
        .stApp [data-testid="stRadio"] {{
            background: var(--surface) !important;
            border: 1px solid var(--border) !important;
            border-radius: 16px !important;
            padding: .75rem .9rem !important;
            box-shadow: var(--neo-raised-small) !important;
        }}
        .stApp [data-testid="stRadio"] > label {{
            color: var(--muted) !important;
            -webkit-text-fill-color: var(--muted) !important;
            font-size: .82rem !important;
            font-weight: 650 !important;
            letter-spacing: .02em;
            margin-bottom: .35rem !important;
        }}
        .stApp [data-testid="stRadio"] [role="radiogroup"] {{
            gap: .55rem !important;
        }}
        .stApp [data-testid="stRadio"] [role="radiogroup"] label {{
            color: var(--text) !important;
            -webkit-text-fill-color: var(--text) !important;
            background: var(--surface-alt) !important;
            border: 1px solid var(--border) !important;
            border-radius: 11px !important;
            padding: .42rem .7rem !important;
            margin: 0 !important;
            box-shadow: 2px 2px 5px var(--shadow-dark),
                        -2px -2px 5px var(--shadow-light) !important;
        }}
        .stApp [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {{
            background: var(--user) !important;
            border-color: var(--accent) !important;
        }}
        .stApp [data-testid="stRadio"] [data-baseweb="radio"] {{
            background: transparent !important;
        }}
        .stApp [data-testid="stRadio"] [data-baseweb="radio"] > div:first-child {{
            width: 17px !important;
            height: 17px !important;
            min-width: 17px !important;
            border: 2px solid var(--muted) !important;
            background: var(--surface) !important;
            box-shadow: inset 1px 1px 2px var(--shadow-dark) !important;
        }}
        .stApp [data-testid="stRadio"] [data-baseweb="radio"] > div:first-child > div {{
            background: var(--accent) !important;
        }}
        .stApp [data-testid="stRadio"] *,
        .stApp [data-baseweb="radio"] *,
        .stApp [role="radiogroup"] label * {{
            color: var(--text) !important;
            -webkit-text-fill-color: var(--text) !important;
        }}

        /* Expanders and source citations. */
        .stApp [data-testid="stExpander"] {{
            background: var(--surface) !important;
            border: 1px solid var(--border) !important;
            border-radius: 15px !important;
            box-shadow: var(--neo-raised-small) !important;
            overflow: hidden;
        }}
        .stApp [data-testid="stExpander"] summary,
        .stApp [data-testid="stExpander"] summary *,
        .stApp [data-testid="stExpander"] [data-testid="stMarkdownContainer"] * {{
            color: var(--text) !important;
            -webkit-text-fill-color: var(--text) !important;
        }}

        .stApp [data-testid="stAlert"] {{
            border-radius: 14px !important;
            box-shadow: var(--neo-raised-small);
        }}

        hr {{
            border-color: var(--border) !important;
            opacity: .75;
        }}

        /* Keep transitions subtle and respect accessibility preferences. */
        @media (prefers-reduced-motion: reduce) {{
            *, *::before, *::after {{
                transition-duration: .01ms !important;
                animation-duration: .01ms !important;
                scroll-behavior: auto !important;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

def _render_login() -> None:
    _, login_column, _ = st.columns([1, 1.15, 1])
    with login_column:
        st.title("FMM Assistant")
        st.write("Sign in to ask questions and view your conversations.")

        with st.form("user_login_form"):
            username = st.text_input("Username", autocomplete="username")
            password = st.text_input(
                "Password",
                type="password",
                autocomplete="current-password",
            )
            submitted = st.form_submit_button(
                "Sign in",
                use_container_width=True,
                type="primary",
            )

    if submitted:
        if not username.strip() or not password:
            st.error("Enter your username and password.")
        else:
            client = FmmApiClient(api_base_url())
            try:
                result = client.login(username.strip(), password)
            except ApiError as exc:
                st.error(f"Sign-in failed: {exc}")
            else:
                token = result.get("access_token")
                if not token:
                    st.error("Sign-in succeeded but the API returned no access token.")
                else:
                    st.session_state["token"] = token
                    st.session_state["user"] = result.get("user")
                    st.rerun()


def _current_user() -> dict[str, Any]:
    token = st.session_state.get("token")
    if not token:
        _render_login()
        st.stop()

    user = st.session_state.get("user")
    if not user:
        try:
            user = get_client().me()
        except ApiError as exc:
            st.session_state.pop("token", None)
            st.session_state.pop("user", None)
            st.error(f"Your session is no longer valid: {exc}")
            _render_login()
            st.stop()
        st.session_state["user"] = user
    return user


def _sign_out() -> None:
    for key in (
        "token",
        "user",
        "user_chat_session_id",
        "user_chat_prompt",
        "user_voice_transcript",
        "user_voice_applied",
        "user_voice_fingerprint",
    ):
        st.session_state.pop(key, None)
    st.rerun()


def _render_citations(citations: list[dict[str, Any]]) -> None:
    if not citations:
        return

    with st.expander(f"Sources ({len(citations)})"):
        for citation in citations:
            marker = citation.get("marker") or f"S{citation.get('index', '')}"
            title = citation.get("title") or citation.get("filename") or "FMM document"
            page_start = citation.get("page_start")
            page_end = citation.get("page_end")
            page = (
                f"Page {page_start}"
                if page_start == page_end or page_end is None
                else f"Pages {page_start}-{page_end}"
            )
            heading = citation.get("heading") or citation.get("section_number")
            detail = " · ".join(str(item) for item in (page, heading) if item)
            st.markdown(f"**[{marker}] {title}**")
            if detail:
                st.caption(detail)
            excerpt = citation.get("excerpt")
            if excerpt:
                st.write(str(excerpt))
            st.divider()


def _render_message(message: dict[str, Any]) -> None:
    role = "assistant" if message.get("role") == "assistant" else "user"
    with st.chat_message(role):
        st.markdown(str(message.get("content") or ""))
        citations = message.get("citations") or []
        if role == "assistant" and isinstance(citations, list):
            _render_citations(citations)


def _load_sessions(client: Any) -> list[dict[str, Any]] | None:
    try:
        items = client.chat_sessions(limit=100).get("items", [])
    except ApiError as exc:
        st.sidebar.error(f"Could not load conversations: {exc}")
        return None
    return items if isinstance(items, list) else []


def _load_messages(client: Any, session_id: str) -> list[dict[str, Any]] | None:
    try:
        detail = client.chat_session(session_id)
    except ApiError as exc:
        st.error(f"Could not open this conversation: {exc}")
        if exc.status_code == 404:
            st.session_state["user_chat_session_id"] = None
        return None
    messages = detail.get("messages", [])
    return messages if isinstance(messages, list) else []


def _render_sidebar(user: dict[str, Any], client: Any) -> None:
    with st.sidebar:
        st.title("FMM Assistant")
        st.caption(f"Signed in as {user.get('full_name') or user.get('username')}")
        if st.button("New conversation", use_container_width=True, type="primary"):
            st.session_state["user_chat_session_id"] = None
            st.session_state["user_chat_prompt"] = ""
            st.rerun()

        st.divider()
        st.subheader("Your conversations")
        sessions = _load_sessions(client)
        current_id = st.session_state.get("user_chat_session_id")
        known_ids = {str(item.get("id")) for item in sessions or []}
        if sessions is not None and current_id and str(current_id) not in known_ids:
            st.session_state["user_chat_session_id"] = None
            current_id = None

        if sessions == []:
            st.caption("Your saved conversations will appear here.")
        for item in sessions or []:
            session_id = str(item.get("id"))
            title = str(item.get("title") or "New conversation").strip()
            if len(title) > 40:
                title = title[:37].rstrip() + "..."
            if st.button(
                f"{'● ' if session_id == str(current_id) else ''}{title}",
                key=f"user_session_{session_id}",
                use_container_width=True,
                type="secondary",
                help=str(item.get("title") or "Open conversation"),
            ):
                st.session_state["user_chat_session_id"] = session_id
                st.rerun()

        st.divider()
        if st.button("Sign out", use_container_width=True):
            _sign_out()


def _render_composer(client: Any, session_id: str | None) -> None:
    try:
        voice = client.voice_capability()
    except ApiError as exc:
        voice = {}
        st.warning(f"Could not check microphone availability: {exc}")

    voice_available = bool(voice.get("available"))
    if voice_available:
        st.caption(f"Microphone available · {voice.get('model') or 'local transcription'}")
    else:
        st.caption("Microphone dictation is unavailable. You can still type your question.")

    recording = st.audio_input(
        "Speak your question",
        key="user_chat_mic",
        disabled=not voice_available,
        help="Record a question. Review its transcription in the box below before sending.",
    )
    if recording is not None and voice_available:
        audio_bytes = recording.getvalue()
        fingerprint = audio_fingerprint(audio_bytes)
        if fingerprint != st.session_state.get("user_voice_fingerprint"):
            try:
                with st.spinner("Transcribing your question..."):
                    transcript = transcribe_recording(client, audio_bytes)
            except ApiError as exc:
                st.session_state["user_voice_fingerprint"] = fingerprint
                st.error(f"Could not transcribe the recording: {exc}")
            else:
                st.session_state["user_voice_fingerprint"] = fingerprint
                if transcript:
                    st.session_state["user_voice_transcript"] = transcript
                    st.rerun()
                else:
                    st.warning("No speech was detected. Try again or type your question.")

    pending = st.session_state.pop("user_voice_transcript", None)
    if pending:
        previous = str(st.session_state.get("user_chat_prompt", "") or "")
        updated = merge_transcript(
            previous,
            str(pending),
            st.session_state.get("user_voice_applied"),
        )
        st.session_state["user_chat_prompt"] = updated
        st.session_state["user_voice_applied"] = updated

    if st.session_state.pop("clear_user_chat_prompt", False):
        st.session_state["user_chat_prompt"] = ""

    with st.form("user_chat_form", clear_on_submit=False):
        prompt = st.text_area(
            "Your question",
            key="user_chat_prompt",
            height=90,
            max_chars=4000,
            placeholder="Ask about an FMM procedure, rule or field...",
        )
        submitted = st.form_submit_button("Send", type="primary")

    if submitted:
        if not prompt.strip():
            st.warning("Type or dictate a question before sending.")
            return
        try:
            with st.spinner("Searching approved sources..."):
                response = client.chat(
                    prompt.strip(),
                    session_id=session_id,
                )
        except ApiError as exc:
            st.error(f"Your question could not be answered: {exc}")
        else:
            st.session_state["user_chat_session_id"] = response.get("session_id")
            st.session_state["clear_user_chat_prompt"] = True
            st.rerun()


st.set_page_config(page_title="FMM Assistant", page_icon="F", layout="wide")

if not st.session_state.get("token"):
    theme = _render_theme_control(sidebar=False)
    _apply_theme(theme)
    _render_login()
    st.stop()

user = _current_user()
client = get_client()
with st.sidebar:
    theme = _render_theme_control(sidebar=True)
_apply_theme(theme)
_render_sidebar(user, client)

st.title("Ask the FMM Assistant")
st.caption("Answers are based on approved FMM documents and include source references.")

session_id = st.session_state.get("user_chat_session_id")
messages: list[dict[str, Any]] | None = []
if session_id:
    messages = _load_messages(client, str(session_id))

if messages is not None and not messages:
    st.info(
        "Ask about an FMM procedure, operating rule, warning, or field. "
        "For safety-critical work, verify the answer against its cited source."
    )
elif messages:
    for message in messages:
        _render_message(message)

st.divider()
_render_composer(client, str(session_id) if session_id else None)
