# 🏗️ Architecture Documentation - Task Management Dashboard Optimizer

Technical architecture and design decisions.

---

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture Diagram](#architecture-diagram)
3. [Component Design](#component-design)
4. [Data Flow](#data-flow)
5. [Technology Stack](#technology-stack)
6. [Design Patterns](#design-patterns)
7. [Performance Considerations](#performance-considerations)
8. [Security Architecture](#security-architecture)
9. [Scalability Design](#scalability-design)
10. [Future Architecture](#future-architecture)

---

## System Overview

### Current Architecture (v1.0)

Task Management Dashboard Optimizer is built as a **monolithic Streamlit application** with **client-side state management**. This design prioritizes simplicity, rapid development, and ease of deployment.

**Key Characteristics:**
- Single Python application
- Session-based state management
- No external database (session state only)
- File-based exports (CSV, Excel, PDF)
- Self-contained calculations

---

## Architecture Diagram

### Current (v1.0)

```
┌─────────────────────────────────────────────────────┐
│                    Web Browser                       │
│  ┌──────────────────────────────────────────────┐  │
│  │         Streamlit Frontend (React)            │  │
│  │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐        │  │
│  │  │ Tabs │ │Charts│ │Forms │ │Tables│        │  │
│  │  └──────┘ └──────┘ └──────┘ └──────┘        │  │
│  └──────────────────────────────────────────────┘  │
└────────────────┬────────────────────────────────────┘
                 │ HTTP/WebSocket
                 ▼
┌─────────────────────────────────────────────────────┐
│              Streamlit Server (Python)               │
│  ┌──────────────────────────────────────────────┐  │
│  │           Session State Manager               │  │
│  │  ┌────────┐ ┌────────┐ ┌────────┐           │  │
│  │  │ Tasks  │ │History │ │Language│           │  │
│  │  └────────┘ └────────┘ └────────┘           │  │
│  └──────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────┐  │
│  │              Business Logic                   │  │
│  │  ┌─────────────────────────────────────────┐ │  │
│  │  │ • calculate_progress()                  │ │  │
│  │  │ • predict_overload()                    │ │  │
│  │  │ • ai_auto_prioritize()                  │ │  │
│  │  │ • optimize_task_allocation() (PuLP)    │ │  │
│  │  │ • generate_pdf_report()                 │ │  │
│  │  └─────────────────────────────────────────┘ │  │
│  └──────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────┐  │
│  │          Data Processing Layer               │  │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐        │  │
│  │  │ Pandas  │ │ NumPy   │ │Sklearn  │        │  │
│  │  └─────────┘ └─────────┘ └─────────┘        │  │
│  └──────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────┐  │
│  │         Visualization Layer                   │  │
│  │  ┌──────────┐ ┌──────────┐                   │  │
│  │  │Matplotlib│ │ Seaborn  │                   │  │
│  │  └──────────┘ └──────────┘                   │  │
│  └──────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────┐  │
│  │            Export Layer                       │  │
│  │  ┌─────┐ ┌──────┐ ┌──────┐                   │  │
│  │  │FPDF │ │OpenPyXL│ │CSV  │                   │  │
│  │  └─────┘ └──────┘ └──────┘                   │  │
│  └──────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

### Future (v2.0+)

```
┌────────────────────────────────────────────────────┐
│               Frontend (Multiple)                   │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐          │
│  │Streamlit │ │Mobile App│ │  CLI     │          │
│  │   Web    │ │   PWA    │ │  Tool    │          │
│  └──────────┘ └──────────┘ └──────────┘          │
└────────────┬──────────────────────────────────────┘
             │ REST API / GraphQL
             ▼
┌─────────────────────────────────────────────────────┐
│             API Gateway (FastAPI)                    │
│  ┌──────────────────────────────────────────────┐  │
│  │ Authentication & Authorization (OAuth 2.0)    │  │
│  │ Rate Limiting & Throttling                    │  │
│  │ Request Validation & Sanitization             │  │
│  └──────────────────────────────────────────────┘  │
└────────────┬────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────┐
│            Application Layer                         │
│  ┌──────────────────────────────────────────────┐  │
│  │          Business Logic Services              │  │
│  │  • TaskService                                │  │
│  │  • AnalyticsService                           │  │
│  │  • AIService (Groq/Gemini)                    │  │
│  │  • NotificationService                        │  │
│  │  • IntegrationService                         │  │
│  └──────────────────────────────────────────────┘  │
└────────────┬────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────┐
│              Data Layer                              │
│  ┌──────────────┐  ┌──────────────┐                │
│  │  PostgreSQL  │  │    Redis     │                │
│  │  (Primary)   │  │   (Cache)    │                │
│  └──────────────┘  └──────────────┘                │
└─────────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────┐
│         External Services (Future)                   │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐           │
│  │ Google   │ │  Slack   │ │  Email   │           │
│  │ Calendar │ │   API    │ │  SMTP    │           │
│  └──────────┘ └──────────┘ └──────────┘           │
└─────────────────────────────────────────────────────┘
```

---

## Component Design

### 1. Frontend Layer (Streamlit)

#### Responsibilities
- User interface rendering
- Form handling and validation
- Chart visualization
- Real-time updates

#### Key Components

**Header Component**
```python
# Custom HTML/CSS for branding
st.markdown("""
<div class="main-header">
    <h1>Task Management Dashboard</h1>
</div>
""", unsafe_allow_html=True)
```

**Sidebar Component**
```python
with st.sidebar:
    # Language selector
    # User settings
    # View mode selector
    # Vision statement
```

**Tab System**
```python
tabs = st.tabs([
    "Add Task",
    "Dashboard", 
    "AI Optimization",
    "Analytics",
    "Reports"
])
```

### 2. State Management Layer

#### Session State Structure
```python
st.session_state = {
    'tasks': [
        {
            'id': int,
            'title': str,
            'description': str,
            'category': str,
            'priority': str,
            'deadline': str,
            'assignee': str,
            'status': str,
            'created_at': str,
            'file': Optional[str]
        }
    ],
    'history': [
        {
            'date': str,
            'progress': float,
            'completed': int,
            'pending': int
        }
    ],
    'language': str,  # 'id' or 'en'
    'gcal': Optional[GoogleCalendarIntegration],
    'slack': Optional[SlackIntegration]
}
```

#### State Lifecycle
1. **Initialization**: On first load
2. **Update**: On user actions
3. **Persist**: In session (browser)
4. **Reset**: On refresh (current), persist (future)

### 3. Business Logic Layer

#### Core Algorithms

**Progress Calculation**
```python
def calculate_progress(tasks):
    """
    Algorithm: Simple percentage
    Time Complexity: O(n)
    Space Complexity: O(1)
    """
    total = len(tasks)
    completed = sum(1 for t in tasks if t['status'] == 'Completed')
    progress = (completed / total) * 100 if total > 0 else 0
    return progress, completed, total - completed
```

**Overload Prediction**
```python
def predict_overload(tasks, history):
    """
    Algorithm: Statistical threshold
    Method: Moving average with 1.2x multiplier
    Time Complexity: O(n)
    """
    if not history:
        return pending > 10, pending, 10
    
    avg_pending = np.mean([h['pending'] for h in history])
    threshold = avg_pending * 1.2
    current_pending = sum(1 for t in tasks if t['status'] != 'Completed')
    
    return current_pending > threshold, current_pending, threshold
```

**Priority Scoring**
```python
def calculate_priority_score(task):
    """
    Algorithm: Weighted scoring
    Factors: Priority value × Urgency multiplier
    
    Priority weights: High=3, Medium=2, Low=1
    Urgency: Based on days until deadline
        Overdue: 4x
        1 day: 3x
        3 days: 2x
        More: 1x
    
    Time Complexity: O(1)
    """
    priority_values = {'High': 3, 'Medium': 2, 'Low': 1}
    priority_score = priority_values.get(task['priority'], 1)
    
    deadline = datetime.strptime(task['deadline'], '%Y-%m-%d')
    days_until = (deadline - datetime.now()).days
    
    if days_until < 0: urgency = 4
    elif days_until <= 1: urgency = 3
    elif days_until <= 3: urgency = 2
    else: urgency = 1
    
    return priority_score * urgency
```

**AI Auto-Prioritize**
```python
def ai_auto_prioritize(tasks, user_role):
    """
    Algorithm: Score-based sorting
    Method: Calculate score for each task, sort descending
    
    Future: Replace with LLM-based prioritization
    Time Complexity: O(n log n) - sorting
    Space Complexity: O(n)
    """
    tasks_with_score = [
        (task, calculate_priority_score(task)) 
        for task in tasks
    ]
    sorted_tasks = sorted(tasks_with_score, key=lambda x: x[1], reverse=True)
    return [task for task, score in sorted_tasks]
```

**Task Allocation Optimization (PuLP)**
```python
def optimize_task_allocation(tasks, daily_limit=8):
    """
    Algorithm: Linear Programming
    Objective: Maximize Σ(priority_score × selected)
    Constraint: Σ(selected) ≤ daily_limit
    
    Library: PuLP (CBC solver)
    Time Complexity: Depends on solver (polynomial for LP)
    
    Variables: Binary (0/1) for each task
    """
    prob = LpProblem("Task_Allocation", LpMaximize)
    
    task_vars = {
        i: LpVariable(f"task_{i}", cat='Binary') 
        for i in range(len(tasks))
    }
    
    priority_values = {'High': 3, 'Medium': 2, 'Low': 1}
    
    # Objective function
    prob += lpSum([
        task_vars[i] * priority_values.get(task['priority'], 1) 
        for i, task in enumerate(tasks)
    ])
    
    # Constraint
    prob += lpSum([task_vars[i] for i in range(len(tasks))]) <= daily_limit
    
    prob.solve(PULP_CBC_CMD(msg=0))
    
    optimized = [
        task for i, task in enumerate(tasks) 
        if task_vars[i].varValue == 1
    ]
    
    return optimized
```

### 4. Data Processing Layer

#### Libraries Used
- **Pandas**: DataFrame operations, CSV/Excel handling
- **NumPy**: Numerical computations, array operations
- **Scikit-learn**: Machine learning predictions

#### Example: Trend Analysis
```python
def analyze_trend(history):
    """
    Uses linear regression for trend prediction
    """
    if len(history) < 2:
        return None
    
    X = np.arange(len(history)).reshape(-1, 1)
    y = np.array([h['progress'] for h in history])
    
    model = LinearRegression()
    model.fit(X, y)
    
    # Predict next week
    next_week = len(history)
    prediction = model.predict([[next_week]])[0]
    
    return prediction, model.coef_[0]  # prediction, slope
```

### 5. Visualization Layer

#### Matplotlib Configuration
```python
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

# Standard figure size
fig, ax = plt.subplots(figsize=(12, 6))

# Custom colors matching brand
colors = {
    'primary': '#667eea',
    'success': '#28a745',
    'warning': '#ffc107',
    'danger': '#dc3545'
}
```

#### Chart Types Used
1. **Bar Chart**: Progress per category
2. **Pie Chart**: Priority distribution
3. **Line Chart**: Trend analysis with confidence interval
4. **Heatmap**: Calendar view (simulated with bar chart)

### 6. Export Layer

#### PDF Generation
```python
from fpdf import FPDF

class PDFReport(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 16)
        self.cell(0, 10, 'Weekly Report', 0, 1, 'C')
    
    def chapter_title(self, title):
        self.set_font('Arial', 'B', 14)
        self.cell(0, 10, title, 0, 1)
```

#### Excel Generation
```python
import openpyxl

df.to_excel(
    'output.xlsx',
    sheet_name='Tasks',
    index=False,
    engine='openpyxl'
)
```

---

## Data Flow

### 1. Task Creation Flow

```
User Input (Form)
    ↓
Validation (Streamlit)
    ↓
Create Task Object
    ↓
Append to st.session_state.tasks
    ↓
Update History
    ↓
Rerun Streamlit
    ↓
Render Updated UI
```

### 2. AI Prioritization Flow

```
User Click "Auto-Prioritize"
    ↓
Get all tasks from session state
    ↓
For each task:
    Calculate priority score
    ↓
Sort tasks by score (descending)
    ↓
Display ranked list
    ↓
User reviews recommendations
```

### 3. Optimization Flow

```
User Set Daily Limit
    ↓
User Click "Optimize"
    ↓
Create LP problem
    ↓
Define variables (binary)
    ↓
Set objective (maximize priority)
    ↓
Add constraints (time limit)
    ↓
Solve with CBC
    ↓
Extract selected tasks
    ↓
Display recommendations
```

### 4. Export Flow

```
User Click "Export CSV"
    ↓
Convert tasks to DataFrame
    ↓
df.to_csv()
    ↓
Generate download button
    ↓
User clicks download
    ↓
Browser downloads file
```

---

## Technology Stack

### Frontend
- **Streamlit**: 1.31.0
  - Reason: Rapid development, Python-native
  - Trade-off: Less customization vs React

### Backend (Compute)
- **Python**: 3.11+
  - Reason: Rich ecosystem, data science libraries
  
### Data Processing
- **Pandas**: 2.2.0
  - Reason: DataFrame operations, CSV/Excel
- **NumPy**: 1.26.3
  - Reason: Numerical computations

### Visualization
- **Matplotlib**: 3.8.2
  - Reason: Flexible, publication-quality
- **Seaborn**: 0.13.1
  - Reason: Statistical graphics, easy styling

### Optimization
- **PuLP**: 2.8.0
  - Reason: Linear programming, CBC solver included

### Machine Learning
- **Scikit-learn**: 1.4.0
  - Reason: Regression, classification for predictions

### Document Generation
- **FPDF**: 1.7.2
  - Reason: Simple PDF creation
- **OpenPyXL**: 3.1.2
  - Reason: Excel file manipulation

---

## Design Patterns

### 1. Session State Pattern
**Pattern**: Singleton per session
**Purpose**: Maintain user data across interactions
**Implementation**: Streamlit session_state

### 2. Function-Based Architecture
**Pattern**: Functional programming
**Purpose**: Pure functions for calculations
**Benefits**: Testable, predictable

### 3. Lazy Loading
**Pattern**: Compute on demand
**Purpose**: Performance optimization
**Example**: Charts only render when tab is viewed

### 4. Template Method
**Pattern**: Report generation
**Purpose**: Consistent structure, flexible content
**Example**: PDF reports with customizable sections

### 5. Strategy Pattern (Future)
**Pattern**: Different AI algorithms
**Purpose**: Swap prioritization strategies
**Example**: Rule-based vs LLM-based

---

## Performance Considerations

### Current Optimizations

1. **Caching Ready**
```python
@st.cache_data
def expensive_computation(data):
    # Heavy processing
    return result
```

2. **Lazy Evaluation**
- Charts render only when tabs are active
- Data processing on-demand

3. **Efficient Data Structures**
- Lists for tasks (fast append)
- Dict for lookups (O(1))

### Bottlenecks (>1000 tasks)

1. **Rendering**: All tasks in Kanban view
   - Solution (future): Pagination, virtualization

2. **Computation**: Linear operations on all tasks
   - Solution (future): Indexing, database queries

3. **Memory**: Session state grows
   - Solution (future): Database with lazy loading

### Performance Targets

| Metric | Current | Target (v2.0) |
|--------|---------|---------------|
| Load time | < 2s | < 1s |
| Task creation | < 500ms | < 200ms |
| Chart render | < 1s | < 500ms |
| Export (100 tasks) | < 2s | < 1s |
| Max tasks | 500 | 10,000+ |

---

## Security Architecture

### Current State (v1.0)

**Security Level**: Basic (local development)

**Measures:**
1. No external dependencies (self-contained)
2. No API keys in code
3. Local file uploads only
4. Session isolation (Streamlit handles)

**Limitations:**
1. No authentication
2. No encryption
3. No audit logs
4. No rate limiting

### Future Security (v2.0+)

**Authentication**
```python
# OAuth 2.0 with JWT
from authlib.integrations.starlette_client import OAuth

oauth = OAuth()
oauth.register(
    'google',
    client_id='...',
    client_secret='...',
    server_metadata_url='...'
)
```

**Authorization**
```python
# Role-based access control
PERMISSIONS = {
    'admin': ['*'],
    'manager': ['read', 'write', 'delete'],
    'user': ['read', 'write']
}
```

**Data Encryption**
```python
# At rest: Database encryption
# In transit: HTTPS only
# Sensitive fields: Fernet encryption

from cryptography.fernet import Fernet

cipher = Fernet(key)
encrypted = cipher.encrypt(data.encode())
```

**Input Validation**
```python
from pydantic import BaseModel, validator

class TaskCreate(BaseModel):
    title: str
    priority: str
    
    @validator('title')
    def validate_title(cls, v):
        if len(v) < 3:
            raise ValueError('Title too short')
        return v
```

**Rate Limiting**
```python
from slowapi import Limiter

limiter = Limiter(key_func=get_remote_address)

@app.post("/tasks/")
@limiter.limit("10/minute")
async def create_task():
    pass
```

---

## Scalability Design

### Horizontal Scaling Path

**Current (v1.0)**: Single instance
```
Load Balancer
    ↓
Streamlit App (1 instance)
```

**Future (v2.0)**: Multiple instances
```
Load Balancer (nginx)
    ├→ Streamlit App 1
    ├→ Streamlit App 2
    └→ Streamlit App 3
    ↓
Shared Database (PostgreSQL)
Shared Cache (Redis)
```

### Database Scaling

**Partitioning Strategy**:
- By user_id (sharding)
- By date (archiving old data)

**Indexing**:
```sql
CREATE INDEX idx_tasks_user_status ON tasks(user_id, status);
CREATE INDEX idx_tasks_deadline ON tasks(deadline);
CREATE INDEX idx_tasks_priority ON tasks(priority);
```

**Caching Strategy**:
```python
# Redis cache for frequent queries
@cache_in_redis(ttl=300)  # 5 minutes
def get_user_tasks(user_id):
    return db.query(Task).filter_by(user_id=user_id).all()
```

### Queue System (Future)

For async operations:
```python
from celery import Celery

app = Celery('tasks', broker='redis://localhost:6379')

@app.task
def send_notification(task_id):
    # Send email/slack notification
    pass

@app.task
def generate_report(user_id):
    # Generate and email PDF report
    pass
```

---

## Future Architecture

### Microservices (v3.0+)

```
API Gateway
    ├→ Task Service (CRUD)
    ├→ Analytics Service (Metrics)
    ├→ AI Service (Prioritization)
    ├→ Notification Service (Email/Slack)
    └→ Integration Service (Calendar/Trello)

Each service:
- Independent deployment
- Own database
- REST/gRPC communication
- Event-driven (Kafka/RabbitMQ)
```

### Event-Driven Architecture

```python
# Task created event
event = {
    'type': 'task.created',
    'data': task,
    'timestamp': datetime.now(),
    'user_id': user.id
}

# Publish to message queue
publisher.publish('task.events', event)

# Subscribers
# - NotificationService: Send reminder
# - AnalyticsService: Update metrics
# - IntegrationService: Sync to calendar
```

### GraphQL API (Optional)

```graphql
type Query {
  tasks(filter: TaskFilter!): [Task!]!
  analytics(period: Period!): Analytics!
}

type Mutation {
  createTask(input: TaskInput!): Task!
  updateTask(id: ID!, input: TaskInput!): Task!
  deleteTask(id: ID!): Boolean!
}

type Subscription {
  taskUpdated(userId: ID!): Task!
}
```

---

## Monitoring & Observability (Future)

### Metrics Collection
```python
from prometheus_client import Counter, Histogram

task_created = Counter('tasks_created_total', 'Total tasks created')
request_latency = Histogram('request_latency_seconds', 'Request latency')

@task_created.count()
def create_task():
    pass
```

### Logging
```python
import structlog

log = structlog.get_logger()
log.info("task.created", task_id=task.id, user_id=user.id)
```

### Tracing
```python
from opentelemetry import trace

tracer = trace.get_tracer(__name__)

with tracer.start_as_current_span("create_task"):
    # Task creation logic
    pass
```

---

## Testing Strategy

### Unit Tests
```python
def test_calculate_progress():
    tasks = [
        {'status': 'Completed'},
        {'status': 'Pending'}
    ]
    progress, completed, pending = calculate_progress(tasks)
    assert progress == 50.0
    assert completed == 1
    assert pending == 1
```

### Integration Tests
```python
def test_task_creation_flow():
    # Create task
    # Verify in database
    # Check notifications sent
    pass
```

### End-to-End Tests
```python
from selenium import webdriver

def test_user_workflow():
    driver = webdriver.Chrome()
    driver.get('http://localhost:8501')
    # Simulate user actions
    # Verify outcomes
    driver.quit()
```

---

## Deployment Architecture

### Current (Single Server)
```
Ubuntu Server
    ├─ Nginx (Reverse Proxy)
    ├─ Streamlit App
    └─ Systemd (Process Manager)
```

### Future (Cloud)
```
Cloud Load Balancer
    ├→ Kubernetes Cluster
    │   ├─ Streamlit Pods (3 replicas)
    │   ├─ API Pods (5 replicas)
    │   └─ Worker Pods (2 replicas)
    ├→ PostgreSQL (Managed)
    ├→ Redis (Managed)
    └→ Object Storage (S3/GCS)
```

---

## Decision Log

### Why Streamlit?
**Decision**: Use Streamlit for frontend  
**Date**: 2026-01  
**Rationale**: 
- Rapid prototyping
- Python-native (data science friendly)
- Built-in components
- Easy deployment

**Trade-offs**:
- Less customization than React
- Session state challenges
- Scaling complexity

### Why PuLP?
**Decision**: Use PuLP for optimization  
**Date**: 2026-01  
**Rationale**:
- Open source
- CBC solver included
- Python API simple
- Good documentation

**Alternatives considered**:
- Google OR-Tools (more complex)
- Gurobi (commercial license)
- Custom implementation (reinventing wheel)

### Why Session State?
**Decision**: Use session state (v1.0)  
**Date**: 2026-01  
**Rationale**:
- Simplest implementation
- No database setup needed
- Fast development
- Works for MVP

**Future**: Database (v1.1.0)
- Persistence
- Multi-user
- Analytics
- Backup

---

## Conclusion

The architecture is designed for:
1. **Simplicity** (v1.0): Easy to understand and deploy
2. **Flexibility**: Clear migration path to complex architecture
3. **Performance**: Optimizations at every layer
4. **Scalability**: Future-proof design decisions

---

**Questions about architecture?**

📧 Email: aryhharyanto@proton.me  
📝 Subject: "Architecture Question: [Topic]"

Last updated: February 02, 2026
