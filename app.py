
import streamlit as st
import pandas as pd
import os

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# ==========================================
# 2. CONSTANTS
# ==========================================

FILE = "expenses.csv"

COLUMNS = ["Name", "Category", "Amount", "Date"]

CATEGORIES = [
    "Food",
    "Travel",
    "Shopping",
    "Education",
    "Other"
]


# ==========================================
# 3. LOAD EXPENSE DATA
# ==========================================

def load_expenses():

    if os.path.exists(FILE):

        try:
            data = pd.read_csv(FILE)

            # Check required columns
            if all(column in data.columns for column in COLUMNS):

                data = data[COLUMNS]

                data["Amount"] = pd.to_numeric(
                    data["Amount"],
                    errors="coerce"
                ).fillna(0)

                return data

        except (pd.errors.EmptyDataError, pd.errors.ParserError):
            pass

    return pd.DataFrame(columns=COLUMNS)


# ==========================================
# 4. SAVE EXPENSE DATA
# ==========================================

def save_expenses(data):

    data.to_csv(FILE, index=False)


# Load data
df = load_expenses()


# ==========================================
# 5. SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("💰 Expense Tracker")

st.sidebar.write("Manage your daily expenses.")

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Add Expense",
        "Expense History"
    ],
    index=0
)

st.sidebar.divider()

st.sidebar.info(
    "Track your spending and manage your money easily."
)


# ==========================================
# 6. MAIN TITLE
# ==========================================

st.title("💰 Personal Expense Tracker")

st.write("Track and manage your daily expenses.")


# ==========================================
# 7. DASHBOARD PAGE
# ==========================================

if menu == "Dashboard":

    st.header("📊 Dashboard")

    if not df.empty:

        # Calculate total expenses
        total = df["Amount"].sum()

        # Summary Cards
        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "💰 Total Expenses",
                f"₹{total:,.2f}"
            )

        with col2:

            st.metric(
                "📝 Total Records",
                len(df)
            )

        st.divider()

        # Category-wise Expense Chart
        st.subheader("📊 Category-wise Expenses")

        category_data = (
            df.groupby("Category")["Amount"]
            .sum()
            .sort_values(ascending=False)
        )

        st.bar_chart(category_data)

        st.divider()

        # Monthly Expense Summary
        st.subheader("📅 Monthly Expense Summary")

        monthly_df = df.copy()

        monthly_df["Date"] = pd.to_datetime(
            monthly_df["Date"],
            errors="coerce"
        )

        monthly_df = monthly_df.dropna(subset=["Date"])

        monthly_df["Month"] = monthly_df["Date"].dt.strftime(
            "%B %Y"
        )

        monthly_data = (
            monthly_df.groupby("Month")["Amount"]
            .sum()
            .reset_index()
        )

        st.dataframe(
            monthly_data,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No expenses available. Please add your first expense!"
        )


# ==========================================
# 8. ADD EXPENSE PAGE
# ==========================================

elif menu == "Add Expense":

    st.header("➕ Add New Expense")

    st.write("Enter your expense details below.")

    with st.form("expense_form", clear_on_submit=True):

        expense_name = st.text_input(
            "Expense Name",
            placeholder="Example: Lunch, Books, Bus ticket"
        )

        category = st.selectbox(
            "Select Category",
            CATEGORIES
        )

        amount = st.number_input(
            "Enter Amount (₹)",
            min_value=0.0,
            step=10.0,
            format="%.2f"
        )

        expense_date = st.date_input(
            "Select Date"
        )

        submit = st.form_submit_button(
            "➕ Add Expense",
            use_container_width=True
        )

    if submit:

        if not expense_name.strip():

            st.warning("Please enter an expense name.")

        elif amount <= 0:

            st.warning("Amount must be greater than zero.")

        else:

            new_expense = pd.DataFrame([{
                "Name": expense_name.strip(),
                "Category": category,
                "Amount": amount,
                "Date": str(expense_date)
            }])

            df = pd.concat(
                [df, new_expense],
                ignore_index=True
            )

            save_expenses(df)

            st.success("Expense added successfully! 🎉")

            st.rerun()


# ==========================================
# 9. EXPENSE HISTORY PAGE
# ==========================================

elif menu == "Expense History":

    st.header("📋 Expense History")

    if not df.empty:

        st.write("Here are all your recorded expenses.")

        # Display expense table
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # Total Expense
        total = df["Amount"].sum()

        st.metric(
            "Total Expenses",
            f"₹{total:,.2f}"
        )

        # Delete Expense
        st.subheader("🗑️ Delete Expense")

        selected_expense = st.selectbox(
            "Select an expense to delete",
            df.index,
            format_func=lambda i: (
                f"{df.loc[i, 'Name']} | "
                f"{df.loc[i, 'Category']} | "
                f"₹{df.loc[i, 'Amount']:.2f} | "
                f"{df.loc[i, 'Date']}"
            )
        )

        if st.button(
            "🗑️ Delete Selected Expense",
            use_container_width=True
        ):

            df = df.drop(selected_expense)

            df = df.reset_index(drop=True)

            save_expenses(df)

            st.success("Expense deleted successfully!")

            st.rerun()

    else:

        st.info("No expenses available in your history.")


# ==========================================
# 10. FOOTER
# ==========================================

st.sidebar.caption("Personal Expense Tracker | Built with Python")
