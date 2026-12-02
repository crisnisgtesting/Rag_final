# Minimal user chat frontend

This is the deployment-facing, chat-only Streamlit app. It provides sign-in,
grounded FMM questions with source citations, and each signed-in user's own
conversation history. It does not expose document ingestion, approvals,
knowledge review, or administrator pages.

The minimal interface includes microphone dictation when the API reports voice
transcription as available. Install `requirements-ml.txt` (including
`faster-whisper`) in the API environment and keep transcription enabled in the
API configuration to enable it. Dictated text is placed in the question field
for review before submission.

Run it from the project root alongside the API:

```bash
python -m streamlit run frontend_user/app.py \
  --server.address 127.0.0.1 \
  --server.port 8502 \
  --browser.gatherUsageStats false
```

Configure `API_BASE_URL` for the backend URL reachable from the Streamlit
process. When Nginx is used, proxy the public HTTPS endpoint to Streamlit and
keep the Streamlit and API ports private. Continue to run the existing
administrator frontend separately for authorized maintenance.
