from datetime import date

import plotly.express as px
import streamlit as st

import database
import logic


def show():
    month = date.today().strftime("%Y-%m")
    df = logic.load_expenses()
    monthly = df[df["month"] == month].copy()
    spent = monthly["amount"].sum()
    today_spent = monthly.loc[monthly["date"] == str(date.today()), "amount"].sum()
    limit = database.get_budget(month)
    by_category = monthly.groupby("category", as_index=False)["amount"].sum()

    st.markdown('<div class="eyebrow">Financial overview</div>', unsafe_allow_html=True)
    st.title(f"{date.today():%B %Y}")
    st.markdown('<p class="page-subtitle">A clear snapshot of your spending this month.</p>', unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total spent", f"₹{spent:,.2f}")
    col2.metric("Spent today", f"₹{today_spent:,.2f}")
    col3.metric("Monthly budget", f"₹{limit:,.2f}" if limit else "Not set")
    col4.metric("Transactions", f"{len(monthly):,}")

    left, right = st.columns([1.55, 1], gap="large")

    with left:
        st.markdown("### Spending activity")
        if monthly.empty:
            st.info("No spending recorded this month.")
        else:
            daily = monthly.groupby("date", as_index=False)["amount"].sum()
            chart = px.bar(
                daily,
                x="date",
                y="amount",
                labels={"date": "", "amount": "Amount (₹)"},
                color_discrete_sequence=["#2f7d67"],
            )
            chart.update_layout(
                margin=dict(l=10, r=10, t=12, b=10),
                height=320,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False,
                font=dict(family="DM Sans", color="#687386"),
                bargap=0.45,
            )
            chart.update_xaxes(showgrid=False)
            chart.update_yaxes(gridcolor="#edf0f4", zeroline=False)
            st.plotly_chart(chart, width="stretch", config={"displayModeBar": False})

    with right:
        st.markdown("### Budget usage")
        if not limit:
            st.info("Set a monthly budget to track progress.")
        else:
            used = spent / limit
            remaining = limit - spent
            st.metric("Remaining", f"₹{abs(remaining):,.2f}" if remaining >= 0 else f"-₹{abs(remaining):,.2f}")
            st.progress(min(used, 1.0), text=f"{used:.0%} used")
            if used > 1:
                st.caption(f"Over budget by ₹{spent - limit:,.2f}")
            elif used >= 0.8:
                st.caption(f"₹{remaining:,.2f} remaining")
            else:
                st.caption(f"₹{remaining:,.2f} remaining")

        if not by_category.empty:
            top = by_category.sort_values("amount", ascending=False).iloc[0]
            st.markdown(
                f'<div class="status-card" style="margin-top:12px">'
                f'<div class="label">Highest spending category</div>'
                f'<div class="value">{top["category"]}</div>'
                f'<div style="color:#687386;margin-top:4px">₹{top["amount"]:,.2f}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    if not monthly.empty:
        st.markdown("### Recent transactions")
        recent = monthly.sort_values(["date", "id"], ascending=[False, False]).head(6)
        display = recent[["date", "category", "description", "amount"]].copy()
        display["amount"] = display["amount"].map(lambda value: f"₹{value:,.2f}")
        st.dataframe(
            display.rename(columns={"date": "Date", "category": "Category",
                                    "description": "Description", "amount": "Amount"}),
            width="stretch",
            hide_index=True,
        )
    