"""Validation and Pandas calculations."""
from datetime import date

import pandas as pd
import streamlit as st

import database

CATEGORIES = ["Food", "Travel", "Shopping", "Education",
              "Entertainment", "Healthcare", "Others"]
COLORS = ["#2F7D67", "#4E6F8A", "#C68A55", "#7A65A4", "#5D9EA6", "#B56B72", "#8A919C"]


def check_expense(amount, day, description):
    """Return an error message, or None if the input is fine."""
    if not 0 < amount <= 1_000_000:
        return "Enter an amount between ₹0.01 and ₹10,00,000."
    if day > date.today():
        return "The date cannot be in the future."
    if len(description) > 100:
        return "Keep the description under 100 characters."
    return None


def load_expenses():
    """Database rows as a DataFrame, with a month column like 2026-12."""
    df = pd.DataFrame(database.get_expenses(),
                      columns=["id", "amount", "date", "category", "description"])
    df["month"] = df["date"].str[:7]
    return df


def show_budget(spent, limit):
    """Show remaining money and a warning at 80% and above 100%."""
    if not limit:
        st.info("Set a budget on the Budget page.")
        return
    used = spent / limit
    st.progress(min(used, 1.0), text=f"{used:.0%} of ₹{limit:,.2f} used")
    if used > 1:
        st.error(f"Over budget by ₹{spent - limit:,.2f}")
    elif used >= 0.8:
        st.warning(f"Careful, only ₹{limit - spent:,.2f} left.")
    else:
        st.success(f"₹{limit - spent:,.2f} remaining")