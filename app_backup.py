import streamlit as st
import pandas as pd
import os

st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💰",
    layout="wide"
)


st.title("💰 Personal Expense Tracker")
st.write("Track and manage your daily expenses.")

# Sidebar Navigation
st.sidebar.title("💰 Expense Tracker")

menu = st.sidebar.selectbox(
    "Navigation",
    ["Dashboard", "Add Expense", "Expense History"]
)


# CSV file
FILE = "expenses.csv"

# Load existing expenses
if os.path.exists(FILE):
    df = pd.read_csv(FILE)
else:
    df = pd.DataFrame(
        columns=["Name", "Category", "Amount", "Date"]
    )

if menu == "Add Expense":

    st.header("➕ Add New Expense")

elif menu == "Dashboard":

    st.header("📊 Dashboard")

elif menu == "Expense History":

    st.header("📋 Expense History")
# Input fields
expense_name = st.text_input("Expense Name")

category = st.selectbox(
    "Select Category",
    ["Food", "Travel", "Shopping", "Education", "Other"]
)

amount = st.number_input(
    "Enter Amount (₹)",
    min_value=0.0,
    step=10.0
)

expense_date = st.date_input("Select Date")

# Add expense button
if st.button("Add Expense"):

    if expense_name.strip() and amount > 0:

        new_expense = pd.DataFrame([{
            "Name": expense_name,
            "Category": category,
            "Amount": amount,
            "Date": str(expense_date)
        }])

        df = pd.concat([df, new_expense], ignore_index=True)

        df.to_csv(FILE, index=False)

        st.success("Expense saved successfully!")

        st.rerun()

    else:
        st.warning("Please enter a valid expense name and amount.")

# Display expenses
st.header("Your Expense History")

if not df.empty:
    st.dataframe(df, use_container_width=True)

    total = df["Amount"].sum()
    # Summary Cards
    col1, col2 = st.columns(2)

    with col1:
        st.metric("💰 Total Expenses", f"₹{total:.2f}")

    with col2:
        st.metric("📝 Total Records", len(df))


    st.metric("Total Expenses", f"₹{total:.2f}")

    # Category-wise expense chart
    st.subheader("📊 Category-wise Expenses")

    category_data = df.groupby("Category")["Amount"].sum()

    st.bar_chart(category_data)

    # Monthly Expense Summary
    st.subheader("📅 Monthly Expense Summary")

    # Convert date column into date format
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    # Extract month and year
    df["Month"] = df["Date"].dt.strftime("%B %Y")

    # Calculate monthly expenses
    monthly_data = df.groupby("Month")["Amount"].sum()

    # Display monthly expenses
    st.dataframe(monthly_data)

    
# Delete Expense
st.subheader("🗑️ Delete Expense")

if not df.empty:

    selected_expense = st.selectbox(
        "Select Expense to Delete",
        df.index,
        format_func=lambda i: (
            f"{df.loc[i, 'Name']} - ₹{df.loc[i, 'Amount']}"
        )
    )

    # Delete button
    if st.button("🗑️ Delete Selected Expense"):

        df = df.drop(selected_expense)

        df = df.reset_index(drop=True)

        df.to_csv(FILE, index=False)

        st.success("Expense deleted successfully!")

        st.rerun()

else:
    st.info("No expenses available to delete.")
