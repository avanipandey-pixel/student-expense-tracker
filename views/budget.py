from datetime import date

import streamlit as st

import database
import logic


def show():
    month = date.today().strftime("%Y-%m")
    current = database.get_budget(month)
    df = logic.load_expenses()
    spent = df[df["month"] == month]["amount"].sum()

    st.markdown('<div class="eyebrow">Monthly plan</div>', unsafe_allow_html=True)
    st.title("Budget")
    st.markdown('<p class="page-subtitle">Set a spending limit and monitor it throughout the month.</p>', unsafe_allow_html=True)

    left, right = st.columns([1, 1.35], gap="large")
    with left:
        st.markdown("### Monthly limit")
        amount = st.number_input(
            f"Budget for {date.today():%B %Y} (₹)",
            min_value=0.0,
            value=float(current),
            step=500.0,
        )
        if st.button("Save budget", type="primary", width="stretch"):
            if amount > 0:
                database.set_budget(month, amount)
                current = amount
                st.success("Budget saved.")
            else:
                st.error("Budget must be more than zero.")

    with right:
        st.markdown("### Current position")
        if not current:
            st.info("Set a budget to see monthly usage.")
        else:
            remaining = current - spent
            used = spent / current
            c1, c2 = st.columns(2)
            c1.metric("Spent", f"₹{spent:,.2f}")
            c2.metric("Remaining", f"₹{abs(remaining):,.2f}" if remaining >= 0 else f"-₹{abs(remaining):,.2f}")
            st.progress(min(used, 1.0), text=f"{used:.0%} of budget used")
            if used > 1:
                st.error(f"Over budget by ₹{spent - current:,.2f}")
            elif used >= 0.8:
                st.warning("Approaching your monthly limit.")
            else:
                st.success("You are within your monthly budget.")
    