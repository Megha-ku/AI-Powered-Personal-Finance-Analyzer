import streamlit as st
import pandas as pd
import os

from utils import *
from ai_utils import generate_insights

#  PAGE CONFIG 
st.set_page_config(page_title="AI Expense Tracker", layout="wide")

#  SESSION 
if "user" not in st.session_state:
    st.session_state["user"] = None

#  FILE PATHS 
USER_FILE = "data/users.csv"
EXP_FILE = "data/expenses.csv"
SAL_FILE = "data/salary.csv"

#  LOAD CSV 
def load_csv(file, columns):
    if os.path.exists(file):
        return pd.read_csv(file)
    else:
        df = pd.DataFrame(columns=columns)
        df.to_csv(file, index=False)
        return df

users_df = load_csv(USER_FILE, ["email", "password"])
exp_df = load_csv(EXP_FILE, ["email", "category", "amount", "date"])
sal_df = load_csv(SAL_FILE, ["email", "salary"])

#  TITLE
st.title("💰 AI Expense Tracker")

#  LOGIN / SIGNUP
if st.session_state["user"] is None:

    choice = st.radio("Select Option", ["Login", "Signup"])

    if choice == "Signup":
        st.subheader("Create Account")

        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Signup"):
            if email in users_df["email"].values:
                st.error("User already exists!")
            else:
                pd.DataFrame([{
                    "email": email,
                    "password": password
                }]).to_csv(USER_FILE, mode="a", header=False, index=False)

                st.success("Account created! Please login.")

    else:
        st.subheader("Login")

        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            user = users_df[
                (users_df["email"] == email) &
                (users_df["password"] == password)
            ]

            if not user.empty:
                st.session_state["user"] = email
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("Invalid credentials")

#  DASHBOARD 
else:
    user_email = st.session_state["user"]
    st.success(f"Welcome, {user_email} 👋")

    menu = st.sidebar.selectbox(
        "Menu", ["Add Salary", "Add Expense", "Analysis"]
    )

    #  SALARY 
    if menu == "Add Salary":
        st.subheader("Salary Management")

        user_sal = sal_df[sal_df["email"] == user_email]

        if not user_sal.empty:
            current_salary = int(user_sal["salary"].values[0])
            st.info(f"Current Salary: {current_salary}")
        else:
            current_salary = 0

        new_salary = st.number_input("Enter Salary", value=current_salary, min_value=0)

        if st.button("Save Salary"):
            sal_df = sal_df[sal_df["email"] != user_email]

            new_row = pd.DataFrame([{
                "email": user_email,
                "salary": new_salary
            }])

            sal_df = pd.concat([sal_df, new_row], ignore_index=True)
            sal_df.to_csv(SAL_FILE, index=False)

            # Reload updated data
            sal_df = pd.read_csv(SAL_FILE)

            st.success("Salary updated successfully!")

    #  ADD EXPENSE 
    elif menu == "Add Expense":
        st.subheader("Add Expense")

        category = st.selectbox("Category", ["Food", "Travel", "Shopping", "Other"])
        amount = st.number_input("Amount", min_value=0)
        date = st.date_input("Date")

        if st.button("Add Expense"):
            pd.DataFrame([{
                "email": user_email,
                "category": category,
                "amount": amount,
                "date": date
            }]).to_csv(EXP_FILE, mode="a", header=False, index=False)

            st.success("Expense added successfully!")

    # ANALYSIS 
    elif menu == "Analysis":
        st.subheader("Expense Analysis")

        df = pd.read_csv(EXP_FILE)
        user_data = get_user_data(df, user_email)

        if user_data.empty:
            st.warning("No expense data available.")
        else:
            total_expense = user_data["amount"].sum()

            #  CHARTS 
            st.write("### 📊 Category-wise Expense")
            show_bar_chart(user_data)

            st.write("### 📈 Date-wise Expense Trend")
            show_line_chart(user_data)

            st.write("### 🥧 Financial Overview")
            salary, total, remaining = show_pie_chart(user_data, sal_df, user_email)

            #  SUMMARY 
            st.write("### 💰 Summary")
            st.write("Total Expense:", total_expense)

            if salary is not None:
                st.write("Salary:", salary)
                st.write("Remaining Balance:", remaining)
            else:
                st.warning("Please add salary for full analysis.")

            # AI INSIGHTS 
            st.write("### 🤖 AI Insights")

            if st.button("Generate Insights"):
                with st.spinner("Analyzing your expenses... 🤖"):
                    insights = generate_insights(user_data, total_expense)

                st.success("Insights Generated!")
                st.write(insights)

    #  LOGOUT 
    if st.sidebar.button("Logout"):
        st.session_state["user"] = None
        st.rerun()
