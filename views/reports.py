import plotly.express as px
import streamlit as st

import logic


def safe_text(text):
    """Stop spreadsheet apps running a description as a formula (CSV injection)."""
    return "'" + text if text.startswith(("=", "+", "-", "@")) else text


def show():
    df = logic.load_expenses()
    st.markdown('<div class="eyebrow">Analysis</div>', unsafe_allow_html=True)
    st.title("Reports")
    st.markdown('<p class="page-subtitle">Review spending patterns and export your records.</p>', unsafe_allow_html=True)
    if df.empty:
        st.info("Reports appear after you add expenses.")
        return

    monthly = df.groupby("month", as_index=False)["amount"].sum()
    month = st.selectbox("Monthly summary", sorted(df["month"].unique(), reverse=True))
    chosen = df[df["month"] == month]

    c1, c2, c3 = st.columns(3)
    c1.metric("Period total", f"₹{chosen['amount'].sum():,.2f}")
    c2.metric("Transactions", f"{len(chosen):,}")
    c3.metric("Average transaction", f"₹{chosen['amount'].mean():,.2f}")

    st.markdown("### Monthly spending")
    chart = px.bar(
        monthly,
        x="month",
        y="amount",
        labels={"month": "", "amount": "Amount (₹)"},
        color_discrete_sequence=["#2f7d67"],
    )
    chart.update_layout(
        margin=dict(l=10, r=10, t=12, b=10),
        height=300,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        font=dict(family="DM Sans", color="#687386"),
    )
    chart.update_xaxes(type="category", showgrid=False)
    chart.update_yaxes(gridcolor="#edf0f4", zeroline=False)
    st.plotly_chart(chart, width="stretch", config={"displayModeBar": False})

    st.markdown("### Category breakdown")
    summary = chosen.groupby("category")["amount"].agg(["count", "sum"])
    summary = summary.sort_values("sum", ascending=False).rename(
        columns={"count": "Transactions", "sum": "Total"}
    )
    summary["Total"] = summary["Total"].map(lambda value: f"₹{value:,.2f}")
    st.dataframe(summary, width="stretch")

    export = df.drop(columns=["id", "month"])
    export["description"] = export["description"].map(safe_text)
    st.download_button("Download all expenses (CSV)", export.to_csv(index=False),
                       "expenses.csv", "text/csv")
    