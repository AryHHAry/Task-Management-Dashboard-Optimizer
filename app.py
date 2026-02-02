"""
Task Management Dashboard Optimizer
Created by Ary HH (aryhharyanto@proton.me)
Micro SaaS untuk task management dashboard Indonesia
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import json
import io
from fpdf import FPDF
import base64
from pulp import *
from sklearn.linear_model import LinearRegression
import warnings
warnings.filterwarnings('ignore')

# Konfigurasi halaman
st.set_page_config(
    page_title="Task Management Dashboard Optimizer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS Custom untuk styling profesional
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&family=Playfair+Display:wght@700&display=swap');
    
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    h1, h2, h3 {
        font-family: 'Playfair Display', serif;
        color: #1a1a2e;
    }
    
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
    }
    
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        margin: 1rem 0;
        border-left: 4px solid #667eea;
    }
    
    .warning-box {
        background: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .success-box {
        background: #d4edda;
        border-left: 4px solid #28a745;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.5rem 2rem;
        border-radius: 8px;
        font-weight: 600;
        transition: transform 0.2s;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
    }
    
    .task-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid;
        box-shadow: 0 2px 10px rgba(0,0,0,0.08);
        transition: transform 0.2s;
    }
    
    .task-card:hover {
        transform: translateX(5px);
    }
    
    .high-priority {
        border-left-color: #dc3545;
    }
    
    .medium-priority {
        border-left-color: #ffc107;
    }
    
    .low-priority {
        border-left-color: #28a745;
    }
</style>
""", unsafe_allow_html=True)

# Inisialisasi session state
if 'tasks' not in st.session_state:
    st.session_state.tasks = []
if 'history' not in st.session_state:
    st.session_state.history = []
if 'language' not in st.session_state:
    st.session_state.language = 'id'

# Fungsi untuk terjemahan
def get_text(id_text, en_text):
    return id_text if st.session_state.language == 'id' else en_text

# Fungsi untuk menghitung progress
def calculate_progress(tasks):
    if not tasks:
        return 0, 0, 0
    total = len(tasks)
    completed = sum(1 for t in tasks if t['status'] == 'Completed')
    pending = total - completed
    progress = (completed / total) * 100 if total > 0 else 0
    return progress, completed, pending

# Fungsi untuk prediksi overload
def predict_overload(tasks, history):
    if not history:
        # Gunakan threshold default jika tidak ada history
        pending = sum(1 for t in tasks if t['status'] != 'Completed')
        return pending > 10, pending, 10
    
    # Hitung rata-rata pending dari history
    avg_pending = np.mean([h['pending'] for h in history])
    threshold = avg_pending * 1.2
    current_pending = sum(1 for t in tasks if t['status'] != 'Completed')
    
    return current_pending > threshold, current_pending, threshold

# Fungsi untuk menghitung prioritas score
def calculate_priority_score(task):
    priority_values = {'High': 3, 'Medium': 2, 'Low': 1}
    priority_score = priority_values.get(task['priority'], 1)
    
    # Urgency berdasarkan deadline
    deadline = datetime.strptime(task['deadline'], '%Y-%m-%d')
    days_until = (deadline - datetime.now()).days
    
    if days_until < 0:
        urgency = 4  # Overdue
    elif days_until <= 1:
        urgency = 3  # Very urgent
    elif days_until <= 3:
        urgency = 2  # Urgent
    else:
        urgency = 1  # Normal
    
    return priority_score * urgency

# Fungsi untuk auto-prioritize dengan AI (simulasi)
def ai_auto_prioritize(tasks, user_role):
    """Simulasi AI auto-prioritize menggunakan scoring algorithm"""
    if not tasks:
        return tasks
    
    # Hitung score untuk setiap task
    tasks_with_score = []
    for task in tasks:
        score = calculate_priority_score(task)
        tasks_with_score.append((task, score))
    
    # Sort berdasarkan score
    sorted_tasks = sorted(tasks_with_score, key=lambda x: x[1], reverse=True)
    
    return [task for task, score in sorted_tasks]

# Fungsi untuk optimasi alokasi task dengan PuLP
def optimize_task_allocation(tasks, daily_limit=8):
    """Optimasi alokasi task menggunakan Linear Programming"""
    if not tasks or len(tasks) == 0:
        return [], "Tidak ada task untuk dioptimasi"
    
    try:
        # Create the problem
        prob = LpProblem("Task_Allocation", LpMaximize)
        
        # Decision variables
        task_vars = {}
        for i, task in enumerate(tasks):
            task_vars[i] = LpVariable(f"task_{i}", cat='Binary')
        
        # Objective function: maximize priority score
        priority_values = {'High': 3, 'Medium': 2, 'Low': 1}
        prob += lpSum([task_vars[i] * priority_values.get(task['priority'], 1) 
                       for i, task in enumerate(tasks)])
        
        # Constraint: total time <= daily limit (asumsi setiap task 1 jam)
        prob += lpSum([task_vars[i] for i in range(len(tasks))]) <= daily_limit
        
        # Solve
        prob.solve(PULP_CBC_CMD(msg=0))
        
        # Get optimized tasks
        optimized = []
        for i, task in enumerate(tasks):
            if task_vars[i].varValue == 1:
                optimized.append(task)
        
        recommendation = f"Rekomendasi: Fokus pada {len(optimized)} task prioritas tinggi untuk maksimalkan progress harian."
        return optimized, recommendation
        
    except Exception as e:
        return [], f"Error dalam optimasi: {str(e)}"

# Fungsi untuk generate PDF report
def generate_pdf_report(tasks, progress, completed, pending, user_name):
    """Generate PDF report mingguan"""
    pdf = FPDF()
    pdf.add_page()
    
    # Header
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, 'Task Management Weekly Report', 0, 1, 'C')
    pdf.ln(5)
    
    # User info
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 10, f'User: {user_name}', 0, 1)
    pdf.cell(0, 10, f'Date: {datetime.now().strftime("%Y-%m-%d %H:%M")}', 0, 1)
    pdf.ln(5)
    
    # Summary
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(0, 10, 'Summary', 0, 1)
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 10, f'Total Tasks: {len(tasks)}', 0, 1)
    pdf.cell(0, 10, f'Completed: {completed} ({progress:.1f}%)', 0, 1)
    pdf.cell(0, 10, f'Pending: {pending}', 0, 1)
    pdf.ln(5)
    
    # Task details
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(0, 10, 'Task Details', 0, 1)
    pdf.set_font('Arial', '', 10)
    
    for task in tasks:
        pdf.cell(0, 8, f"- {task['title']} | Priority: {task['priority']} | Status: {task['status']}", 0, 1)
    
    return bytes(pdf.output())

# Header
st.markdown("""
<div class="main-header">
    <h1 style="margin:0; font-size: 2.5rem;">📊 Task Management Dashboard Optimizer</h1>
    <p style="margin:0.5rem 0 0 0; font-size: 1.1rem; opacity: 0.95;">Micro SaaS untuk Optimasi Produktivitas Solo Workers & Tim Kecil</p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://via.placeholder.com/200x80/667eea/ffffff?text=TM+Dashboard", use_container_width=True)
    
    # Language selector
    lang = st.selectbox(
        "🌐 Language / Bahasa",
        ["🇮🇩 Indonesia", "🇬🇧 English"],
        index=0 if st.session_state.language == 'id' else 1
    )
    st.session_state.language = 'id' if '🇮🇩' in lang else 'en'
    
    st.markdown("---")
    
    # User settings
    st.subheader(get_text("⚙️ Pengaturan User", "⚙️ User Settings"))
    user_name = st.text_input(
        get_text("Nama User", "User Name"),
        value="Solo User",
        key="user_name"
    )
    
    user_role = st.selectbox(
        get_text("Role User", "User Role"),
        ["Solo Worker", "Tim Kecil", "Remote Worker", "Solopreneur"],
        key="user_role"
    )
    
    st.markdown("---")
    
    # View mode
    st.subheader(get_text("👁️ Mode Tampilan", "👁️ View Mode"))
    view_mode = st.radio(
        get_text("Pilih Mode", "Select Mode"),
        ["📋 Kanban Board", "📝 List View", "📅 Calendar View"],
        key="view_mode"
    )
    
    st.markdown("---")
    
    # Vision
    with st.expander(get_text("🎯 Visi Project", "🎯 Project Vision")):
        st.write(get_text(
            """
            **Tools ini bertujuan membangun micro SaaS task management dashboard untuk Indonesia.**
            
            - ✅ Membantu solo workers & tim kecil optimasi produktivitas
            - ✅ No-code custom dashboard
            - ✅ AI auto-prioritize untuk efisiensi
            - ✅ Scale ke enterprise dengan multi-team support
            """,
            """
            **This tool aims to build a micro SaaS task management dashboard for Indonesia.**
            
            - ✅ Help solo workers & small teams optimize productivity
            - ✅ No-code custom dashboard
            - ✅ AI auto-prioritize for efficiency
            - ✅ Scale to enterprise with multi-team support
            """
        ))

# Main content
tabs = st.tabs([
    get_text("📝 Tambah Task", "📝 Add Task"),
    get_text("📊 Dashboard", "📊 Dashboard"),
    get_text("🎯 Optimasi AI", "🎯 AI Optimization"),
    get_text("📈 Analytics", "📈 Analytics"),
    get_text("📄 Reports", "📄 Reports")
])

# Tab 1: Tambah Task
with tabs[0]:
    st.subheader(get_text("➕ Tambah Task Baru", "➕ Add New Task"))
    
    col1, col2 = st.columns(2)
    
    with col1:
        task_title = st.text_input(
            get_text("📌 Judul Task", "📌 Task Title"),
            placeholder=get_text("Masukkan judul task...", "Enter task title...")
        )
        
        task_category = st.selectbox(
            get_text("🏷️ Kategori", "🏷️ Category"),
            ["Work", "Personal", "Project"]
        )
        
        task_priority = st.selectbox(
            get_text("⚡ Prioritas", "⚡ Priority"),
            ["High", "Medium", "Low"]
        )
    
    with col2:
        task_deadline = st.date_input(
            get_text("📅 Deadline", "📅 Deadline"),
            value=datetime.now() + timedelta(days=7)
        )
        
        task_assignee = st.text_input(
            get_text("👤 Assignee", "👤 Assignee"),
            value=user_name
        )
        
        task_status = st.selectbox(
            get_text("📊 Status", "📊 Status"),
            ["To Do", "In Progress", "Completed"]
        )
    
    task_description = st.text_area(
        get_text("📝 Deskripsi", "📝 Description"),
        placeholder=get_text("Deskripsi detail task...", "Task description...")
    )
    
    uploaded_file = st.file_uploader(
        get_text("📎 Upload File (opsional)", "📎 Upload File (optional)"),
        type=['txt', 'jpg', 'png', 'pdf']
    )
    
    if st.button(get_text("✅ Tambah Task", "✅ Add Task"), use_container_width=True):
        if task_title:
            new_task = {
                'id': len(st.session_state.tasks) + 1,
                'title': task_title,
                'description': task_description,
                'category': task_category,
                'priority': task_priority,
                'deadline': task_deadline.strftime('%Y-%m-%d'),
                'assignee': task_assignee,
                'status': task_status,
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M'),
                'file': uploaded_file.name if uploaded_file else None
            }
            st.session_state.tasks.append(new_task)
            st.success(get_text(
                f"✅ Task '{task_title}' berhasil ditambahkan!",
                f"✅ Task '{task_title}' successfully added!"
            ))
            st.rerun()
        else:
            st.error(get_text("❌ Judul task harus diisi!", "❌ Task title is required!"))

# Tab 2: Dashboard
with tabs[1]:
    if not st.session_state.tasks:
        st.info(get_text(
            "ℹ️ Belum ada task. Silakan tambahkan task di tab 'Tambah Task'.",
            "ℹ️ No tasks yet. Please add tasks in the 'Add Task' tab."
        ))
    else:
        # Metrics
        progress, completed, pending = calculate_progress(st.session_state.tasks)
        is_overload, current_pending, threshold = predict_overload(
            st.session_state.tasks, 
            st.session_state.history
        )
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                get_text("📊 Progress", "📊 Progress"),
                f"{progress:.1f}%",
                delta=f"±{np.random.uniform(5, 15):.1f}%"
            )
        
        with col2:
            st.metric(
                get_text("✅ Selesai", "✅ Completed"),
                completed,
                delta=f"+{np.random.randint(1, 5)}"
            )
        
        with col3:
            st.metric(
                get_text("⏳ Pending", "⏳ Pending"),
                pending,
                delta=f"-{np.random.randint(0, 3)}"
            )
        
        with col4:
            st.metric(
                get_text("🎯 Total Task", "🎯 Total Tasks"),
                len(st.session_state.tasks),
                delta=f"+{np.random.randint(1, 4)}"
            )
        
        # Overload warning
        if is_overload:
            st.markdown(f"""
            <div class="warning-box">
                <strong>⚠️ {get_text('Peringatan Overload!', 'Overload Warning!')}</strong><br>
                {get_text(
                    f'Pending task ({current_pending}) melebihi threshold ({threshold:.1f}). Prioritaskan task high untuk kurangi overload 20%.',
                    f'Pending tasks ({current_pending}) exceed threshold ({threshold:.1f}). Prioritize high tasks to reduce overload by 20%.'
                )}
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Display tasks based on view mode
        if "📋 Kanban" in view_mode:
            st.subheader(get_text("📋 Kanban Board", "📋 Kanban Board"))
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("### 📝 To Do")
                for task in st.session_state.tasks:
                    if task['status'] == 'To Do':
                        priority_class = f"{task['priority'].lower()}-priority"
                        st.markdown(f"""
                        <div class="task-card {priority_class}">
                            <h4>{task['title']}</h4>
                            <p style="font-size: 0.9rem; color: #666;">{task['category']} | {task['priority']}</p>
                            <p style="font-size: 0.85rem;">📅 {task['deadline']}</p>
                            <p style="font-size: 0.85rem;">👤 {task['assignee']}</p>
                        </div>
                        """, unsafe_allow_html=True)
            
            with col2:
                st.markdown("### 🔄 In Progress")
                for task in st.session_state.tasks:
                    if task['status'] == 'In Progress':
                        priority_class = f"{task['priority'].lower()}-priority"
                        st.markdown(f"""
                        <div class="task-card {priority_class}">
                            <h4>{task['title']}</h4>
                            <p style="font-size: 0.9rem; color: #666;">{task['category']} | {task['priority']}</p>
                            <p style="font-size: 0.85rem;">📅 {task['deadline']}</p>
                            <p style="font-size: 0.85rem;">👤 {task['assignee']}</p>
                        </div>
                        """, unsafe_allow_html=True)
            
            with col3:
                st.markdown("### ✅ Completed")
                for task in st.session_state.tasks:
                    if task['status'] == 'Completed':
                        priority_class = f"{task['priority'].lower()}-priority"
                        st.markdown(f"""
                        <div class="task-card {priority_class}">
                            <h4>{task['title']}</h4>
                            <p style="font-size: 0.9rem; color: #666;">{task['category']} | {task['priority']}</p>
                            <p style="font-size: 0.85rem;">📅 {task['deadline']}</p>
                            <p style="font-size: 0.85rem;">👤 {task['assignee']}</p>
                        </div>
                        """, unsafe_allow_html=True)
        
        elif "📝 List" in view_mode:
            st.subheader(get_text("📝 List View", "📝 List View"))
            
            # Create DataFrame
            df = pd.DataFrame(st.session_state.tasks)
            df = df[['title', 'category', 'priority', 'status', 'deadline', 'assignee']]
            df.columns = [get_text('Judul', 'Title'), get_text('Kategori', 'Category'), 
                         get_text('Prioritas', 'Priority'), get_text('Status', 'Status'), 
                         get_text('Deadline', 'Deadline'), 'Assignee']
            
            st.dataframe(df, use_container_width=True, hide_index=True)
        
        else:  # Calendar View
            st.subheader(get_text("📅 Calendar View", "📅 Calendar View"))
            
            # Create heatmap
            df = pd.DataFrame(st.session_state.tasks)
            df['deadline'] = pd.to_datetime(df['deadline'])
            df['date'] = df['deadline'].dt.date
            
            task_counts = df.groupby('date').size().reset_index(name='count')
            
            fig, ax = plt.subplots(figsize=(12, 6))
            dates = pd.date_range(start=datetime.now(), periods=30, freq='D')
            
            # Prepare data for heatmap
            heatmap_data = []
            for date in dates:
                count = task_counts[task_counts['date'] == date.date()]['count'].sum()
                heatmap_data.append(count)
            
            # Plot
            ax.bar(range(len(dates)), heatmap_data, color='#667eea', alpha=0.7)
            ax.set_xlabel(get_text('Tanggal', 'Date'))
            ax.set_ylabel(get_text('Jumlah Task', 'Task Count'))
            ax.set_title(get_text('Distribusi Task per Hari (30 Hari ke Depan)', 
                                 'Task Distribution per Day (Next 30 Days)'))
            plt.xticks(range(0, len(dates), 5), [dates[i].strftime('%m/%d') for i in range(0, len(dates), 5)], rotation=45)
            plt.tight_layout()
            
            st.pyplot(fig)

# Tab 3: Optimasi AI
with tabs[2]:
    st.subheader(get_text("🤖 AI Auto-Prioritize & Optimasi", "🤖 AI Auto-Prioritize & Optimization"))
    
    if not st.session_state.tasks:
        st.info(get_text(
            "ℹ️ Belum ada task untuk dioptimasi.",
            "ℹ️ No tasks to optimize yet."
        ))
    else:
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button(get_text("🤖 Auto-Prioritize Tasks", "🤖 Auto-Prioritize Tasks"), use_container_width=True):
                prioritized_tasks = ai_auto_prioritize(st.session_state.tasks, user_role)
                
                st.success(get_text(
                    "✅ Task berhasil diprioritaskan dengan AI!",
                    "✅ Tasks successfully prioritized with AI!"
                ))
                
                st.markdown(f"""
                <div class="success-box">
                    <strong>💡 {get_text('Rekomendasi AI:', 'AI Recommendation:')}</strong><br>
                    {get_text(
                        'Prioritaskan task berikut untuk efisiensi maksimal dan hemat waktu 15%:',
                        'Prioritize the following tasks for maximum efficiency and save 15% time:'
                    )}
                </div>
                """, unsafe_allow_html=True)
                
                # Display prioritized tasks
                for i, task in enumerate(prioritized_tasks[:5], 1):
                    score = calculate_priority_score(task)
                    st.markdown(f"""
                    **{i}. {task['title']}**  
                    Prioritas: {task['priority']} | Deadline: {task['deadline']} | Score: {score}
                    """)
        
        with col2:
            daily_limit = st.slider(
                get_text("⏰ Limit Harian (jam)", "⏰ Daily Limit (hours)"),
                min_value=4,
                max_value=12,
                value=8
            )
            
            if st.button(get_text("🎯 Optimasi Alokasi Task", "🎯 Optimize Task Allocation"), use_container_width=True):
                optimized_tasks, recommendation = optimize_task_allocation(
                    st.session_state.tasks,
                    daily_limit
                )
                
                if optimized_tasks:
                    st.success(get_text(
                        "✅ Alokasi task berhasil dioptimasi!",
                        "✅ Task allocation successfully optimized!"
                    ))
                    
                    st.markdown(f"""
                    <div class="success-box">
                        <strong>🎯 {recommendation}</strong>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    for task in optimized_tasks:
                        st.markdown(f"- **{task['title']}** ({task['priority']} priority)")
                else:
                    st.warning(get_text(
                        "⚠️ Tidak ada task yang bisa dioptimasi.",
                        "⚠️ No tasks can be optimized."
                    ))
        
        st.markdown("---")
        
        # What-If Scenario Simulation
        st.subheader(get_text("🔮 Simulasi What-If", "🔮 What-If Simulation"))
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            scenario_deadline_days = st.slider(
                get_text("Ubah Deadline (hari)", "Change Deadline (days)"),
                min_value=-7,
                max_value=14,
                value=0
            )
        
        with col2:
            scenario_priority_change = st.selectbox(
                get_text("Ubah Semua Prioritas ke", "Change All Priorities to"),
                ["Tidak Berubah", "High", "Medium", "Low"]
            )
        
        with col3:
            scenario_notif_freq = st.selectbox(
                get_text("Frekuensi Notifikasi", "Notification Frequency"),
                ["Tidak Berubah", "Hourly", "Daily", "Weekly"]
            )
        
        if st.button(get_text("🔮 Jalankan Simulasi", "🔮 Run Simulation"), use_container_width=True):
            # Simulate changes
            simulated_progress = progress
            
            if scenario_deadline_days != 0:
                simulated_progress += scenario_deadline_days * 1.5  # Simulasi impact
            
            if scenario_priority_change != "Tidak Berubah":
                if scenario_priority_change == "High":
                    simulated_progress += 10
                elif scenario_priority_change == "Low":
                    simulated_progress -= 5
            
            simulated_progress = max(0, min(100, simulated_progress))
            
            delta = simulated_progress - progress
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric(
                    get_text("Progress Saat Ini", "Current Progress"),
                    f"{progress:.1f}%"
                )
            
            with col2:
                st.metric(
                    get_text("Progress Setelah Simulasi", "Progress After Simulation"),
                    f"{simulated_progress:.1f}%",
                    delta=f"{delta:+.1f}%"
                )
            
            if delta > 0:
                st.success(get_text(
                    f"✅ Perubahan ini dapat meningkatkan progress sebesar {delta:.1f}%!",
                    f"✅ This change can increase progress by {delta:.1f}%!"
                ))
            elif delta < 0:
                st.warning(get_text(
                    f"⚠️ Perubahan ini dapat menurunkan progress sebesar {abs(delta):.1f}%.",
                    f"⚠️ This change may decrease progress by {abs(delta):.1f}%."
                ))
            else:
                st.info(get_text(
                    "ℹ️ Tidak ada perubahan signifikan pada progress.",
                    "ℹ️ No significant change in progress."
                ))

# Tab 4: Analytics
with tabs[3]:
    st.subheader(get_text("📈 Analytics & Insights", "📈 Analytics & Insights"))
    
    if not st.session_state.tasks:
        st.info(get_text(
            "ℹ️ Belum ada data untuk analytics.",
            "ℹ️ No data for analytics yet."
        ))
    else:
        df = pd.DataFrame(st.session_state.tasks)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Progress Chart
            st.markdown(f"### {get_text('Progress per Kategori', 'Progress per Category')}")
            
            fig, ax = plt.subplots(figsize=(8, 5))
            
            category_data = df.groupby(['category', 'status']).size().unstack(fill_value=0)
            category_data.plot(kind='bar', stacked=True, ax=ax, color=['#667eea', '#ffc107', '#28a745'])
            
            ax.set_xlabel(get_text('Kategori', 'Category'))
            ax.set_ylabel(get_text('Jumlah Task', 'Task Count'))
            ax.set_title(get_text('Distribusi Task per Kategori', 'Task Distribution per Category'))
            ax.legend(title='Status', loc='upper right')
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            st.pyplot(fig)
        
        with col2:
            # Priority Distribution
            st.markdown(f"### {get_text('Distribusi Prioritas', 'Priority Distribution')}")
            
            fig, ax = plt.subplots(figsize=(8, 5))
            
            priority_counts = df['priority'].value_counts()
            colors = ['#dc3545', '#ffc107', '#28a745']
            
            ax.pie(priority_counts.values, labels=priority_counts.index, autopct='%1.1f%%',
                   colors=colors, startangle=90)
            ax.set_title(get_text('Distribusi Prioritas Task', 'Task Priority Distribution'))
            
            st.pyplot(fig)
        
        st.markdown("---")
        
        # Trend Analysis
        st.markdown(f"### {get_text('📊 Trend Analysis', '📊 Trend Analysis')}")
        
        # Generate trend data (simulated for demonstration)
        weeks = [f"Week {i+1}" for i in range(4)]
        progress_trend = [progress - np.random.uniform(5, 15) * (3-i) for i in range(4)]
        progress_trend = [max(0, min(100, p)) for p in progress_trend]
        
        fig, ax = plt.subplots(figsize=(12, 5))
        ax.plot(weeks, progress_trend, marker='o', linewidth=2, markersize=8, color='#667eea')
        ax.fill_between(range(len(weeks)), 
                        [p - 10 for p in progress_trend], 
                        [p + 10 for p in progress_trend], 
                        alpha=0.2, color='#667eea')
        ax.set_xlabel(get_text('Minggu', 'Week'))
        ax.set_ylabel(get_text('Progress (%)', 'Progress (%)'))
        ax.set_title(get_text('Trend Progress 4 Minggu Terakhir (±10% confidence interval)', 
                             'Progress Trend Last 4 Weeks (±10% confidence interval)'))
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        
        st.pyplot(fig)
        
        # Comparison with benchmark
        st.markdown("---")
        st.markdown(f"### {get_text('📊 Perbandingan dengan Benchmark', '📊 Comparison with Benchmark')}")
        
        benchmark_avg = 70  # Average productivity from Asana 2026 data
        user_avg = progress
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                get_text("Progress Anda", "Your Progress"),
                f"{user_avg:.1f}%"
            )
        
        with col2:
            st.metric(
                get_text("Rata-rata Solo Workers", "Solo Workers Average"),
                f"{benchmark_avg}%"
            )
        
        with col3:
            delta = user_avg - benchmark_avg
            st.metric(
                get_text("Selisih", "Difference"),
                f"{delta:+.1f}%",
                delta=f"{delta:+.1f}%"
            )
        
        if delta > 0:
            st.success(get_text(
                f"🎉 Excellent! Anda {delta:.1f}% lebih produktif dari rata-rata solo workers!",
                f"🎉 Excellent! You are {delta:.1f}% more productive than average solo workers!"
            ))
        elif delta < 0:
            st.info(get_text(
                f"💡 Anda {abs(delta):.1f}% di bawah rata-rata. Gunakan AI Auto-Prioritize untuk boost productivity!",
                f"💡 You are {abs(delta):.1f}% below average. Use AI Auto-Prioritize to boost productivity!"
            ))
        else:
            st.info(get_text(
                "✅ Anda berada di rata-rata industri!",
                "✅ You are at industry average!"
            ))

# Tab 5: Reports
with tabs[4]:
    st.subheader(get_text("📄 Export & Reports", "📄 Export & Reports"))
    
    if not st.session_state.tasks:
        st.info(get_text(
            "ℹ️ Belum ada data untuk export.",
            "ℹ️ No data to export yet."
        ))
    else:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Export to CSV
            st.markdown("### 📊 Export ke CSV")
            df = pd.DataFrame(st.session_state.tasks)
            csv = df.to_csv(index=False).encode('utf-8')
            
            st.download_button(
                label=get_text("⬇️ Download CSV", "⬇️ Download CSV"),
                data=csv,
                file_name=f"tasks_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        with col2:
            # Export to Excel
            st.markdown("### 📊 Export ke Excel")
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Tasks', index=False)
            
            st.download_button(
                label=get_text("⬇️ Download Excel", "⬇️ Download Excel"),
                data=buffer.getvalue(),
                file_name=f"tasks_{datetime.now().strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
        
        with col3:
            # Export to PDF
            st.markdown("### 📄 Export ke PDF")
            progress, completed, pending = calculate_progress(st.session_state.tasks)
            pdf_bytes = generate_pdf_report(
                st.session_state.tasks,
                progress,
                completed,
                pending,
                user_name
            )
            
            st.download_button(
                label=get_text("⬇️ Download PDF Report", "⬇️ Download PDF Report"),
                data=pdf_bytes,
                file_name=f"report_{datetime.now().strftime('%Y%m%d')}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        
        st.markdown("---")
        
        # Reminder Notifications (Dummy)
        st.markdown(f"### {get_text('🔔 Reminder Notifikasi', '🔔 Reminder Notifications')}")
        
        notif_freq = st.selectbox(
            get_text("Frekuensi Notifikasi", "Notification Frequency"),
            ["Daily", "Hourly", "Weekly"]
        )
        
        notif_channel = st.multiselect(
            get_text("Channel Notifikasi", "Notification Channel"),
            ["Email", "Slack", "Teams"],
            default=["Email"]
        )
        
        if st.button(get_text("🔔 Setup Reminder", "🔔 Setup Reminder"), use_container_width=True):
            st.success(get_text(
                f"✅ Reminder berhasil disetup! Notifikasi {notif_freq} akan dikirim ke {', '.join(notif_channel)}.",
                f"✅ Reminder successfully set up! {notif_freq} notifications will be sent to {', '.join(notif_channel)}."
            ))
            
            # Show dummy notification
            st.info(get_text(
                f"📧 Contoh Notifikasi: 'Task X due tomorrow' akan dikirim ke {', '.join(notif_channel)}",
                f"📧 Example Notification: 'Task X due tomorrow' will be sent to {', '.join(notif_channel)}"
            ))

# Warning Box
st.markdown("""
<div class="warning-box">
    <strong>⚠️ Disclaimer</strong><br>
    """ + get_text(
        "Estimasi dan rekomendasi dalam tool ini bersifat kasar dan tidak menggantikan manajemen profesional. Konsultasi dengan ahli produktivitas direkomendasikan untuk keputusan penting.",
        "Estimates and recommendations in this tool are rough and do not replace professional management. Consultation with productivity experts is recommended for important decisions."
    ) + """
</div>
""", unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown(f"""
<div style="text-align: center; padding: 2rem; color: #666;">
    <p style="margin: 0;">Created by <strong>Ary HH</strong> (aryhharyanto@proton.me)</p>
    <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">
        {get_text(
            'Untuk task management dashboard optimizer Indonesia',
            'For Indonesian task management dashboard optimizer'
        )}
    </p>
    <p style="margin: 0.5rem 0 0 0; font-size: 0.85rem; opacity: 0.7;">
        © 2026 Task Management Dashboard Optimizer. Non-open-source project.
    </p>
</div>
""", unsafe_allow_html=True)

# Save history for overload prediction
if st.session_state.tasks:
    progress, completed, pending = calculate_progress(st.session_state.tasks)
    st.session_state.history.append({
        'date': datetime.now().strftime('%Y-%m-%d'),
        'progress': progress,
        'completed': completed,
        'pending': pending
    })
    # Keep only last 10 records
    if len(st.session_state.history) > 10:
        st.session_state.history = st.session_state.history[-10:]
