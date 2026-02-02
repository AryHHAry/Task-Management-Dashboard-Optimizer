# 🔌 API Integration Guide - Task Management Dashboard Optimizer

Panduan untuk integrasi dengan external APIs dan services.

---

## Daftar Isi
1. [Architecture Overview](#architecture-overview)
2. [Google Calendar Integration](#google-calendar-integration)
3. [Slack Integration](#slack-integration)
4. [Microsoft Teams Integration](#microsoft-teams-integration)
5. [Trello Migration](#trello-migration)
6. [AI Integration (Groq/Gemini)](#ai-integration)
7. [Email Notifications](#email-notifications)
8. [Webhook System](#webhook-system)
9. [REST API Endpoints](#rest-api-endpoints)

---

## Architecture Overview

### Current State (v1.0)
```
User → Streamlit UI → Session State (Local) → Export (CSV/PDF)
```

### Future State (v2.0+)
```
User → Streamlit UI → Backend API → Database
                    ↓
        External APIs (Calendar, Slack, etc.)
```

### Technology Stack Recommendations
- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL (production) / SQLite (development)
- **Cache**: Redis
- **Queue**: Celery + RabbitMQ
- **Auth**: OAuth 2.0

---

## Google Calendar Integration

### Use Case
- Sync task deadlines ke Google Calendar
- Receive calendar events sebagai tasks
- Two-way sync

### Setup Steps

#### 1. Create Google Cloud Project
1. Go to https://console.cloud.google.com
2. Create new project "TaskDashboard"
3. Enable Google Calendar API
4. Create OAuth 2.0 credentials

#### 2. Install Dependencies
```bash
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

#### 3. Implementation

```python
# gcal_integration.py

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import pickle
import os
from datetime import datetime, timedelta

SCOPES = ['https://www.googleapis.com/auth/calendar']

class GoogleCalendarIntegration:
    def __init__(self):
        self.creds = None
        self.service = None
        
    def authenticate(self):
        """Authenticate with Google Calendar"""
        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                self.creds = pickle.load(token)
        
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
                self.creds = flow.run_local_server(port=0)
            
            with open('token.pickle', 'wb') as token:
                pickle.dump(self.creds, token)
        
        self.service = build('calendar', 'v3', credentials=self.creds)
    
    def create_event(self, task):
        """Create calendar event from task"""
        event = {
            'summary': task['title'],
            'description': task['description'],
            'start': {
                'dateTime': f"{task['deadline']}T09:00:00",
                'timeZone': 'Asia/Jakarta',
            },
            'end': {
                'dateTime': f"{task['deadline']}T10:00:00",
                'timeZone': 'Asia/Jakarta',
            },
            'reminders': {
                'useDefault': False,
                'overrides': [
                    {'method': 'email', 'minutes': 24 * 60},
                    {'method': 'popup', 'minutes': 60},
                ],
            },
        }
        
        event = self.service.events().insert(
            calendarId='primary', 
            body=event
        ).execute()
        
        return event.get('htmlLink')
    
    def get_events(self, days=7):
        """Get upcoming events from calendar"""
        now = datetime.utcnow().isoformat() + 'Z'
        future = (datetime.utcnow() + timedelta(days=days)).isoformat() + 'Z'
        
        events_result = self.service.events().list(
            calendarId='primary',
            timeMin=now,
            timeMax=future,
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        
        events = events_result.get('items', [])
        
        tasks = []
        for event in events:
            task = {
                'title': event['summary'],
                'description': event.get('description', ''),
                'deadline': event['start'].get('dateTime', event['start'].get('date')),
                'source': 'google_calendar',
                'external_id': event['id']
            }
            tasks.append(task)
        
        return tasks
    
    def update_event(self, event_id, task):
        """Update existing calendar event"""
        event = self.service.events().get(
            calendarId='primary', 
            eventId=event_id
        ).execute()
        
        event['summary'] = task['title']
        event['description'] = task['description']
        
        updated_event = self.service.events().update(
            calendarId='primary',
            eventId=event['id'],
            body=event
        ).execute()
        
        return updated_event.get('htmlLink')
    
    def delete_event(self, event_id):
        """Delete calendar event"""
        self.service.events().delete(
            calendarId='primary',
            eventId=event_id
        ).execute()
```

#### 4. Integration in Streamlit

```python
# In app.py

if 'gcal' not in st.session_state:
    st.session_state.gcal = GoogleCalendarIntegration()

# Sync button
if st.button("🔄 Sync dengan Google Calendar"):
    st.session_state.gcal.authenticate()
    
    # Push tasks to calendar
    for task in st.session_state.tasks:
        if task['status'] != 'Completed':
            link = st.session_state.gcal.create_event(task)
            st.success(f"✅ Task '{task['title']}' synced! [View]({link})")
    
    # Pull events from calendar
    calendar_tasks = st.session_state.gcal.get_events(days=30)
    st.info(f"📥 Imported {len(calendar_tasks)} events from calendar")
```

### Configuration
```python
# config.py
GOOGLE_CALENDAR_CONFIG = {
    'client_id': 'your-client-id.apps.googleusercontent.com',
    'client_secret': 'your-client-secret',
    'redirect_uris': ['http://localhost:8501'],
    'sync_interval': 3600,  # 1 hour in seconds
    'default_reminder': 24 * 60,  # 24 hours before
}
```

---

## Slack Integration

### Use Case
- Send task notifications ke Slack channel
- Create tasks dari Slack commands
- Receive reminders di Slack

### Setup Steps

#### 1. Create Slack App
1. Go to https://api.slack.com/apps
2. Create New App
3. Add features:
   - Incoming Webhooks
   - Slash Commands
   - Bot Users
4. Install to workspace

#### 2. Install Dependencies
```bash
pip install slack-sdk
```

#### 3. Implementation

```python
# slack_integration.py

from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
import json

class SlackIntegration:
    def __init__(self, token):
        self.client = WebClient(token=token)
        self.channel = "#task-notifications"
    
    def send_notification(self, task, notification_type='reminder'):
        """Send task notification to Slack"""
        
        if notification_type == 'reminder':
            color = '#ffc107'  # Yellow
            title = f"⏰ Reminder: {task['title']}"
            text = f"Task deadline is approaching: {task['deadline']}"
        elif notification_type == 'completed':
            color = '#28a745'  # Green
            title = f"✅ Task Completed: {task['title']}"
            text = f"Great job! Task completed by {task['assignee']}"
        elif notification_type == 'overdue':
            color = '#dc3545'  # Red
            title = f"🚨 Overdue: {task['title']}"
            text = f"Task is overdue since {task['deadline']}"
        else:
            color = '#667eea'
            title = f"📝 New Task: {task['title']}"
            text = f"Added by {task['assignee']}"
        
        try:
            response = self.client.chat_postMessage(
                channel=self.channel,
                attachments=[
                    {
                        "color": color,
                        "title": title,
                        "text": text,
                        "fields": [
                            {
                                "title": "Priority",
                                "value": task['priority'],
                                "short": True
                            },
                            {
                                "title": "Category",
                                "value": task['category'],
                                "short": True
                            },
                            {
                                "title": "Deadline",
                                "value": task['deadline'],
                                "short": True
                            },
                            {
                                "title": "Assignee",
                                "value": task['assignee'],
                                "short": True
                            }
                        ],
                        "footer": "Task Management Dashboard",
                        "footer_icon": "https://platform.slack-edge.com/img/default_application_icon.png"
                    }
                ]
            )
            return True
        except SlackApiError as e:
            print(f"Error sending message: {e}")
            return False
    
    def send_daily_summary(self, tasks):
        """Send daily summary of tasks"""
        pending = [t for t in tasks if t['status'] != 'Completed']
        completed = [t for t in tasks if t['status'] == 'Completed']
        
        message = f"""
📊 *Daily Task Summary*

✅ Completed: {len(completed)} tasks
⏳ Pending: {len(pending)} tasks

*High Priority Pending:*
{self._format_task_list([t for t in pending if t['priority'] == 'High'])}

*Due Today:*
{self._format_task_list([t for t in pending if t['deadline'] == datetime.now().strftime('%Y-%m-%d')])}
        """
        
        try:
            self.client.chat_postMessage(
                channel=self.channel,
                text=message
            )
            return True
        except SlackApiError as e:
            print(f"Error: {e}")
            return False
    
    def _format_task_list(self, tasks):
        if not tasks:
            return "None"
        return "\n".join([f"• {t['title']} - {t['assignee']}" for t in tasks[:5]])
    
    def create_interactive_message(self, task):
        """Create interactive message with buttons"""
        try:
            response = self.client.chat_postMessage(
                channel=self.channel,
                text=f"New task: {task['title']}",
                blocks=[
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"*{task['title']}*\n{task['description']}"
                        }
                    },
                    {
                        "type": "section",
                        "fields": [
                            {
                                "type": "mrkdwn",
                                "text": f"*Priority:*\n{task['priority']}"
                            },
                            {
                                "type": "mrkdwn",
                                "text": f"*Deadline:*\n{task['deadline']}"
                            }
                        ]
                    },
                    {
                        "type": "actions",
                        "elements": [
                            {
                                "type": "button",
                                "text": {
                                    "type": "plain_text",
                                    "text": "✅ Mark Complete"
                                },
                                "value": f"complete_{task['id']}",
                                "action_id": "complete_task"
                            },
                            {
                                "type": "button",
                                "text": {
                                    "type": "plain_text",
                                    "text": "⏰ Snooze"
                                },
                                "value": f"snooze_{task['id']}",
                                "action_id": "snooze_task"
                            }
                        ]
                    }
                ]
            )
            return True
        except SlackApiError as e:
            print(f"Error: {e}")
            return False
```

#### 4. Integration in Streamlit

```python
# In app.py

SLACK_TOKEN = st.secrets.get("SLACK_BOT_TOKEN", "xoxb-your-token")

if 'slack' not in st.session_state:
    st.session_state.slack = SlackIntegration(SLACK_TOKEN)

# Send notification button
if st.button("📨 Send to Slack"):
    for task in st.session_state.tasks:
        if task['status'] != 'Completed':
            success = st.session_state.slack.send_notification(task, 'reminder')
            if success:
                st.success(f"✅ Notification sent for '{task['title']}'")
```

### Slash Commands

Setup slash command `/task` di Slack:

```python
# webhook_handler.py (FastAPI backend needed)

from fastapi import FastAPI, Request
import hmac
import hashlib

app = FastAPI()

@app.post("/slack/commands")
async def handle_slack_command(request: Request):
    form_data = await request.form()
    
    # Verify request from Slack
    # ... verification code ...
    
    command = form_data.get('text', '')
    
    if command.startswith('add'):
        # Parse command: /task add "Task title" high 2024-02-10
        task_data = parse_task_command(command)
        # Add to database
        # ...
        return {
            "response_type": "in_channel",
            "text": f"✅ Task '{task_data['title']}' added successfully!"
        }
    
    elif command == 'list':
        # Return task list
        tasks = get_tasks()  # from database
        return {
            "response_type": "ephemeral",
            "text": format_task_list(tasks)
        }
```

---

## Microsoft Teams Integration

### Use Case
- Similar dengan Slack
- Notifications ke Teams channel
- Bot interactions

### Setup Steps

#### 1. Register App in Azure
1. Go to Azure Portal
2. Azure Active Directory → App registrations
3. Register new app
4. Add Microsoft Graph permissions

#### 2. Install Dependencies
```bash
pip install msal requests
```

#### 3. Implementation

```python
# teams_integration.py

import requests
from msal import ConfidentialClientApplication

class TeamsIntegration:
    def __init__(self, client_id, client_secret, tenant_id):
        self.client_id = client_id
        self.client_secret = client_secret
        self.tenant_id = tenant_id
        self.webhook_url = None
        
    def get_access_token(self):
        """Get access token for Microsoft Graph API"""
        authority = f"https://login.microsoftonline.com/{self.tenant_id}"
        app = ConfidentialClientApplication(
            self.client_id,
            authority=authority,
            client_credential=self.client_secret
        )
        
        result = app.acquire_token_for_client(
            scopes=["https://graph.microsoft.com/.default"]
        )
        
        return result.get('access_token')
    
    def send_adaptive_card(self, task):
        """Send task as adaptive card to Teams"""
        card = {
            "type": "message",
            "attachments": [
                {
                    "contentType": "application/vnd.microsoft.card.adaptive",
                    "content": {
                        "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
                        "type": "AdaptiveCard",
                        "version": "1.0",
                        "body": [
                            {
                                "type": "TextBlock",
                                "text": task['title'],
                                "size": "large",
                                "weight": "bolder"
                            },
                            {
                                "type": "TextBlock",
                                "text": task['description'],
                                "wrap": True
                            },
                            {
                                "type": "FactSet",
                                "facts": [
                                    {
                                        "title": "Priority:",
                                        "value": task['priority']
                                    },
                                    {
                                        "title": "Deadline:",
                                        "value": task['deadline']
                                    },
                                    {
                                        "title": "Assignee:",
                                        "value": task['assignee']
                                    }
                                ]
                            }
                        ],
                        "actions": [
                            {
                                "type": "Action.OpenUrl",
                                "title": "View in Dashboard",
                                "url": "https://your-dashboard-url.com"
                            }
                        ]
                    }
                }
            ]
        }
        
        if self.webhook_url:
            response = requests.post(self.webhook_url, json=card)
            return response.status_code == 200
        return False
```

---

## Trello Migration

### Use Case
- Import existing boards dari Trello
- Migrate tasks bulk
- Maintain history

### Setup Steps

#### 1. Get Trello API Credentials
1. Go to https://trello.com/power-ups/admin
2. Get API Key & Token

#### 2. Install Dependencies
```bash
pip install py-trello
```

#### 3. Implementation

```python
# trello_migration.py

from trello import TrelloClient

class TrelloMigration:
    def __init__(self, api_key, api_secret, token):
        self.client = TrelloClient(
            api_key=api_key,
            api_secret=api_secret,
            token=token
        )
    
    def get_boards(self):
        """Get all boards"""
        return self.client.list_boards()
    
    def import_board(self, board_id):
        """Import all cards from a board"""
        board = self.client.get_board(board_id)
        tasks = []
        
        for list in board.list_lists():
            for card in list.list_cards():
                task = {
                    'title': card.name,
                    'description': card.description,
                    'category': 'Project',  # Default
                    'priority': self._map_priority(card.labels),
                    'deadline': card.due_date.strftime('%Y-%m-%d') if card.due_date else None,
                    'assignee': card.member_id[0] if card.member_id else 'Unassigned',
                    'status': self._map_status(list.name),
                    'external_id': card.id,
                    'source': 'trello'
                }
                tasks.append(task)
        
        return tasks
    
    def _map_priority(self, labels):
        """Map Trello labels to priority"""
        for label in labels:
            if label.name.lower() in ['urgent', 'high', 'critical']:
                return 'High'
            elif label.name.lower() in ['medium', 'normal']:
                return 'Medium'
        return 'Low'
    
    def _map_status(self, list_name):
        """Map Trello list name to status"""
        list_name_lower = list_name.lower()
        if 'done' in list_name_lower or 'complete' in list_name_lower:
            return 'Completed'
        elif 'doing' in list_name_lower or 'progress' in list_name_lower:
            return 'In Progress'
        return 'To Do'
```

#### 4. Usage in Streamlit

```python
# In app.py

st.subheader("📥 Import dari Trello")

trello_api_key = st.text_input("Trello API Key", type="password")
trello_token = st.text_input("Trello Token", type="password")

if st.button("Import Boards"):
    trello = TrelloMigration(trello_api_key, '', trello_token)
    boards = trello.get_boards()
    
    board_names = {board.name: board.id for board in boards}
    selected_board = st.selectbox("Select Board", list(board_names.keys()))
    
    if st.button("Import Tasks"):
        tasks = trello.import_board(board_names[selected_board])
        st.session_state.tasks.extend(tasks)
        st.success(f"✅ Imported {len(tasks)} tasks from Trello!")
```

---

## AI Integration (Groq/Gemini)

### Use Case
- Advanced AI auto-prioritization
- Natural language task creation
- Smart recommendations

### Option 1: Groq (Fast Inference)

```bash
pip install groq
```

```python
# ai_integration.py

from groq import Groq

class AIIntegration:
    def __init__(self, api_key):
        self.client = Groq(api_key=api_key)
    
    def auto_prioritize_advanced(self, tasks, context=""):
        """Advanced AI prioritization using Groq"""
        
        task_list = "\n".join([
            f"- {t['title']} (Category: {t['category']}, Deadline: {t['deadline']})"
            for t in tasks
        ])
        
        prompt = f"""
You are a productivity expert. Analyze these tasks and prioritize them:

{task_list}

Context: {context}

Provide:
1. Prioritization ranking (1-N)
2. Reasoning for each ranking
3. Recommendations for optimal workflow

Format as JSON.
        """
        
        completion = self.client.chat.completions.create(
            model="llama-3.1-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=1024
        )
        
        return completion.choices[0].message.content
    
    def generate_task_from_nl(self, description):
        """Create structured task from natural language"""
        
        prompt = f"""
Convert this natural language description into a structured task:

"{description}"

Return JSON with: title, category, priority, estimated_deadline
        """
        
        completion = self.client.chat.completions.create(
            model="llama-3.1-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=512
        )
        
        return completion.choices[0].message.content
```

### Option 2: Google Gemini

```bash
pip install google-generativeai
```

```python
import google.generativeai as genai

class GeminiIntegration:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')
    
    def analyze_workload(self, tasks):
        """Analyze workload and provide insights"""
        
        prompt = f"""
Analyze this workload:
- Total tasks: {len(tasks)}
- High priority: {len([t for t in tasks if t['priority'] == 'High'])}
- Pending: {len([t for t in tasks if t['status'] != 'Completed'])}

Provide:
1. Workload assessment (underloaded/balanced/overloaded)
2. Risk analysis
3. Actionable recommendations
4. Estimated time to complete pending tasks
        """
        
        response = self.model.generate_content(prompt)
        return response.text
```

---

## Email Notifications

### Implementation

```python
# email_integration.py

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class EmailIntegration:
    def __init__(self, smtp_server, smtp_port, username, password):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
    
    def send_task_reminder(self, task, recipient_email):
        """Send task reminder via email"""
        
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"Task Reminder: {task['title']}"
        msg['From'] = self.username
        msg['To'] = recipient_email
        
        html = f"""
        <html>
          <body>
            <h2>Task Reminder</h2>
            <p><strong>{task['title']}</strong></p>
            <p>{task['description']}</p>
            <ul>
              <li>Priority: {task['priority']}</li>
              <li>Deadline: {task['deadline']}</li>
              <li>Category: {task['category']}</li>
            </ul>
            <p><a href="https://your-dashboard.com">View in Dashboard</a></p>
          </body>
        </html>
        """
        
        part = MIMEText(html, 'html')
        msg.attach(part)
        
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)
            return True
        except Exception as e:
            print(f"Error: {e}")
            return False
```

---

## Webhook System

### Implementation

```python
# webhooks.py (FastAPI backend)

from fastapi import FastAPI, Request, HTTPException
import hmac
import hashlib

app = FastAPI()

WEBHOOK_SECRET = "your-webhook-secret"

@app.post("/webhooks/task-created")
async def task_created_webhook(request: Request):
    """Webhook for task creation events"""
    
    # Verify signature
    signature = request.headers.get('X-Webhook-Signature')
    body = await request.body()
    
    expected_signature = hmac.new(
        WEBHOOK_SECRET.encode(),
        body,
        hashlib.sha256
    ).hexdigest()
    
    if signature != expected_signature:
        raise HTTPException(status_code=401, detail="Invalid signature")
    
    data = await request.json()
    
    # Process task creation
    # Send notifications, log analytics, etc.
    
    return {"status": "success"}
```

---

## REST API Endpoints

### Full API Implementation

```python
# api.py (FastAPI)

from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
import models, schemas, database

app = FastAPI(title="Task Management API")

@app.post("/tasks/", response_model=schemas.Task)
def create_task(task: schemas.TaskCreate, db: Session = Depends(database.get_db)):
    """Create new task"""
    db_task = models.Task(**task.dict())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@app.get("/tasks/", response_model=List[schemas.Task])
def read_tasks(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(database.get_db)
):
    """Get all tasks"""
    tasks = db.query(models.Task).offset(skip).limit(limit).all()
    return tasks

@app.get("/tasks/{task_id}", response_model=schemas.Task)
def read_task(task_id: int, db: Session = Depends(database.get_db)):
    """Get task by ID"""
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.put("/tasks/{task_id}", response_model=schemas.Task)
def update_task(
    task_id: int,
    task: schemas.TaskUpdate,
    db: Session = Depends(database.get_db)
):
    """Update task"""
    db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if db_task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    
    for key, value in task.dict(exclude_unset=True).items():
        setattr(db_task, key, value)
    
    db.commit()
    db.refresh(db_task)
    return db_task

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(database.get_db)):
    """Delete task"""
    db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if db_task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    
    db.delete(db_task)
    db.commit()
    return {"message": "Task deleted successfully"}

@app.post("/tasks/{task_id}/complete")
def complete_task(task_id: int, db: Session = Depends(database.get_db)):
    """Mark task as completed"""
    db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if db_task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    
    db_task.status = "Completed"
    db.commit()
    return {"message": "Task completed"}
```

---

## Environment Variables

Create `.env` file:

```bash
# Google Calendar
GOOGLE_CLIENT_ID=your-client-id
GOOGLE_CLIENT_SECRET=your-client-secret

# Slack
SLACK_BOT_TOKEN=xoxb-your-token
SLACK_CHANNEL=#task-notifications

# Teams
TEAMS_CLIENT_ID=your-client-id
TEAMS_CLIENT_SECRET=your-secret
TEAMS_TENANT_ID=your-tenant-id

# Trello
TRELLO_API_KEY=your-api-key
TRELLO_TOKEN=your-token

# AI
GROQ_API_KEY=your-groq-key
GEMINI_API_KEY=your-gemini-key

# Email
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Webhook
WEBHOOK_SECRET=your-webhook-secret

# Database
DATABASE_URL=postgresql://user:password@localhost/taskdb
```

---

## Testing Integrations

```python
# test_integrations.py

import pytest
from integrations import GoogleCalendarIntegration, SlackIntegration

def test_google_calendar_sync():
    gcal = GoogleCalendarIntegration()
    gcal.authenticate()
    
    test_task = {
        'title': 'Test Task',
        'description': 'Testing calendar sync',
        'deadline': '2024-02-15'
    }
    
    link = gcal.create_event(test_task)
    assert link is not None

def test_slack_notification():
    slack = SlackIntegration(token=os.getenv('SLACK_BOT_TOKEN'))
    
    test_task = {
        'title': 'Test Task',
        'priority': 'High',
        'deadline': '2024-02-15',
        'assignee': 'Test User',
        'category': 'Work'
    }
    
    result = slack.send_notification(test_task, 'reminder')
    assert result is True
```

---

## Security Considerations

1. **API Keys**: Never commit to Git
2. **Use Secrets Management**: Streamlit secrets, AWS Secrets Manager
3. **HTTPS Only**: All API communications
4. **Rate Limiting**: Prevent API abuse
5. **Input Validation**: Sanitize all inputs
6. **OAuth 2.0**: For user authentication
7. **Webhook Signatures**: Verify authenticity

---

## Monitoring & Logging

```python
# logging_config.py

import logging
from datetime import datetime

logging.basicConfig(
    filename=f'logs/integrations_{datetime.now().strftime("%Y%m%d")}.log',
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def log_integration_event(service, event_type, details):
    """Log integration events"""
    logger = logging.getLogger(service)
    logger.info(f"{event_type}: {details}")
```

---

## Next Steps

1. Implement database backend (PostgreSQL)
2. Build FastAPI REST API
3. Add authentication system
4. Implement webhook handlers
5. Set up CI/CD pipeline
6. Deploy to production

---

**Need help with integration?**

📧 Email: aryhharyanto@proton.me
📝 Subject: "API Integration Help: [Service Name]"

Last updated: February 2026
