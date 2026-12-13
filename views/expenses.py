from datetime import date

import streamlit as st

import database
import logic


def expense_form(key, button, amount=0.0, day=None, category="Food", description=""):
    """One form used for both add and edit. Returns values when valid."""
    with st.form(key, clear_on_submit=(key == "add")):
        amount = st.number_input("Amount (₹)", min_value=0.0, value=amount, step=10.0)
        day = st.date_input("Date", value=day or date.today(), max_value=date.today())
        category = st.selectbox("Category", logic.CATEGORIES,
                                index=logic.CATEGORIES.index(category))
        description = st.text_input("Description", value=description).strip()
        if st.form_submit_button(button, type="primary"):
            error = logic.check_expense(amount, day, description)
            if error:
                st.error(error)
            else:
                return amount, str(day), category, description
    return None


def done(message):
    """Remember a message, then reload so the data is fresh."""
    st.session_state["message"] = message
    st.rerun()


def show():
    st.markdown('<div class="eyebrow">Money movement</div>', unsafe_allow_html=True)
    st.title("Transactions")
    st.markdown('<p class="page-subtitle">Record purchases and manage your transaction history.</p>', unsafe_allow_html=True)
    if "message" in st.session_state:
        st.success(st.session_state.pop("message"))
    add_tab, history_tab = st.tabs(["Add transaction", "Transaction history"])

    with add_tab:
        values = expense_form("add", "Add expense")
        if values:
            database.add_expense(*values)
            done("Expense added.")

    with history_tab:
        df = logic.load_expenses()
        if df.empty:
            st.info("No transactions yet.")
            return

        col1, col2, col3 = st.columns(3)
        picked = col1.multiselect("Category", logic.CATEGORIES)
        start = col2.date_input("From", value=date.fromisoformat(df["date"].min()))
        end = col3.date_input("To", value=date.today())
        search = st.text_input("Search description")

        df = df[df["date"].between(str(start), str(end))]
        if picked:
            df = df[df["category"].isin(picked)]
        if search:
            df = df[df["description"].str.contains(search, case=False, regex=False)]

        display = df[["date", "category", "amount", "description"]].copy()
        display["amount"] = display["amount"].map(lambda value: f"₹{value:,.2f}")
        st.dataframe(
            display.rename(columns={"date": "Date", "category": "Category",
                                    "amount": "Amount", "description": "Description"}),
            hide_index=True,
            width="stretch",
        )
        if df.empty:
            return

        st.subheader("Edit or delete")
        labels = {r.id: f"{r.date} | {r.category} | ₹{r.amount:,.2f} | {r.description}"
                  for r in df.itertuples()}
        chosen = st.selectbox("Choose a transaction", list(labels), format_func=labels.get)
        row = df[df["id"] == chosen].iloc[0]
        values = expense_form(f"edit_{chosen}", "Save changes", float(row["amount"]),
                              date.fromisoformat(row["date"]), row["category"],
                              row["description"])
        if values:
            database.update_expense(int(chosen), *values)
            done("Changes saved.")
        sure = st.checkbox("I want to delete this expense", key=f"sure_{chosen}")
        if st.button("Delete expense", disabled=not sure):
            database.delete_expense(int(chosen))
            done("Expense deleted.")
            