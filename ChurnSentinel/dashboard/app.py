import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
import time

st.set_page_config(page_title="ChurnSentry Dashboard", layout="wide", page_icon="🛡️")

# Custom Dark Theme CSS
CUSTOM_CSS = """
<style>
/* Base theme overrides */
[data-testid="stAppViewContainer"] { background-color: #0f172a; color: #e2e8f0; }
[data-testid="stHeader"] { background-color: #0f172a; }
[data-testid="stSidebar"] { background-color: #1e293b; }
p, h1, h2, h3, h4, h5, h6, span, div { color: #e2e8f0; }

.kpi-card { background-color: #1e293b; padding: 20px; border-radius: 10px; margin-bottom: 20px; border-top-style: solid; border-top-width: 5px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); }
.kpi-title { font-size: 0.9rem; color: #94a3b8; margin-bottom: 5px; }
.kpi-value { font-size: 1.8rem; font-weight: 700; margin: 0; }
.border-red { border-top-color: #ef4444; }
.border-amber { border-top-color: #eab308; }
.border-violet { border-top-color: #8b5cf6; }

.profile-card, .metric-card { background-color: #1e293b; padding: 15px; border-radius: 8px; margin: 10px 0; border: 1px solid #334155; }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# SIDEBAR (System Health)
with st.sidebar:
    st.markdown("### 🖥️ System Health")
    st.markdown("🟢 **API:** Online")
    st.markdown("🧠 **Model:** v2.3 (loaded 2h ago)")
    st.markdown("🗄️ **Database:** 100,243 customers")
    st.markdown("⚡ **Last Prediction:** 4 min ago")
    st.markdown("---")
    auto_refresh = st.toggle("Auto-Refresh (30s)", value=False)
    
    @st.dialog("Executive Retention Report")
    def show_report_modal():
        st.markdown("""
        **System Overview Report**
        - Total Risk Value Captured: $184,300
        - Active Campaigns: 12
        - Pending Callbacks: 89
        
        *Recommendation:* Ramp up high-touch interventions for the SAAS cohort immediately.
        """)
        if st.button("Close"):
            st.rerun()

    if st.button("📥 Export Report"):
        show_report_modal()

st.title("🛡️ ChurnSentry Dashboard")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Overview", "Customer Intel", "Segments", "Campaign Planner", "Settings"])

def create_kpi_card(title, value, color_class):
    st.markdown(f'<div class="kpi-card {color_class}"><div class="kpi-title">{title}</div><div class="kpi-value">{value}</div></div>', unsafe_allow_html=True)

# TAB 1: OVERVIEW
with tab1:
    st.markdown("### Executive Summary")
    c1, c2, c3, c4 = st.columns(4)
    with c1: create_kpi_card("Customers at Risk", "1,247", "border-red")
    with c2: create_kpi_card("Revenue at Risk", "$184,300", "border-red")
    with c3: create_kpi_card("Avg Churn Probability", "34.7%", "border-amber")
    with c4: create_kpi_card("Interventions Today", "89", "border-violet")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Segment Distribution**")
        labels = ['Champions', 'Loyal', 'At Risk', 'Lost', 'New']
        values = [23, 31, 28, 8, 10]
        fig_donut = go.Figure(data=[go.Pie(labels=labels, values=values, hole=.5, marker_colors=['#22c55e', '#3b82f6', '#ef4444', '#64748b', '#8b5cf6'])])
        fig_donut.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color='#e2e8f0'), margin=dict(t=0, b=0, l=0, r=0))
        st.plotly_chart(fig_donut, use_container_width=True)

    with col2:
        st.markdown("**Churn Rate Trend & Forecast**")
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan (F)', 'Feb (F)', 'Mar (F)']
        rates = [2.1, 2.3, 2.0, 1.8, 1.9, 2.1, 2.4, 2.7, 2.6, 2.2, 1.9, 1.8, 1.7, 1.6, 1.5]
        fig_line = go.Figure()
        fig_line.add_trace(go.Scatter(x=months[:12], y=rates[:12], mode='lines+markers', name='Historical', line=dict(color='#8b5cf6', width=3)))
        fig_line.add_trace(go.Scatter(x=months[11:], y=rates[11:], mode='lines+markers', name='Forecast', line=dict(color='#8b5cf6', width=3, dash='dash')))
        fig_line.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color='#e2e8f0'), margin=dict(t=0, b=0, l=0, r=0))
        st.plotly_chart(fig_line, use_container_width=True)

    st.markdown("**Revenue at Risk by Segment (Intervention Status)**")
    fig_bar = go.Figure(data=[
        go.Bar(name='Intervention Scheduled', y=labels, x=[5000, 15000, 85000, 0, 12000], orientation='h', marker_color='#8b5cf6'),
        go.Bar(name='No Intervention Yet', y=labels, x=[2000, 8000, 45000, 0, 10000], orientation='h', marker_color='#eab308'),
        go.Bar(name='Already Churned', y=labels, x=[0, 0, 0, 2300, 0], orientation='h', marker_color='#ef4444')
    ])
    fig_bar.update_layout(barmode='stack', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color='#e2e8f0'))
    st.plotly_chart(fig_bar, use_container_width=True)

# TAB 2: CUSTOMER INTEL
with tab2:
    st.markdown("### Deep Dive: Individual Customers")
    search_id = st.text_input("🔍 Enter Customer ID", "CUST-10293")
    if search_id:
        cc1, cc2 = st.columns([1, 2])
        with cc1:
            st.markdown(f'<div class="profile-card"><h3>👤 JD</h3><p><strong>ID:</strong> {search_id}</p><p><strong>Tenure:</strong> 14 Months</p></div>', unsafe_allow_html=True)
            st.markdown('<div class="profile-card"><h4>🎯 Recommended Action</h4><p><strong>Intervention:</strong> Immediate Phone Callback</p></div>', unsafe_allow_html=True)
        with cc2:
            st.markdown("**Top 3 Churn Drivers**")
            for k, v in {"Month-to-Month Contract": 0.35, "High Support Tickets": 0.28, "Recent Payment Failure": 0.15}.items():
                st.markdown(f"{k}"); st.progress(v * 2)

# TAB 3: SEGMENTS
with tab3:
    st.markdown("### RFM & Risk Grouping")
    np.random.seed(42)
    df_rfm = pd.DataFrame({'Recency': np.random.randint(1, 100, 200), 'Frequency': np.random.randint(1, 100, 200), 'Monetary': np.random.randint(10, 1000, 200), 'Segment': np.random.choice(['Champions', 'Loyal', 'At Risk', 'Lost', 'New'], 200)})
    fig_scatter = px.scatter(df_rfm, x="Recency", y="Frequency", size="Monetary", color="Segment", title="Customer Segmentation Landscape", color_discrete_map={'Champions':'#22c55e', 'Loyal':'#3b82f6', 'At Risk':'#ef4444', 'Lost':'#64748b', 'New':'#8b5cf6'})
    fig_scatter.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color='#e2e8f0'))
    st.plotly_chart(fig_scatter, use_container_width=True)

# TAB 4: CAMPAIGN PLANNER
with tab4:
    colA, colB = st.columns([1, 2])
    with colA:
        st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
        business_type = st.selectbox("Business Type", ["SaaS", "Telecom", "Medspa", "Retail", "Real Estate"])
        budget = st.slider("Campaign Budget ($)", 1000, 50000, 5000)
        c_sms = st.checkbox("SMS", value=True)
        st.markdown("</div>", unsafe_allow_html=True)
    with colB:
        st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
        st.metric("Expected ROI", "142%")
        if st.button("Generate Campaign Brief"):
            st.markdown(f"**Brief:** Focus on {business_type} cohort using budget ${budget:,}.")
        st.markdown("</div>", unsafe_allow_html=True)

# TAB 5: SETTINGS
with tab5:
    st.markdown("### Configuration")
    set1, set2 = st.columns(2)
    with set1: st.slider("Critical Risk Threshold", 0.0, 1.0, 0.8)
    with set2:
        st.markdown('<div class="metric-card" style="border-left: 4px solid #8b5cf6;"><h4>🧠 Metadata</h4><p>Ensemble model (XGBoost + RandomForest + LogisticRegression) trained on 100,000 customer records. AUC-ROC: 0.891. Last retrained: 14 days ago.</p></div>', unsafe_allow_html=True)

if auto_refresh:
    time.sleep(30)
    st.rerun()
