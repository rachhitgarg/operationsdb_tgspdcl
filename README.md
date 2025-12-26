# TGSPDCL AI Voice Agent - Operations Dashboard

## Overview

This dashboard provides technical monitoring capabilities for the TGSPDCL AI Voice Agent system. It is designed for developers, DevOps engineers, and AI/ML teams who need detailed insights into system performance, AI quality, and operational metrics.

![Dashboard Preview](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit)
![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

---

## 🚀 Quick Start

### Local Development

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/tgspdcl-operations-dashboard.git
cd tgspdcl-operations-dashboard

# Install dependencies
pip install -r requirements.txt

# Run the dashboard
streamlit run app.py
```

### Deploy to Streamlit Cloud

1. Push this repository to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click "New app"
4. Select this repository
5. Set `app.py` as the main file
6. Click "Deploy"

---

## 📊 Features

### Tab 1: AI Quality

| Component | Description | Target |
|-----------|-------------|--------|
| STT Accuracy (Overall) | Speech-to-text word error rate inverse | ≥85% |
| STT Accuracy by Language | Breakdown for Telugu, Hindi, English | ≥85% each |
| Intent Accuracy | Correct intent classification rate | ≥90% |
| Entity Extraction | Correct slot filling rate | ≥82% |
| NLU Confidence | Average model confidence score | ≥0.80 |
| Low Confidence Calls | Calls with confidence <0.6 | <100/day |
| Latency Breakdown | VAD → STT → LLM → TTS waterfall | P95 <2000ms |
| Error Breakdown | Top errors with recommended actions | - |

### Tab 2: System Health

| Component | Description | Threshold |
|-----------|-------------|-----------|
| Service Status | Health check for all services | All green |
| FreeSWITCH | SIP/PRI telephony server | Uptime >99.9% |
| STT-GPU Pool | Whisper inference servers | Utilization <90% |
| LLM-GPU Pool | vLLM inference servers | Utilization <95% |
| TTS-GPU Pool | IndicTTS synthesis servers | Utilization <85% |
| Redis Cluster | Session store | Uptime >99.99% |
| PostgreSQL | Analytics database | Uptime >99.99% |
| GPU Metrics | Utilization, memory, temperature | Temp <80°C |
| Infrastructure | CPU, RAM, Disk, Network | All <85% |

### Tab 3: Agent Handoffs

| Component | Description | Priority |
|-----------|-------------|----------|
| Queue Summary | Total pending handoffs by priority | - |
| Handoff Reasons | Distribution pie chart | - |
| Call Details | ID, time, wait time, reason, language | - |
| Customer Info | Consumer ID, phone (masked), confidence | - |
| Transcript Preview | Last AI-customer exchange | - |
| Action Buttons | Accept, Transfer, Full Context | - |

### Tab 4: Analytics

| Component | Description | Frequency |
|-----------|-------------|-----------|
| Summary Statistics | Aggregated metrics for period | Daily |
| Call Volume Trend | Line chart of daily calls | Daily |
| Containment Rate Trend | Line chart with target line | Daily |
| Latency Trend | P95 latency over time | Daily |
| STT Accuracy Trend | Accuracy over time | Daily |
| Detailed Data Table | Full metrics table | Daily |
| CSV Export | Download raw data | On-demand |
| Report Export | Download formatted report | On-demand |

---

## 📐 Formulas & Calculations

### 1. STT Accuracy (Word Error Rate Inverse)

```
STT Accuracy = (1 - WER) × 100

Where WER = (Substitutions + Insertions + Deletions) / Total Words in Reference
```

**Definition**: Measures how accurately the speech-to-text system transcribes spoken words.

**Example**:
- Reference: "నా బిల్లు ఎంత వచ్చింది" (5 words)
- Transcribed: "నా బిల్ ఎంత వచ్చింది" (1 substitution: బిల్లు → బిల్)
- WER = 1/5 = 0.20
- Accuracy = (1 - 0.20) × 100 = **80%**

### 2. Intent Accuracy

```
Intent Accuracy = (Correctly Classified Intents / Total Intents) × 100
```

**Definition**: Measures how accurately the NLU model identifies customer intent.

**Example**:
- Total Intents: 5,000
- Correctly Classified: 4,600
- Accuracy = (4,600 / 5,000) × 100 = **92%**

### 3. Entity Extraction Accuracy

```
Entity Accuracy = (Correctly Extracted Entities / Total Expected Entities) × 100
```

**Entities tracked**:
- Consumer Number
- Phone Number
- Location/Address
- Date/Time
- Amount
- Complaint Type

### 4. Latency Components

```
Total Latency (P95) = VAD + STT + LLM_TTFT + TTS

Where:
- VAD: Voice Activity Detection (speech boundary detection)
- STT: Speech-to-Text transcription
- LLM_TTFT: LLM Time-to-First-Token (initial response generation)
- TTS: Text-to-Speech synthesis (first audio chunk)
```

**Target Breakdown**:
| Component | Target P95 | Description |
|-----------|------------|-------------|
| VAD | <150ms | Detect end of speech |
| STT | <500ms | Transcribe utterance |
| LLM (TTFT) | <800ms | Generate first token |
| TTS | <350ms | Synthesize first audio |
| **Total** | **<2000ms** | End-to-end response |

### 5. GPU Utilization

```
GPU Utilization = (GPU Compute Time / Total Time) × 100
```

**Thresholds**:
| Level | Range | Color | Action |
|-------|-------|-------|--------|
| Normal | 0-75% | Green | None |
| Warning | 75-90% | Amber | Monitor |
| Critical | >90% | Red | Scale up |

### 6. Handoff Rate

```
Handoff Rate = (Escalated Calls / Total Calls) × 100
```

**Target**: <30% (inverse of containment rate)

---

## 🗃️ Data Sources

### Production Integration

| Metric | Data Source | Query/API |
|--------|-------------|-----------|
| STT Accuracy | Prometheus/Custom Metrics | `stt_accuracy_gauge{language="*"}` |
| Intent Accuracy | PostgreSQL | `SELECT AVG(confidence) FROM intent_analytics WHERE correct = true` |
| Latency (P95) | Prometheus | `histogram_quantile(0.95, rate(request_duration_seconds_bucket[5m]))` |
| GPU Utilization | NVIDIA DCGM | `DCGM_FI_DEV_GPU_UTIL` |
| GPU Memory | NVIDIA DCGM | `DCGM_FI_DEV_FB_USED` |
| GPU Temperature | NVIDIA DCGM | `DCGM_FI_DEV_GPU_TEMP` |
| Service Health | Prometheus | `up{job="*"}` |
| Handoff Queue | Redis | `LRANGE handoff_queue 0 -1` |
| Historical Data | PostgreSQL | `SELECT * FROM daily_metrics WHERE date BETWEEN ? AND ?` |

### Current Implementation

The dashboard currently uses **mock data generators** for demonstration. To connect to production:

1. Replace the `get_*` functions with actual data queries
2. Configure connection strings in Streamlit secrets
3. Add authentication middleware

Example production connection:

```python
import redis
import psycopg2
from prometheus_api_client import PrometheusConnect

# Prometheus for metrics
prom = PrometheusConnect(url="http://prometheus:9090")

# Redis for real-time data
redis_client = redis.Redis(host='redis.internal', port=6379)

# PostgreSQL for historical data
conn = psycopg2.connect(st.secrets["postgres"]["connection_string"])

def get_stt_accuracy():
    result = prom.custom_query('avg(stt_accuracy_gauge)')
    return float(result[0]['value'][1])
```

---

## 🎨 Design Rationale

### Color Scheme

| Color | Hex | Usage |
|-------|-----|-------|
| Primary (Blue) | `#3B82F6` | Highlights, accents, primary actions |
| Background | `#0F172A` | Main background (dark mode) |
| Card Background | `#1E293B` | Cards, panels |
| Success | `#10B981` | Healthy status, targets met |
| Warning | `#F59E0B` | Approaching thresholds |
| Danger | `#EF4444` | Below targets, critical status |
| Purple | `#8B5CF6` | Secondary highlights |
| Text Primary | `#F1F5F9` | Main text |
| Text Secondary | `#94A3B8` | Labels, captions |

### Status Colors

| Status | Color | When Used |
|--------|-------|-----------|
| Healthy | `#10B981` | Service up, metric within target |
| Warning | `#F59E0B` | Metric approaching threshold |
| Error | `#EF4444` | Service down, metric out of range |

### Priority Colors (Handoffs)

| Priority | Color | Description |
|----------|-------|-------------|
| Critical | `#EF4444` | VIP customer, high-value issue |
| High | `#F59E0B` | Customer requested, low confidence |
| Normal | `#10B981` | Standard escalation |

---

## 🔧 Configuration

### Streamlit Secrets

For production deployment, create `.streamlit/secrets.toml`:

```toml
[postgres]
connection_string = "postgresql://user:pass@host:5432/tgspdcl_analytics"

[redis]
host = "redis.internal"
port = 6379
password = "your_redis_password"

[prometheus]
url = "http://prometheus.internal:9090"

[nvidia_dcgm]
host = "gpu-monitor.internal"
port = 5555
```

### Environment Variables

```bash
export TGSPDCL_DB_HOST=localhost
export TGSPDCL_DB_PORT=5432
export TGSPDCL_REDIS_HOST=localhost
export TGSPDCL_PROMETHEUS_URL=http://localhost:9090
```

---

## 📁 File Structure

```
operations-dashboard/
├── .streamlit/
│   └── config.toml          # Streamlit theme configuration
├── app.py                    # Main application file
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

---

## 🔄 Update Frequency

| Metric Type | Refresh Rate | Rationale |
|-------------|--------------|-----------|
| Service Status | 30 seconds | Critical for uptime |
| GPU Metrics | 30 seconds | Resource monitoring |
| AI Quality Metrics | 5 minutes | Aggregated data |
| Handoff Queue | 30 seconds | Real-time queue |
| Historical Analytics | 15 minutes | Less volatile |

---

## 📊 Alerting Thresholds

| Metric | Warning | Critical | Action |
|--------|---------|----------|--------|
| STT Accuracy | <87% | <85% | Review audio samples |
| Intent Accuracy | <92% | <90% | Retrain model |
| P95 Latency | >1800ms | >2200ms | Scale GPU pool |
| GPU Utilization | >80% | >95% | Add capacity |
| GPU Temperature | >75°C | >85°C | Check cooling |
| Error Rate | >3% | >5% | Investigate logs |
| Handoff Queue | >20 | >50 | Add agents |

---

## 🛡️ Security Considerations

1. **PII Masking**: Consumer IDs and phone numbers are partially masked
2. **Transcript Privacy**: Only last exchange shown, full transcript requires auth
3. **Read-Only Access**: No production modifications from dashboard
4. **Audit Logging**: All actions logged for compliance
5. **Role-Based Access**: Integrate with SSO for production

---

## 📈 Future Enhancements

- [ ] Real-time log streaming viewer
- [ ] Automated anomaly detection alerts
- [ ] A/B testing metrics comparison
- [ ] Model version comparison
- [ ] Cost per call analytics
- [ ] Integration with PagerDuty/Slack
- [ ] Custom alert rule configuration
- [ ] Historical trend forecasting

---

## 🔗 Related Dashboards

- **Executive Dashboard**: High-level KPIs for management
- **Grafana**: Infrastructure monitoring
- **Kibana**: Log analysis and search

---

## 📞 Support

For issues or feature requests:
- Create a GitHub issue
- Contact the TGSPDCL DevOps team
- Slack: #tgspdcl-voice-agent-support

---

## 📄 License

This project is developed for TGSPDCL. All rights reserved.
