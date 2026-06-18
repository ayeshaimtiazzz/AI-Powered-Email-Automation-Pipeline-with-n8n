# 📬 AI-Powered Email Automation Pipeline

An intelligent email triage system that reads your Gmail inbox, classifies and summarises each email using **Llama 3.3** (via Groq), creates task cards in **Notion**, logs everything to **Google Sheets**, and sends **Discord** alerts for urgent emails — all running locally in Docker via **n8n**.

---

## 🎯 What It Does

Every minute, the pipeline:

1. **Reads** unread emails from Gmail
2. **Classifies** each email as `urgent`, `follow-up`, `spam`, or `informational` using Llama 3.3
3. **Summarises** the email in 2–3 sentences and assigns a priority score (1–10)
4. **Creates a task card** in Notion with all extracted metadata
5. **Logs a row** to Google Sheets for every processed email
6. **Sends a Discord alert** for urgent emails only
7. **Notifies on Discord** if any step in the pipeline fails

---

## 🏗️ Architecture

```
Gmail (trigger, every 1 min)
    │
    ▼
Prepare Email Data (extract fields)
    │
    ▼
Groq API — Llama 3.3 70B (classify + summarise → JSON)
    │
    ▼
Parse AI Response (extract category, summary, priority_score)
    │
    ▼
Is Urgent? (IF node)
   │                    │
  YES                   NO
   │                    │
   ▼                    ▼
Discord Alert     Notion Task (Other)
   │                    │
   ▼                    ▼
Notion Task       Sheets Log (Other)
(Urgent)
   │
   ▼
Sheets Log
(Urgent)

Error Trigger → Discord Alert
```

---

## 🛠️ Tech Stack

| Tool | Role |
|---|---|
| **n8n** | Workflow orchestration — connects all services visually |
| **Docker** | Runs n8n locally with persistent storage |
| **Groq API** | Hosts Llama 3.3 70B for free — classifies and summarises emails |
| **Gmail API** | Triggers the workflow on new unread emails |
| **Notion API** | Creates structured task cards for each email |
| **Google Sheets API** | Logs all processed emails for audit and reporting |
| **Discord Webhooks** | Sends real-time notifications for urgent emails and errors |

---

## 📁 Project Structure

```
email-ai-pipeline/
├── docker-compose.yml               ← Runs n8n with one command
├── .env.example                     ← Copy to .env and fill in your keys
├── .gitignore
├── workflow/
│   └── email_ai_pipeline.json       ← Import this into n8n
├── scripts/
│   ├── send_test_emails.py          ← Sends 4 test emails to verify pipeline
│   └── setup_google_sheet.py        ← Creates Sheet headers automatically
└── docs/
    └── notion_database_setup.md     ← Notion database setup guide
```

---

## ⚙️ Setup & Deployment

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop)
- Python 3.9+
- Gmail account
- [Groq API key](https://console.groq.com/keys) (free)
- Notion account
- Google account
- Discord server with a webhook

---

### Step 1 — Clone and configure
```bash
git clone https://github.com/ayeshaimtiazzz/AI-Powered-Email-Automation-Pipeline-with-n8n.git
cd AI-Powered-Email-Automation-Pipeline-with-n8n
cp .env.example .env
# Fill in your keys in .env
```

### Step 2 — Start n8n
```bash
docker compose up -d
```
Open **http://localhost:5678** and create your local account.

### Step 3 — Import the workflow
In n8n → **+** → `...` menu → **Import from file** → select `workflow/email_ai_pipeline.json`

### Step 4 — Connect credentials
Connect each service in n8n (one-time OAuth or API key):
- **Gmail** → OAuth2 (requires Google Cloud project with Gmail API enabled)
- **Groq** → API key in HTTP Request node header
- **Notion** → Internal integration secret
- **Google Sheets** → OAuth2 (same Google Cloud project)
- **Discord** → Webhook URL in HTTP Request node

### Step 5 — Activate
Toggle the workflow **Active** (top right) → send yourself a test email → check Executions tab.

---

## 🗄️ Notion Database Schema

| Property | Type |
|---|---|
| Subject | Title |
| Sender | Text |
| Category | Select (`urgent`, `follow-up`, `spam`, `informational`) |
| Priority Score | Number |
| Summary | Text |
| Received At | Date |
| Processed At | Date |
| Status | Select (`To Review`, `Done`, `Archived`) |

---

## 📊 Google Sheets Schema

| Timestamp | Sender | Subject | Category | Priority Score | Summary | Received At | Message ID |
|---|---|---|---|---|---|---|---|

---

## 🔑 Environment Variables

```env
N8N_ENCRYPTION_KEY=        # generate: openssl rand -hex 32
NOTION_API_KEY=            # secret_...
NOTION_DATABASE_ID=        # 32-char ID from Notion URL
GOOGLE_SHEETS_ID=          # from Sheets URL
DISCORD_WEBHOOK_URL=       # from Discord channel settings
```

> ⚠️ Never commit your `.env` file or export workflow JSONs containing API keys.

---

## 🧪 Testing

Send 4 test emails (one per category) to verify the pipeline:
```bash
pip install python-dotenv
# Add TEST_EMAIL_ADDRESS and GMAIL_APP_PASSWORD to .env
python scripts/send_test_emails.py
```

---

## 🐛 Common Issues

| Error | Fix |
|---|---|
| Gmail trigger not firing | Make sure workflow is **Active** (green toggle) |
| Groq 401 Invalid API Key | Regenerate key at console.groq.com/keys |
| Notion 404 not found | Check database ID and that integration is connected to the database |
| Sheets "No columns found" | Rename Sheet tab to exactly `Email Log` and add headers in row 1 |
| Discord not sending | Verify webhook URL is correct and starts with `https://discord.com/api/webhooks/` |

---

## 💡 Key Learnings

- Orchestrating multi-service AI pipelines with n8n's visual workflow builder
- Integrating LLM APIs (Groq/Llama) via HTTP Request nodes with structured JSON prompting
- Setting up Google OAuth2 for Gmail and Sheets in a local development environment
- Debugging real API responses and mapping data fields between nodes
- Securing secrets in automation workflows — keeping keys out of exported JSON

---


## 📄 License

MIT — free to use and adapt for your own portfolio.
