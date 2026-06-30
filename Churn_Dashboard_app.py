"""
European Bank — Customer Churn Analytics Dashboard
====================================================
A live analytics dashboard for exploring customer churn across the
retail banking portfolio (France, Spain, Germany).

Run locally with:
    streamlit run app.py

Place "European_Bank_1.csv" in the same folder as this script
(it is already bundled alongside this file).
"""

import os
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# ------------------------------------------------------------------
# PAGE CONFIG
# ------------------------------------------------------------------
st.set_page_config(
    page_title="European Bank | Churn Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAVY = "#1F3864"
BLUE = "#2E75B6"
RED = "#C00000"
GOLD = "#BF8F00"
GREY = "#A6A6A6"
GREEN = "#2E7D32"

PALETTE_GEO = {"France": BLUE, "Spain": GOLD, "Germany": RED}

st.markdown(
    f"""
    <style>
    .main {{ background-color: #FAFBFC; }}
    .kpi-card {{
        background: white; border-radius: 10px; padding: 18px 16px;
        border: 1px solid #E5E8EC; box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }}
    .kpi-label {{ font-size: 13px; color: #6B7280; font-weight: 600; text-transform: uppercase; letter-spacing: 0.03em; }}
    .kpi-value {{ font-size: 30px; font-weight: 700; color: {NAVY}; margin-top: 2px; }}
    .kpi-sub {{ font-size: 12.5px; color: #8B92A0; margin-top: 4px; }}
    h1, h2, h3 {{ color: {NAVY}; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# DATA LOADING & PREPARATION
# ------------------------------------------------------------------
@st.cache_data
def load_data():
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(here, "European_Bank_1.csv"),
        "European_Bank_1.csv",
        "/mnt/project/European_Bank_1.csv",
    ]
    path = next((p for p in candidates if os.path.exists(p)), None)
    if path is None:
        return None
    df = pd.read_csv(path)
    df = df.drop(columns=["Surname"], errors="ignore")

    def age_seg(a):
        if a < 30: return "<30"
        elif a <= 45: return "30-45"
        elif a <= 60: return "46-60"
        else: return "60+"

    def credit_band(c):
        if c < 580: return "Low"
        elif c < 700: return "Medium"
        else: return "High"

    def tenure_group(t):
        if t <= 2: return "New"
        elif t <= 6: return "Mid-term"
        else: return "Long-term"

    def balance_seg(b):
        if b == 0: return "Zero-balance"
        elif b < 100000: return "Low-balance"
        else: return "High-balance"

    df["AgeGroup"] = df["Age"].apply(age_seg)
    df["CreditBand"] = df["CreditScore"].apply(credit_band)
    df["TenureGroup"] = df["Tenure"].apply(tenure_group)
    df["BalanceSegment"] = df["Balance"].apply(balance_seg)
    df["Status"] = df["Exited"].map({0: "Retained", 1: "Churned"})
    df["ActiveLabel"] = df["IsActiveMember"].map({0: "Inactive", 1: "Active"})
    df["CrCardLabel"] = df["HasCrCard"].map({0: "No Card", 1: "Has Card"})
    return df

df_raw = load_data()

if df_raw is None:
    st.error(
        "Could not find **European_Bank_1.csv**. Place it in the same folder as `app.py` "
        "and restart the app."
    )
    st.stop()

AGE_ORDER = ["<30", "30-45", "46-60", "60+"]
CREDIT_ORDER = ["Low", "Medium", "High"]
TENURE_ORDER = ["New", "Mid-term", "Long-term"]
BALANCE_ORDER = ["Zero-balance", "Low-balance", "High-balance"]
GEO_ORDER = ["France", "Spain", "Germany"]

# ------------------------------------------------------------------
# SIDEBAR — SEGMENT FILTERS
# ------------------------------------------------------------------
st.sidebar.markdown("## 🏦 European Bank")
st.sidebar.caption("Customer Churn Analytics — Live Dashboard")
st.sidebar.divider()
st.sidebar.markdown("### Segment Filters")

geo_sel = st.sidebar.multiselect("Geography", GEO_ORDER, default=GEO_ORDER)
gender_sel = st.sidebar.multiselect("Gender", sorted(df_raw["Gender"].unique()), default=sorted(df_raw["Gender"].unique()))
age_sel = st.sidebar.multiselect("Age Group", AGE_ORDER, default=AGE_ORDER)
credit_sel = st.sidebar.multiselect("Credit Score Band", CREDIT_ORDER, default=CREDIT_ORDER)
tenure_sel = st.sidebar.multiselect("Tenure Group", TENURE_ORDER, default=TENURE_ORDER)
balance_sel = st.sidebar.multiselect("Balance Segment", BALANCE_ORDER, default=BALANCE_ORDER)
products_sel = st.sidebar.multiselect(
    "Number of Products", sorted(df_raw["NumOfProducts"].unique().tolist()),
    default=sorted(df_raw["NumOfProducts"].unique().tolist())
)
active_sel = st.sidebar.multiselect("Activity Status", ["Active", "Inactive"], default=["Active", "Inactive"])

with st.sidebar.expander("More filters"):
    cr_card_sel = st.multiselect("Credit Card Ownership", ["Has Card", "No Card"], default=["Has Card", "No Card"])
    age_range = st.slider(
        "Exact Age Range", int(df_raw["Age"].min()), int(df_raw["Age"].max()),
        (int(df_raw["Age"].min()), int(df_raw["Age"].max()))
    )
    salary_range = st.slider(
        "Estimated Salary Range (€)", float(df_raw["EstimatedSalary"].min()), float(df_raw["EstimatedSalary"].max()),
        (float(df_raw["EstimatedSalary"].min()), float(df_raw["EstimatedSalary"].max()))
    )

st.sidebar.divider()
if st.sidebar.button("↺ Reset all filters", use_container_width=True):
    st.rerun()

# Apply filters
df = df_raw[
    df_raw["Geography"].isin(geo_sel)
    & df_raw["Gender"].isin(gender_sel)
    & df_raw["AgeGroup"].isin(age_sel)
    & df_raw["CreditBand"].isin(credit_sel)
    & df_raw["TenureGroup"].isin(tenure_sel)
    & df_raw["BalanceSegment"].isin(balance_sel)
    & df_raw["NumOfProducts"].isin(products_sel)
    & df_raw["ActiveLabel"].isin(active_sel)
    & df_raw["CrCardLabel"].isin(cr_card_sel)
    & df_raw["Age"].between(age_range[0], age_range[1])
    & df_raw["EstimatedSalary"].between(salary_range[0], salary_range[1])
].copy()

st.sidebar.markdown(f"**{len(df):,}** of **{len(df_raw):,}** customers match current filters")

if len(df) == 0:
    st.warning("No customers match the selected filters. Please broaden your selection.")
    st.stop()

# ------------------------------------------------------------------
# HEADER
# ------------------------------------------------------------------
st.title("📊 Customer Churn Analytics Dashboard")
st.caption("European Bank Retail Portfolio · France · Spain · Germany · FY2025")

# ------------------------------------------------------------------
# KPI ROW (dynamic — recomputed on every filter change)
# ------------------------------------------------------------------
total_customers = len(df)
churned = int(df["Exited"].sum())
churn_rate = churned / total_customers * 100

hv = df[df["Balance"] > 100000]
hv_churn_ratio = (hv["Exited"].mean() * 100) if len(hv) else 0.0

active_churn = df[df["IsActiveMember"] == 1]["Exited"].mean() * 100 if (df["IsActiveMember"] == 1).any() else 0
inactive_churn = df[df["IsActiveMember"] == 0]["Exited"].mean() * 100 if (df["IsActiveMember"] == 0).any() else 0
engagement_drop = inactive_churn - active_churn

total_balance = df["Balance"].sum()
churned_balance = df[df["Exited"] == 1]["Balance"].sum()
balance_at_risk_pct = (churned_balance / total_balance * 100) if total_balance else 0

geo_stats = df.groupby("Geography").agg(Customers=("Exited", "count"), ChurnRate=("Exited", "mean"))
geo_stats["ShareOfBase"] = geo_stats["Customers"] / total_customers * 100
geo_stats["RiskIndex"] = geo_stats["ChurnRate"] * 100 * geo_stats["ShareOfBase"] / 100
top_geo_risk = geo_stats["RiskIndex"].idxmax() if len(geo_stats) else "—"

k1, k2, k3, k4, k5, k6 = st.columns(6)
kpi_defs = [
    (k1, "Overall Churn Rate", f"{churn_rate:.1f}%", f"{churned:,} of {total_customers:,} customers"),
    (k2, "High-Value Churn Ratio", f"{hv_churn_ratio:.1f}%", f"{len(hv):,} customers with balance > €100k"),
    (k3, "Engagement Drop", f"+{engagement_drop:.1f} pts", f"Inactive {inactive_churn:.1f}% vs Active {active_churn:.1f}%"),
    (k4, "Balance at Risk", f"{balance_at_risk_pct:.1f}%", f"€{churned_balance/1e6:,.1f}M of €{total_balance/1e6:,.1f}M total"),
    (k5, "Highest Risk Market", f"{top_geo_risk}", "By Geographic Risk Index"),
    (k6, "Avg. Products Held", f"{df['NumOfProducts'].mean():.2f}", f"Range: {df['NumOfProducts'].min()}–{df['NumOfProducts'].max()}"),
]
for col, label, value, sub in kpi_defs:
    col.markdown(
        f"""<div class="kpi-card"><div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div><div class="kpi-sub">{sub}</div></div>""",
        unsafe_allow_html=True,
    )

st.write("")
tabs = st.tabs([
    "🏠 Overall Summary",
    "🌍 Geography Explorer",
    "🎂 Age & Tenure Comparison",
    "💎 High-Value Customer Explorer",
    "🔎 Drill-Down & Raw Data",
])

# ------------------------------------------------------------------
# TAB 1 — OVERALL CHURN SUMMARY
# ------------------------------------------------------------------
with tabs[0]:
    c1, c2 = st.columns([1, 1.3])

    with c1:
        st.subheader("Churn vs. Retention")
        fig = go.Figure(data=[go.Pie(
            labels=["Retained", "Churned"],
            values=[total_customers - churned, churned],
            hole=0.55,
            marker=dict(colors=[BLUE, RED]),
            textinfo="label+percent",
        )])
        fig.update_layout(
            showlegend=False, height=360, margin=dict(t=10, b=10, l=10, r=10),
            annotations=[dict(text=f"{churn_rate:.1f}%<br>churn", x=0.5, y=0.5, font_size=20, showarrow=False, font_color=NAVY)],
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Churn Rate by Key Segment Dimension")
        dim = st.selectbox(
            "Choose a dimension to compare",
            ["Geography", "Gender", "AgeGroup", "CreditBand", "TenureGroup", "BalanceSegment", "NumOfProducts", "ActiveLabel"],
            index=0,
        )
        order_map = {
            "Geography": GEO_ORDER, "AgeGroup": AGE_ORDER, "CreditBand": CREDIT_ORDER,
            "TenureGroup": TENURE_ORDER, "BalanceSegment": BALANCE_ORDER,
        }
        g = df.groupby(dim)["Exited"].agg(["mean", "count"]).reset_index()
        g["mean"] = g["mean"] * 100
        if dim in order_map:
            g[dim] = pd.Categorical(g[dim], categories=order_map[dim], ordered=True)
            g = g.sort_values(dim)
        else:
            g = g.sort_values(dim)
        fig2 = px.bar(
            g, x=dim, y="mean", text=g["mean"].round(1).astype(str) + "%",
            color="mean", color_continuous_scale=["#2E75B6", "#C00000"],
            labels={"mean": "Churn Rate (%)"},
        )
        fig2.update_traces(textposition="outside")
        fig2.add_hline(y=churn_rate, line_dash="dash", line_color="grey",
                        annotation_text=f"Filtered avg {churn_rate:.1f}%")
        fig2.update_layout(height=360, margin=dict(t=10, b=10), coloraxis_showscale=False)
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()
    st.subheader("Churned vs. Retained Customer Profile")
    prof = df.groupby("Status")[["CreditScore", "Age", "Tenure", "Balance", "NumOfProducts", "EstimatedSalary"]].mean().round(2)
    prof = prof.reindex(["Retained", "Churned"])
    st.dataframe(
        prof.style.format({"CreditScore": "{:.1f}", "Age": "{:.1f}", "Tenure": "{:.2f}",
                            "Balance": "€{:,.0f}", "NumOfProducts": "{:.2f}", "EstimatedSalary": "€{:,.0f}"})
        .background_gradient(cmap="Blues", axis=0),
        use_container_width=True,
    )

# ------------------------------------------------------------------
# TAB 2 — GEOGRAPHY EXPLORER
# ------------------------------------------------------------------
with tabs[1]:
    st.subheader("Geography-Wise Churn Visualization")
    geo_full = df.groupby("Geography").agg(
        Customers=("Exited", "count"), Churned=("Exited", "sum"), ChurnRate=("Exited", "mean")
    ).reindex([g for g in GEO_ORDER if g in df["Geography"].unique()])
    geo_full["ChurnRate"] *= 100
    geo_full["ShareOfBase"] = geo_full["Customers"] / total_customers * 100
    geo_full["ShareOfChurn"] = geo_full["Churned"] / max(churned, 1) * 100
    geo_full["RiskIndex"] = (geo_full["ChurnRate"] * geo_full["ShareOfBase"] / 100).round(2)

    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(
            geo_full.reset_index(), x="Geography", y="ChurnRate", color="Geography",
            color_discrete_map=PALETTE_GEO, text=geo_full["ChurnRate"].round(1).astype(str) + "%",
        )
        fig.update_traces(textposition="outside")
        fig.add_hline(y=churn_rate, line_dash="dash", line_color="grey")
        fig.update_layout(height=380, showlegend=False, title="Churn Rate by Geography")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.pie(
            df[df["Exited"] == 1], names="Geography", color="Geography",
            color_discrete_map=PALETTE_GEO, hole=0.45, title="Share of Churners by Geography",
        )
        fig.update_layout(height=380)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("##### Geography × Age Interaction (Churn Rate %)")
    pivot = df.pivot_table(index="Geography", columns="AgeGroup", values="Exited", aggfunc="mean") * 100
    pivot = pivot.reindex(index=[g for g in GEO_ORDER if g in pivot.index], columns=[a for a in AGE_ORDER if a in pivot.columns])
    fig = px.imshow(
        pivot, text_auto=".1f", color_continuous_scale="Reds", aspect="auto",
        labels=dict(color="Churn Rate (%)"),
    )
    fig.update_layout(height=320, margin=dict(t=10))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("##### Geography × Gender Interaction (Churn Rate %)")
    pivot2 = df.pivot_table(index="Geography", columns="Gender", values="Exited", aggfunc="mean") * 100
    pivot2 = pivot2.reindex(index=[g for g in GEO_ORDER if g in pivot2.index])
    fig2 = px.bar(pivot2.reset_index().melt(id_vars="Geography", var_name="Gender", value_name="ChurnRate"),
                  x="Geography", y="ChurnRate", color="Gender", barmode="group",
                  text_auto=".1f", color_discrete_sequence=[BLUE, GOLD])
    fig2.update_layout(height=340)
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("##### Geographic Risk Index")
    st.caption("Risk Index = Churn Rate × Share of Customer Base (normalised) — identifies markets posing the greatest *aggregate* exposure, not just the highest rate.")
    st.dataframe(
        geo_full[["Customers", "Churned", "ChurnRate", "ShareOfBase", "ShareOfChurn", "RiskIndex"]]
        .style.format({"ChurnRate": "{:.2f}%", "ShareOfBase": "{:.2f}%", "ShareOfChurn": "{:.2f}%", "RiskIndex": "{:.2f}"})
        .background_gradient(cmap="Reds", subset=["RiskIndex"]),
        use_container_width=True,
    )

# ------------------------------------------------------------------
# TAB 3 — AGE & TENURE COMPARISON
# ------------------------------------------------------------------
with tabs[2]:
    st.subheader("Age & Tenure Churn Comparison")
    c1, c2 = st.columns(2)
    with c1:
        g = df.groupby("AgeGroup")["Exited"].agg(["mean", "count"]).reindex(AGE_ORDER).dropna()
        g["mean"] *= 100
        fig = px.bar(g.reset_index(), x="AgeGroup", y="mean", text=g["mean"].round(1).astype(str) + "%",
                     color_discrete_sequence=[BLUE], title="Churn Rate by Age Group")
        fig.update_traces(textposition="outside", marker_color=[RED if x in ["46-60"] else BLUE for x in g.index])
        fig.update_layout(height=380, yaxis_title="Churn Rate (%)")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        g = df.groupby("TenureGroup")["Exited"].agg(["mean", "count"]).reindex(TENURE_ORDER).dropna()
        g["mean"] *= 100
        fig = px.bar(g.reset_index(), x="TenureGroup", y="mean", text=g["mean"].round(1).astype(str) + "%",
                     color_discrete_sequence=[BLUE], title="Churn Rate by Tenure Group")
        fig.update_traces(textposition="outside")
        fig.update_layout(height=380, yaxis_title="Churn Rate (%)")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("##### Age Group × Tenure Group Interaction (Churn Rate %)")
    pivot = df.pivot_table(index="AgeGroup", columns="TenureGroup", values="Exited", aggfunc="mean") * 100
    pivot = pivot.reindex(index=[a for a in AGE_ORDER if a in pivot.index], columns=[t for t in TENURE_ORDER if t in pivot.columns])
    fig = px.imshow(pivot, text_auto=".1f", color_continuous_scale="Reds", aspect="auto", labels=dict(color="Churn Rate (%)"))
    fig.update_layout(height=340, margin=dict(t=10))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("##### Product Holding vs. Churn")
    g = df.groupby("NumOfProducts")["Exited"].agg(["mean", "count"]).reset_index()
    g["mean"] *= 100
    fig = px.bar(g, x="NumOfProducts", y="mean", text=g["mean"].round(1).astype(str) + "% (n=" + g["count"].astype(str) + ")",
                 color_discrete_sequence=[NAVY])
    fig.update_traces(textposition="outside")
    fig.update_layout(height=340, yaxis_title="Churn Rate (%)", xaxis_title="Number of Products Held")
    st.plotly_chart(fig, use_container_width=True)

# ------------------------------------------------------------------
# TAB 4 — HIGH-VALUE CUSTOMER EXPLORER
# ------------------------------------------------------------------
with tabs[3]:
    st.subheader("High-Value Customer Churn Explorer")
    threshold = st.slider("Define 'high-value' as balance ≥ (€)", 0, 250000, 100000, step=5000)
    hv2 = df[df["Balance"] >= threshold]

    c1, c2, c3 = st.columns(3)
    c1.metric("High-Value Customers", f"{len(hv2):,}", f"{len(hv2)/total_customers*100:.1f}% of filtered base")
    c2.metric("High-Value Churn Rate", f"{hv2['Exited'].mean()*100:.1f}%" if len(hv2) else "—")
    c3.metric("Share of All Churners", f"{(hv2['Exited'].sum()/max(churned,1)*100):.1f}%" if len(hv2) else "—")

    st.markdown("##### Balance vs. Salary, Colored by Churn Status")
    sample = df.sample(min(3000, len(df)), random_state=42)
    fig = px.scatter(
        sample, x="Balance", y="EstimatedSalary", color="Status",
        color_discrete_map={"Retained": BLUE, "Churned": RED},
        opacity=0.55, hover_data=["Geography", "Age", "NumOfProducts"],
    )
    fig.add_vline(x=threshold, line_dash="dash", line_color=GREY, annotation_text="High-value threshold")
    fig.update_layout(height=440)
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("##### Revenue Exposure")
        labels = ["Total Balance", "Churned Customer Balance", "High-Value Churner Balance"]
        vals = [
            df["Balance"].sum() / 1e6,
            df[df["Exited"] == 1]["Balance"].sum() / 1e6,
            hv2[hv2["Exited"] == 1]["Balance"].sum() / 1e6,
        ]
        fig = go.Figure(go.Bar(x=labels, y=vals, marker_color=[GREY, RED, NAVY],
                                text=[f"€{v:,.0f}M" for v in vals], textposition="outside"))
        fig.update_layout(height=380, yaxis_title="€ Millions")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        st.markdown("##### Balance Segment Churn Comparison")
        g = df.groupby("BalanceSegment")["Exited"].agg(["mean", "count"]).reindex(BALANCE_ORDER).dropna()
        g["mean"] *= 100
        fig = px.bar(g.reset_index(), x="BalanceSegment", y="mean", text=g["mean"].round(1).astype(str) + "%",
                     color_discrete_sequence=[BLUE])
        fig.update_traces(marker_color=[GREY, BLUE, RED][:len(g)])
        fig.update_layout(height=380, yaxis_title="Churn Rate (%)")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("##### Top 15 Highest-Balance Churned Customers (Filtered View)")
    top_churners = df[df["Exited"] == 1].sort_values("Balance", ascending=False).head(15)
    st.dataframe(
        top_churners[["CustomerId", "Geography", "Gender", "Age", "Balance", "NumOfProducts", "EstimatedSalary", "IsActiveMember"]]
        .style.format({"Balance": "€{:,.0f}", "EstimatedSalary": "€{:,.0f}"}),
        use_container_width=True,
    )

# ------------------------------------------------------------------
# TAB 5 — DRILL-DOWN & RAW DATA
# ------------------------------------------------------------------
with tabs[4]:
    st.subheader("Drill-Down & Raw Data")
    st.caption("Explore the filtered customer-level records directly. All KPIs and charts above reflect the same filtered selection.")

    colA, colB, colC, colD = st.columns(4)
    colA.metric("Filtered Customers", f"{total_customers:,}")
    colB.metric("Filtered Churned", f"{churned:,}")
    colC.metric("Filtered Churn Rate", f"{churn_rate:.1f}%")
    colD.metric("Filtered Avg. Balance", f"€{df['Balance'].mean():,.0f}")

    sort_col = st.selectbox("Sort by", ["Balance", "Age", "CreditScore", "EstimatedSalary", "Tenure", "NumOfProducts"])
    sort_dir = st.radio("Direction", ["Descending", "Ascending"], horizontal=True)
    display_cols = ["CustomerId", "Geography", "Gender", "Age", "CreditScore", "Tenure", "Balance",
                     "NumOfProducts", "HasCrCard", "IsActiveMember", "EstimatedSalary", "Status",
                     "AgeGroup", "CreditBand", "TenureGroup", "BalanceSegment"]
    view = df[display_cols].sort_values(sort_col, ascending=(sort_dir == "Ascending"))
    st.dataframe(view, use_container_width=True, height=460)

    csv = view.to_csv(index=False).encode("utf-8")
    st.download_button("⬇ Download filtered data as CSV", csv, "filtered_churn_data.csv", "text/csv")

st.divider()
st.caption(
    "Data source: European_Bank_1.csv (10,000 customers, FY2025). "
    "Dashboard built for internal retention strategy and executive reporting. "
    "See accompanying research paper for full methodology and recommendations."
)
