# End-to-End Automated Agent

A multi-agent AI pipeline built with the Anthropic Claude API. The system monitors an email inbox for incoming tasks, processes them through a chain of specialized AI agents (planner, researcher, analyst, writer), and delivers the final report back via Gmail.

---

## Architecture Overview

```
Email Inbox (IMAP)
       |
       v
  email_trigger.py       <- polls inbox for unseen emails
       |
       v
    main.py              <- orchestrates the agent pipeline
       |
    ┌──┴───────────────────────────────┐
    │         Agent Pipeline           │
    │                                  │
    │  planner_agent(task)             │
    │       -> 3-step plan             │
    │                                  │
    │  fetch_tool(url)                 │
    │       -> raw web content         │
    │                                  │
    │  retrieve_rag(query)             │
    │       -> relevant docs           │
    │                                  │
    │  researcher_agent(task, web, rag)│
    │       -> research note           │
    │                                  │
    │  analyst_agent(research_note)    │
    │       -> bullet points           │
    │                                  │
    │  writer_agent(summary)           │
    │       -> final report            │
    └──────────────────────────────────┘
       |
       v
  email_sender.py        <- sends report via Gmail API
```

---

## Project Structure

| File | Purpose |
|---|---|
| `config.py` | Loads env vars, initializes the Anthropic client |
| `agents.py` | Defines all Claude-powered agent functions |
| `tools.py` | Utility tools: HTTP fetch, summarize, file store |
| `rag_store.py` | Lightweight RAG: in-memory docs + cosine similarity retrieval |
| `email_trigger.py` | IMAP inbox poller — reads first unseen email |
| `email_sender.py` | Sends email via Gmail API using OAuth2 credentials |
| `gmail_auth.py` | Handles Google OAuth2 authentication flow |
| `credentials.json` | Google OAuth2 client secrets (you must populate this) |
| `token.json` | Auto-generated after first OAuth login (do not commit) |
| `.env` | Environment variables (do not commit) |

---

## Agent Pipeline

### 1. `planner_agent(task)`
Takes the raw task string from the email body and asks Claude to produce a clear 3-step plan. Sets the direction for the rest of the pipeline.

### 2. `fetch_tool(url)` _(from tools.py)_
Makes an HTTP GET request to a URL and returns the first 300 characters of the response. Used to pull real-time web content relevant to the task.

### 3. `retrieve_rag(query)` _(from rag_store.py)_
Performs a cosine similarity search over a small in-memory document store. Returns the 2 most relevant documents to supplement the agent's context. The embedding is character-ordinal-based (lightweight, no external model needed).

### 4. `researcher_agent(task, fetched_content, rag_docs)`
Combines the original task, fetched web content, and RAG results into a 3–4 sentence research note using Claude.

### 5. `analyst_agent(research_note)`
Condenses the research note into 3 concise bullet points using Claude.

### 6. `writer_agent(summary)`
Turns the bullet points into a polished 3-sentence final report using Claude.

### 7. `send_email_gmail_api(to, subject, report)`
Delivers the final report to the original sender's email address via the Gmail API.

---

## Setup

### 1. Install dependencies

```bash
pip install -e .
# or
uv sync
```

### 2. Configure environment variables

Create a `.env` file in the project root:

```env
ANTHROPIC_API_KEY=sk-ant-...

# IMAP settings for reading incoming emails
EMAIL_IMAP=imap.gmail.com
EMAIL_USER=your@gmail.com
EMAIL_PASS=your-app-password
```

> For Gmail IMAP, use an **App Password** (not your account password). Generate one at: Google Account → Security → 2-Step Verification → App Passwords.

### 3. Set up Gmail API credentials

See the [Gmail Authentication](#gmail-authentication) section below.

---

## Gmail Authentication

The app sends outgoing emails through the **Gmail API** using OAuth2. This is more secure than SMTP with a password and does not require enabling "less secure app access".

### Step 1 — Enable the Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select an existing one)
3. Navigate to **APIs & Services → Library**
4. Search for **Gmail API** and click **Enable**

### Step 2 — Create OAuth2 Credentials

1. Go to **APIs & Services → Credentials**
2. Click **+ Create Credentials → OAuth 2.0 Client ID**
3. If prompted, configure the **OAuth consent screen** first:
   - Choose **External** (or Internal if using Google Workspace)
   - Fill in app name, support email, and developer email
   - Add the scope: `https://www.googleapis.com/auth/gmail.send`
   - Add your Gmail address as a **test user**
4. Back in Credentials, set **Application type** to **Desktop app**
5. Click **Create**, then **Download JSON**
6. Save the downloaded file as `credentials.json` in the project root

The file will look like this:

```json
{
  "installed": {
    "client_id": "YOUR_CLIENT_ID.apps.googleusercontent.com",
    "client_secret": "YOUR_CLIENT_SECRET",
    "redirect_uris": ["http://localhost"],
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token"
  }
}
```

### Step 3 — Run the Auth Flow

Run `gmail_auth.py` directly to trigger the one-time browser consent flow:

```bash
python gmail_auth.py
```

What happens:
1. The script checks for an existing `token.json`
2. If not found (or expired and not refreshable), it opens a browser window asking you to log in with your Google account and grant permission to send email
3. After you approve, Google returns an authorization code
4. The script exchanges it for access and refresh tokens, saving them to `token.json`
5. On all future runs, `token.json` is loaded directly — no browser needed unless the refresh token expires

```
gmail_auth.py
    |
    ├── token.json exists and valid? ──> return creds
    |
    ├── token.json expired + refresh_token? ──> auto-refresh ──> return creds
    |
    └── no token / no refresh? ──> open browser ──> user consents
                                        |
                                        v
                                  save token.json ──> return creds
```

### Step 4 — Verify

After running, you should see:

```
Authentication complete! token.json created
```

And a `token.json` file appears in the project root.

### Security Notes

- **Never commit** `credentials.json` or `token.json` to version control — add them to `.gitignore`
- `token.json` contains a long-lived refresh token; treat it like a password
- The OAuth scope is limited to `gmail.send` only — the app cannot read your inbox via the API (inbox reading uses IMAP separately)

---

## Running the Agent

```bash
python main.py
```

The pipeline will:
1. Poll the inbox for the first unseen email
2. Use the email subject/body as the task
3. Run through all agent stages
4. Send the final report back to the sender

---

## Dependencies

| Package | Purpose |
|---|---|
| `anthropic` | Claude API client |
| `google-api-python-client` | Gmail API HTTP client |
| `google-auth` | Google credential management |
| `google-auth-oauthlib` | OAuth2 browser flow |
| `google-auth-httplib2` | HTTP transport for Google auth |
| `imapclient` | IMAP inbox polling |
| `pyzmail36` | Email parsing |
| `numpy` | Cosine similarity for RAG |
| `python-dotenv` | `.env` file loading |
| `requests` | HTTP fetch tool |
