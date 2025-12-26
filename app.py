"""
TGSPDCL AI Voice Agent - Operations Dashboard
==============================================
Technical monitoring dashboard for developers, DevOps, and AI team.

Features:
- AI Quality monitoring (STT, NLU, TTS metrics)
- System Health monitoring (GPU, services, infrastructure)
- Agent Handoffs queue management
- Analytics and reporting with exports
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import json
import io

# =============================================================================
# PAGE CONFIGURATION
# =============================================================================
st.set_page_config(
    page_title="TGSPDCL Operations Dashboard",
    page_icon="🔧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============================================================================
# CUSTOM CSS STYLING
# =============================================================================
st.markdown("""
<style>
    /* Main container */
    .main .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
        max-width: 100%;
    }
    
    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #1E293B 0%, #334155 100%);
        border-radius: 12px;
        padding: 20px;
        border: 1px solid #475569;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3);
    }
    
    .metric-value {
        font-size: 36px;
        font-weight: 700;
        color: #3B82F6;
        line-height: 1.2;
    }
    
    .metric-label {
        font-size: 12px;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 6px;
    }
    
    /* Status indicators */
    .status-healthy {
        background: #10B981;
        color: white;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
    }
    
    .status-warning {
        background: #F59E0B;
        color: white;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
    }
    
    .status-error {
        background: #EF4444;
        color: white;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
    }
    
    /* Section headers */
    .section-header {
        font-size: 18px;
        font-weight: 600;
        color: #F1F5F9;
        margin-bottom: 16px;
        padding-bottom: 8px;
        border-bottom: 2px solid #3B82F6;
    }
    
    /* Handoff cards */
    .handoff-card {
        background: #1E293B;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
        border-left: 4px solid #3B82F6;
    }
    
    .handoff-card.priority-high {
        border-left-color: #EF4444;
    }
    
    .handoff-card.priority-normal {
        border-left-color: #F59E0B;
    }
    
    /* Log viewer */
    .log-viewer {
        background: #0F172A;
        border-radius: 8px;
        padding: 12px;
        font-family: 'Courier New', monospace;
        font-size: 12px;
        color: #10B981;
        max-height: 200px;
        overflow-y: auto;
    }
    
    /* Service grid */
    .service-card {
        background: #1E293B;
        border-radius: 8px;
        padding: 16px;
        text-align: center;
        border: 1px solid #334155;
    }
    
    .service-card.healthy {
        border-color: #10B981;
    }
    
    .service-card.warning {
        border-color: #F59E0B;
    }
    
    .service-card.error {
        border-color: #EF4444;
    }
    
    /* Progress bars */
    .gpu-bar {
        background: #334155;
        border-radius: 4px;
        height: 24px;
        overflow: hidden;
        margin: 8px 0;
    }
    
    .gpu-fill {
        height: 100%;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-size: 12px;
        font-weight: 600;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: #1E293B;
        border-radius: 8px;
        padding: 12px 20px;
        color: #94A3B8;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #3B82F6;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# =============================================================================
# MOCK DATA GENERATORS
# =============================================================================

def get_ai_quality_metrics():
    """Generate AI quality metrics."""
    return {
        'stt_accuracy': {
            'overall': random.uniform(86, 92),
            'telugu': random.uniform(84, 90),
            'hindi': random.uniform(85, 91),
            'english': random.uniform(90, 96)
        },
        'intent_accuracy': random.uniform(88, 94),
        'entity_extraction_accuracy': random.uniform(82, 90),
        'nlu_confidence_avg': random.uniform(0.78, 0.92),
        'low_confidence_calls': random.randint(50, 150),
        'hallucination_rate': random.uniform(0.5, 2.5),
        'tts_mos_score': random.uniform(3.8, 4.4)
    }

def get_latency_metrics():
    """Generate latency breakdown data."""
    return {
        'vad': random.uniform(80, 150),
        'stt': random.uniform(350, 550),
        'llm_ttft': random.uniform(400, 800),
        'llm_full': random.uniform(600, 1200),
        'tts': random.uniform(200, 350),
        'total_p95': random.uniform(1400, 2200),
        'total_p50': random.uniform(1000, 1500)
    }

def get_error_breakdown():
    """Generate error breakdown data."""
    errors = [
        ('STT - Feeder name mishear', random.randint(80, 150), 'Add hotwords for feeder names', '↓ 12%'),
        ('CRM API 5xx errors', random.randint(40, 80), 'Implement retry with backoff', '↑ 5%'),
        ('Address slot missing', random.randint(30, 60), 'Add clarifier for landmarks', '↓ 8%'),
        ('Intent confusion: bill vs payment', random.randint(25, 50), 'Add training examples', '↓ 15%'),
        ('TTS audio cutoff', random.randint(15, 35), 'Increase buffer size', 'NEW'),
        ('LLM timeout', random.randint(10, 25), 'Scale GPU pool', '↓ 20%')
    ]
    return pd.DataFrame(errors, columns=['Error Type', 'Count', 'Recommended Action', 'Trend'])

def get_system_health():
    """Generate system health metrics."""
    return {
        'services': [
            {'name': 'FreeSWITCH', 'status': random.choice(['healthy', 'healthy', 'healthy', 'warning']), 'uptime': '99.98%', 'last_restart': '3 days ago'},
            {'name': 'STT-GPU Pool', 'status': random.choice(['healthy', 'healthy', 'warning']), 'uptime': '99.95%', 'last_restart': '5 days ago'},
            {'name': 'LLM-GPU Pool', 'status': random.choice(['healthy', 'healthy', 'healthy']), 'uptime': '99.99%', 'last_restart': '7 days ago'},
            {'name': 'TTS-GPU Pool', 'status': random.choice(['healthy', 'healthy', 'healthy']), 'uptime': '99.97%', 'last_restart': '4 days ago'},
            {'name': 'Redis Cluster', 'status': 'healthy', 'uptime': '99.99%', 'last_restart': '14 days ago'},
            {'name': 'PostgreSQL', 'status': 'healthy', 'uptime': '99.99%', 'last_restart': '21 days ago'}
        ],
        'gpu_pools': {
            'stt': {'utilization': random.uniform(55, 85), 'memory': random.uniform(60, 80), 'temperature': random.randint(55, 72)},
            'llm': {'utilization': random.uniform(70, 95), 'memory': random.uniform(75, 92), 'temperature': random.randint(62, 78)},
            'tts': {'utilization': random.uniform(40, 65), 'memory': random.uniform(45, 65), 'temperature': random.randint(50, 65)}
        },
        'infrastructure': {
            'cpu_avg': random.uniform(35, 65),
            'ram_used': random.uniform(55, 80),
            'disk_used': random.uniform(40, 60),
            'network_in': random.uniform(100, 300),
            'network_out': random.uniform(150, 400)
        }
    }

def get_agent_handoffs():
    """Generate agent handoff queue data."""
    reasons = ['Low confidence', 'User request', 'Complex query', 'VIP customer', 'Billing dispute', 'Technical issue']
    languages = ['Telugu', 'Hindi', 'English']
    intents = ['Outage Status', 'Bill Inquiry', 'Complaint', 'New Connection', 'Payment Issue']
    priorities = ['critical', 'high', 'normal']
    
    handoffs = []
    for i in range(random.randint(8, 15)):
        priority = random.choices(priorities, weights=[0.1, 0.3, 0.6])[0]
        handoffs.append({
            'id': f'HO-{random.randint(8000, 9999)}',
            'time': (datetime.now() - timedelta(minutes=random.randint(1, 30))).strftime('%H:%M'),
            'wait_time': f'{random.randint(1, 15)} min',
            'reason': random.choice(reasons),
            'language': random.choice(languages),
            'intent': random.choice(intents),
            'priority': priority,
            'consumer_id': f'****{random.randint(1000, 9999)}',
            'phone': f'+91****{random.randint(1000, 9999)}',
            'confidence': random.uniform(0.35, 0.65),
            'transcript_preview': random.choice([
                'నా ఫీడర్ పేరు నాగోల్... (feeder name unclear)',
                'बिल बहुत ज्यादा आया है... (high bill complaint)',
                'The reading seems incorrect...',
                'నేను కంప్లయింట్ రిజిస్టర్ చేయాలి...'
            ])
        })
    
    return sorted(handoffs, key=lambda x: {'critical': 0, 'high': 1, 'normal': 2}[x['priority']])

def get_historical_analytics(days=7):
    """Generate historical analytics data."""
    dates = [(datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(days-1, -1, -1)]
    
    data = []
    for date in dates:
        total = random.randint(5500, 7500)
        contained = int(total * random.uniform(0.68, 0.78))
        
        data.append({
            'Date': date,
            'Total Calls': total,
            'AI Resolved': contained,
            'Escalated': total - contained,
            'Containment Rate': (contained / total) * 100,
            'Avg Handle Time': random.uniform(5, 8),
            'STT Accuracy': random.uniform(86, 92),
            'Intent Accuracy': random.uniform(88, 94),
            'P95 Latency': random.uniform(1400, 2000),
            'Error Rate': random.uniform(1, 4)
        })
    
    return pd.DataFrame(data)

def get_hourly_metrics(metric='calls'):
    """Generate hourly breakdown of a metric."""
    hours = list(range(24))
    current_hour = datetime.now().hour
    
    data = []
    for h in hours:
        if h <= current_hour:
            if metric == 'calls':
                value = random.randint(150, 400) if 9 <= h <= 18 else random.randint(30, 100)
            elif metric == 'latency':
                value = random.uniform(1200, 1800) if 9 <= h <= 18 else random.uniform(1000, 1400)
            elif metric == 'errors':
                value = random.randint(5, 25) if 9 <= h <= 18 else random.randint(1, 10)
            else:
                value = 0
        else:
            value = None
        
        data.append({'Hour': f'{h:02d}:00', 'Value': value})
    
    return pd.DataFrame(data)

# =============================================================================
# UI COMPONENTS
# =============================================================================

def render_metric_card(label, value, suffix="", color="#3B82F6"):
    """Render a metric card."""
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value" style="color: {color};">{value}{suffix}</div>
        </div>
    """, unsafe_allow_html=True)

def render_status_badge(status):
    """Render a status badge."""
    status_class = f"status-{status}"
    status_text = status.upper()
    return f'<span class="{status_class}">{status_text}</span>'

def render_gpu_bar(label, utilization, color="#3B82F6"):
    """Render a GPU utilization bar."""
    if utilization > 90:
        color = "#EF4444"
    elif utilization > 75:
        color = "#F59E0B"
    else:
        color = "#10B981"
    
    st.markdown(f"""
        <div style="margin-bottom: 12px;">
            <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                <span style="color: #94A3B8; font-size: 12px;">{label}</span>
                <span style="color: #F1F5F9; font-weight: 600;">{utilization:.1f}%</span>
            </div>
            <div class="gpu-bar">
                <div class="gpu-fill" style="width: {utilization}%; background: {color};">
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

def create_waterfall_chart(latency_data):
    """Create a latency waterfall chart."""
    components = ['VAD', 'STT', 'LLM (TTFT)', 'TTS']
    values = [latency_data['vad'], latency_data['stt'], latency_data['llm_ttft'], latency_data['tts']]
    cumulative = [sum(values[:i+1]) for i in range(len(values))]
    
    fig = go.Figure()
    
    colors = ['#10B981', '#3B82F6', '#F59E0B', '#8B5CF6']
    
    for i, (comp, val) in enumerate(zip(components, values)):
        fig.add_trace(go.Bar(
            x=[comp],
            y=[val],
            name=comp,
            marker_color=colors[i],
            text=[f'{val:.0f}ms'],
            textposition='inside',
            textfont={'color': 'white', 'size': 12}
        ))
    
    # Add P95 line
    fig.add_hline(y=2000, line_dash="dash", line_color="#EF4444", 
                  annotation_text="Target P95: 2000ms", annotation_position="right")
    
    fig.update_layout(
        title=dict(text="Latency Breakdown (P95)", font=dict(size=16, color='#F1F5F9')),
        height=300,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis={'color': '#94A3B8', 'showgrid': False},
        yaxis={'color': '#94A3B8', 'showgrid': True, 'gridcolor': '#334155', 'title': 'Milliseconds'},
        showlegend=False,
        font={'color': '#F1F5F9'}
    )
    
    return fig

def create_accuracy_chart(accuracy_data):
    """Create accuracy by language chart."""
    languages = ['Telugu', 'Hindi', 'English', 'Overall']
    values = [
        accuracy_data['telugu'],
        accuracy_data['hindi'],
        accuracy_data['english'],
        accuracy_data['overall']
    ]
    
    colors = ['#F59E0B', '#3B82F6', '#10B981', '#8B5CF6']
    
    fig = go.Figure(data=[go.Bar(
        y=languages,
        x=values,
        orientation='h',
        marker_color=colors,
        text=[f'{v:.1f}%' for v in values],
        textposition='inside',
        textfont={'color': 'white', 'size': 14}
    )])
    
    # Add target line
    fig.add_vline(x=85, line_dash="dash", line_color="#EF4444",
                  annotation_text="Target: 85%", annotation_position="top")
    
    fig.update_layout(
        title=dict(text="STT Accuracy by Language", font=dict(size=16, color='#F1F5F9')),
        height=250,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis={'color': '#94A3B8', 'showgrid': True, 'gridcolor': '#334155', 'range': [70, 100]},
        yaxis={'color': '#94A3B8', 'showgrid': False},
        font={'color': '#F1F5F9'}
    )
    
    return fig

def create_trend_chart(df, x_col, y_col, title="", target=None):
    """Create a trend line chart."""
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df[x_col],
        y=df[y_col],
        mode='lines+markers',
        name=y_col,
        line=dict(color='#3B82F6', width=3),
        marker=dict(size=8),
        fill='tozeroy',
        fillcolor='rgba(59, 130, 246, 0.1)'
    ))
    
    if target:
        fig.add_hline(y=target, line_dash="dash", line_color="#10B981",
                      annotation_text=f"Target: {target}", annotation_position="right")
    
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color='#F1F5F9')),
        height=300,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis={'color': '#94A3B8', 'showgrid': True, 'gridcolor': '#334155'},
        yaxis={'color': '#94A3B8', 'showgrid': True, 'gridcolor': '#334155'},
        font={'color': '#F1F5F9'},
        showlegend=False
    )
    
    return fig

# =============================================================================
# SIDEBAR
# =============================================================================

with st.sidebar:
    st.markdown("### 🔧 Operations Dashboard")
    st.caption("TGSPDCL AI Voice Agent")
    
    st.divider()
    
    # Date filter
    st.subheader("📅 Date Range")
    date_option = st.radio(
        "Select period",
        ["Today", "Last 7 Days", "Last 30 Days", "Custom Range"],
        label_visibility="collapsed"
    )
    
    if date_option == "Custom Range":
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("From", datetime.now() - timedelta(days=7))
        with col2:
            end_date = st.date_input("To", datetime.now())
    
    st.divider()
    
    # Filters
    st.subheader("🔍 Filters")
    language_filter = st.multiselect(
        "Language",
        ["Telugu", "Hindi", "English"],
        default=["Telugu", "Hindi", "English"]
    )
    
    priority_filter = st.multiselect(
        "Priority (Handoffs)",
        ["Critical", "High", "Normal"],
        default=["Critical", "High", "Normal"]
    )
    
    st.divider()
    
    # Auto-refresh
    auto_refresh = st.toggle("🔄 Auto Refresh (30s)", value=False)
    
    if st.button("🔄 Refresh Now", use_container_width=True):
        st.rerun()
    
    st.divider()
    st.caption(f"Last updated: {datetime.now().strftime('%H:%M:%S')}")

# =============================================================================
# MAIN CONTENT
# =============================================================================

# Header
st.markdown("""
    <h1 style='color: #F1F5F9; margin-bottom: 0;'>
        🔧 Operations Dashboard
    </h1>
    <p style='color: #94A3B8; font-size: 16px;'>
        Technical Monitoring | AI Quality | System Health | Agent Handoffs
    </p>
""", unsafe_allow_html=True)

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs(["🧠 AI Quality", "🖥️ System Health", "👥 Agent Handoffs", "📊 Analytics"])

# =============================================================================
# TAB 1: AI QUALITY
# =============================================================================
with tab1:
    ai_metrics = get_ai_quality_metrics()
    latency_data = get_latency_metrics()
    error_data = get_error_breakdown()
    
    # Top metrics row
    st.markdown('<div class="section-header">📊 AI Performance Metrics</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        color = "#10B981" if ai_metrics['stt_accuracy']['overall'] >= 85 else "#F59E0B"
        render_metric_card("STT Accuracy (Overall)", f"{ai_metrics['stt_accuracy']['overall']:.1f}", "%", color)
    
    with col2:
        color = "#10B981" if ai_metrics['intent_accuracy'] >= 90 else "#F59E0B"
        render_metric_card("Intent Accuracy", f"{ai_metrics['intent_accuracy']:.1f}", "%", color)
    
    with col3:
        color = "#10B981" if latency_data['total_p95'] <= 2000 else "#EF4444"
        render_metric_card("P95 Latency", f"{latency_data['total_p95']:.0f}", "ms", color)
    
    with col4:
        color = "#EF4444" if ai_metrics['low_confidence_calls'] > 100 else "#F59E0B"
        render_metric_card("Low Confidence Calls", ai_metrics['low_confidence_calls'], "", color)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Charts row
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown('<div class="section-header">🎤 STT Accuracy by Language</div>', unsafe_allow_html=True)
        fig = create_accuracy_chart(ai_metrics['stt_accuracy'])
        st.plotly_chart(fig, use_container_width=True)
    
    with col_right:
        st.markdown('<div class="section-header">⏱️ Latency Breakdown</div>', unsafe_allow_html=True)
        fig = create_waterfall_chart(latency_data)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Additional metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown('<div class="section-header">📈 Additional Metrics</div>', unsafe_allow_html=True)
        st.metric("Entity Extraction", f"{ai_metrics['entity_extraction_accuracy']:.1f}%")
        st.metric("NLU Confidence Avg", f"{ai_metrics['nlu_confidence_avg']:.2f}")
        st.metric("TTS MOS Score", f"{ai_metrics['tts_mos_score']:.2f}/5.0")
        st.metric("Hallucination Rate", f"{ai_metrics['hallucination_rate']:.2f}%")
    
    with col2:
        st.markdown('<div class="section-header">🔧 Latency Details</div>', unsafe_allow_html=True)
        st.metric("VAD", f"{latency_data['vad']:.0f}ms")
        st.metric("STT", f"{latency_data['stt']:.0f}ms")
        st.metric("LLM (Time to First Token)", f"{latency_data['llm_ttft']:.0f}ms")
        st.metric("TTS", f"{latency_data['tts']:.0f}ms")
    
    with col3:
        st.markdown('<div class="section-header">📍 Action Items</div>', unsafe_allow_html=True)
        st.warning("🔸 Add hotwords for feeder names (Nagole, Madhapur)")
        st.info("🔸 Review low-confidence Telugu utterances")
        st.success("✅ LLM latency within target")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Error breakdown table
    st.markdown('<div class="section-header">❌ Error Breakdown & Actions</div>', unsafe_allow_html=True)
    
    # Style the dataframe
    st.dataframe(
        error_data,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Error Type": st.column_config.TextColumn("Error Type", width="medium"),
            "Count": st.column_config.NumberColumn("Count", format="%d"),
            "Recommended Action": st.column_config.TextColumn("Recommended Action", width="large"),
            "Trend": st.column_config.TextColumn("Trend (7d)", width="small")
        }
    )

# =============================================================================
# TAB 2: SYSTEM HEALTH
# =============================================================================
with tab2:
    health = get_system_health()
    
    # Service status grid
    st.markdown('<div class="section-header">🔌 Service Status</div>', unsafe_allow_html=True)
    
    cols = st.columns(6)
    for i, service in enumerate(health['services']):
        with cols[i]:
            status_color = {"healthy": "#10B981", "warning": "#F59E0B", "error": "#EF4444"}[service['status']]
            st.markdown(f"""
                <div class="service-card {service['status']}">
                    <div style="font-size: 24px; margin-bottom: 8px;">
                        {'✅' if service['status'] == 'healthy' else '⚠️' if service['status'] == 'warning' else '❌'}
                    </div>
                    <div style="color: #F1F5F9; font-weight: 600; margin-bottom: 4px;">{service['name']}</div>
                    <div style="color: {status_color}; font-size: 12px; font-weight: 600;">{service['status'].upper()}</div>
                    <div style="color: #94A3B8; font-size: 11px; margin-top: 8px;">Uptime: {service['uptime']}</div>
                </div>
            """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # GPU Pools
    st.markdown('<div class="section-header">🎮 GPU Pool Utilization</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### STT Pool (4× A10G)")
        render_gpu_bar("GPU Utilization", health['gpu_pools']['stt']['utilization'])
        render_gpu_bar("Memory Used", health['gpu_pools']['stt']['memory'])
        st.markdown(f"🌡️ Temperature: **{health['gpu_pools']['stt']['temperature']}°C**")
    
    with col2:
        st.markdown("#### LLM Pool (4× A100)")
        render_gpu_bar("GPU Utilization", health['gpu_pools']['llm']['utilization'])
        render_gpu_bar("Memory Used", health['gpu_pools']['llm']['memory'])
        st.markdown(f"🌡️ Temperature: **{health['gpu_pools']['llm']['temperature']}°C**")
    
    with col3:
        st.markdown("#### TTS Pool (4× T4)")
        render_gpu_bar("GPU Utilization", health['gpu_pools']['tts']['utilization'])
        render_gpu_bar("Memory Used", health['gpu_pools']['tts']['memory'])
        st.markdown(f"🌡️ Temperature: **{health['gpu_pools']['tts']['temperature']}°C**")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Infrastructure metrics
    st.markdown('<div class="section-header">📊 Infrastructure Metrics</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("CPU Average", f"{health['infrastructure']['cpu_avg']:.1f}%")
    with col2:
        st.metric("RAM Used", f"{health['infrastructure']['ram_used']:.1f}%")
    with col3:
        st.metric("Disk Used", f"{health['infrastructure']['disk_used']:.1f}%")
    with col4:
        st.metric("Network In", f"{health['infrastructure']['network_in']:.0f} Mbps")
    with col5:
        st.metric("Network Out", f"{health['infrastructure']['network_out']:.0f} Mbps")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Quick actions
    st.markdown('<div class="section-header">⚡ Quick Actions</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("🔄 Restart STT Pool", use_container_width=True):
            st.info("Command sent: Restart STT Pool")
    with col2:
        if st.button("📈 Scale LLM Pool", use_container_width=True):
            st.info("Opening scaling configuration...")
    with col3:
        if st.button("🧹 Clear Cache", use_container_width=True):
            st.success("Cache cleared successfully")
    with col4:
        if st.button("📋 Export Health Report", use_container_width=True):
            st.info("Report generation started...")

# =============================================================================
# TAB 3: AGENT HANDOFFS
# =============================================================================
with tab3:
    handoffs = get_agent_handoffs()
    
    # Filter handoffs by priority
    priority_map = {'Critical': 'critical', 'High': 'high', 'Normal': 'normal'}
    filtered_priorities = [priority_map[p] for p in priority_filter]
    filtered_handoffs = [h for h in handoffs if h['priority'] in filtered_priorities]
    
    # Summary metrics
    st.markdown('<div class="section-header">📋 Handoff Queue Summary</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    critical_count = len([h for h in filtered_handoffs if h['priority'] == 'critical'])
    high_count = len([h for h in filtered_handoffs if h['priority'] == 'high'])
    normal_count = len([h for h in filtered_handoffs if h['priority'] == 'normal'])
    
    with col1:
        render_metric_card("Total Pending", len(filtered_handoffs), "", "#3B82F6")
    with col2:
        render_metric_card("Critical", critical_count, "", "#EF4444")
    with col3:
        render_metric_card("High Priority", high_count, "", "#F59E0B")
    with col4:
        render_metric_card("Normal", normal_count, "", "#10B981")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Handoff reasons distribution
    col_left, col_right = st.columns([1, 2])
    
    with col_left:
        st.markdown('<div class="section-header">📊 Handoff Reasons</div>', unsafe_allow_html=True)
        
        reasons = {}
        for h in filtered_handoffs:
            reasons[h['reason']] = reasons.get(h['reason'], 0) + 1
        
        if reasons:
            reason_df = pd.DataFrame(list(reasons.items()), columns=['Reason', 'Count'])
            fig = go.Figure(data=[go.Pie(
                labels=reason_df['Reason'],
                values=reason_df['Count'],
                hole=0.5,
                marker_colors=['#3B82F6', '#10B981', '#F59E0B', '#8B5CF6', '#EF4444', '#06B6D4']
            )])
            fig.update_layout(
                height=250,
                margin=dict(l=10, r=10, t=10, b=10),
                paper_bgcolor='rgba(0,0,0,0)',
                font={'color': '#F1F5F9'},
                showlegend=True,
                legend=dict(orientation='h', yanchor='bottom', y=-0.3)
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col_right:
        st.markdown('<div class="section-header">📞 Pending Handoffs Queue</div>', unsafe_allow_html=True)
        
        for handoff in filtered_handoffs[:10]:
            priority_colors = {'critical': '#EF4444', 'high': '#F59E0B', 'normal': '#10B981'}
            priority_labels = {'critical': '🔴 CRITICAL', 'high': '🟠 HIGH', 'normal': '🟢 NORMAL'}
            
            with st.expander(f"{priority_labels[handoff['priority']]} | {handoff['id']} | {handoff['intent']} | Waiting: {handoff['wait_time']}"):
                col_a, col_b = st.columns(2)
                
                with col_a:
                    st.markdown("**📋 Call Details**")
                    st.markdown(f"- **Handoff ID**: {handoff['id']}")
                    st.markdown(f"- **Time**: {handoff['time']}")
                    st.markdown(f"- **Wait Time**: {handoff['wait_time']}")
                    st.markdown(f"- **Reason**: {handoff['reason']}")
                    st.markdown(f"- **Language**: {handoff['language']}")
                    st.markdown(f"- **Intent**: {handoff['intent']}")
                
                with col_b:
                    st.markdown("**👤 Customer Info**")
                    st.markdown(f"- **Consumer ID**: {handoff['consumer_id']}")
                    st.markdown(f"- **Phone**: {handoff['phone']}")
                    st.markdown(f"- **AI Confidence**: {handoff['confidence']:.2f}")
                
                st.markdown("**💬 Last Transcript**")
                st.code(handoff['transcript_preview'], language=None)
                
                col_btn1, col_btn2, col_btn3 = st.columns(3)
                with col_btn1:
                    st.button("✅ Accept", key=f"accept_{handoff['id']}", use_container_width=True)
                with col_btn2:
                    st.button("➡️ Transfer", key=f"transfer_{handoff['id']}", use_container_width=True)
                with col_btn3:
                    st.button("📋 Full Context", key=f"context_{handoff['id']}", use_container_width=True)

# =============================================================================
# TAB 4: ANALYTICS
# =============================================================================
with tab4:
    days = 7 if date_option == "Last 7 Days" else 30 if date_option == "Last 30 Days" else 7
    analytics_data = get_historical_analytics(days)
    
    # Summary statistics
    st.markdown('<div class="section-header">📈 Summary Statistics</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        total_calls = analytics_data['Total Calls'].sum()
        st.metric("Total Calls", f"{total_calls:,}")
    with col2:
        avg_containment = analytics_data['Containment Rate'].mean()
        st.metric("Avg Containment", f"{avg_containment:.1f}%")
    with col3:
        avg_aht = analytics_data['Avg Handle Time'].mean()
        st.metric("Avg Handle Time", f"{avg_aht:.1f} min")
    with col4:
        avg_stt = analytics_data['STT Accuracy'].mean()
        st.metric("Avg STT Accuracy", f"{avg_stt:.1f}%")
    with col5:
        avg_latency = analytics_data['P95 Latency'].mean()
        st.metric("Avg P95 Latency", f"{avg_latency:.0f}ms")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Trend charts
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown('<div class="section-header">📊 Call Volume Trend</div>', unsafe_allow_html=True)
        fig = create_trend_chart(analytics_data, 'Date', 'Total Calls', "")
        st.plotly_chart(fig, use_container_width=True)
    
    with col_right:
        st.markdown('<div class="section-header">🎯 Containment Rate Trend</div>', unsafe_allow_html=True)
        fig = create_trend_chart(analytics_data, 'Date', 'Containment Rate', "", target=70)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown('<div class="section-header">⏱️ Latency Trend</div>', unsafe_allow_html=True)
        fig = create_trend_chart(analytics_data, 'Date', 'P95 Latency', "", target=2000)
        st.plotly_chart(fig, use_container_width=True)
    
    with col_right:
        st.markdown('<div class="section-header">🎤 STT Accuracy Trend</div>', unsafe_allow_html=True)
        fig = create_trend_chart(analytics_data, 'Date', 'STT Accuracy', "", target=85)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Data table
    st.markdown('<div class="section-header">📋 Detailed Data</div>', unsafe_allow_html=True)
    
    st.dataframe(
        analytics_data,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Date": st.column_config.TextColumn("Date"),
            "Total Calls": st.column_config.NumberColumn("Total Calls", format="%d"),
            "AI Resolved": st.column_config.NumberColumn("AI Resolved", format="%d"),
            "Escalated": st.column_config.NumberColumn("Escalated", format="%d"),
            "Containment Rate": st.column_config.NumberColumn("Containment %", format="%.1f%%"),
            "Avg Handle Time": st.column_config.NumberColumn("AHT (min)", format="%.1f"),
            "STT Accuracy": st.column_config.NumberColumn("STT %", format="%.1f%%"),
            "Intent Accuracy": st.column_config.NumberColumn("Intent %", format="%.1f%%"),
            "P95 Latency": st.column_config.NumberColumn("P95 (ms)", format="%.0f"),
            "Error Rate": st.column_config.NumberColumn("Error %", format="%.1f%%")
        }
    )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Export options
    st.markdown('<div class="section-header">📥 Export Options</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        csv = analytics_data.to_csv(index=False)
        st.download_button(
            label="📥 Download CSV",
            data=csv,
            file_name=f"tgspdcl_analytics_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    with col2:
        # Generate report
        report = f"""
TGSPDCL AI Voice Agent - Analytics Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Period: {date_option}

SUMMARY
=======
Total Calls: {total_calls:,}
Average Containment Rate: {avg_containment:.1f}%
Average Handle Time: {avg_aht:.1f} minutes
Average STT Accuracy: {avg_stt:.1f}%
Average P95 Latency: {avg_latency:.0f}ms

DAILY BREAKDOWN
===============
{analytics_data.to_string(index=False)}
        """
        st.download_button(
            label="📄 Download Report",
            data=report,
            file_name=f"tgspdcl_report_{datetime.now().strftime('%Y%m%d')}.txt",
            mime="text/plain",
            use_container_width=True
        )
    
    with col3:
        if st.button("📧 Email Report", use_container_width=True):
            st.success("Report scheduled for email delivery")

# =============================================================================
# AUTO-REFRESH
# =============================================================================

if auto_refresh:
    import time
    time.sleep(30)
    st.rerun()
