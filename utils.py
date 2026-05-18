import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
#chart+logic
def get_user_data(df, user_email):
    return df[df["email"] == user_email]

def show_bar_chart(user_data):
    cat_data = user_data.groupby("category")["amount"].sum()

    fig, ax = plt.subplots()
    ax.bar(cat_data.index, cat_data.values)
    ax.set_title("Category-wise Expense")

    st.pyplot(fig)

def show_line_chart(user_data):
    user_data["date"] = pd.to_datetime(user_data["date"], errors='coerce')
    date_data = user_data.groupby("date")["amount"].sum()

    fig, ax = plt.subplots(figsize=(10,5))
    ax.plot(date_data.index, date_data.values, marker='o')
    ax.set_title("Date-wise Expense")
    plt.xticks(rotation=45)
    plt.tight_layout()

    st.pyplot(fig)

def show_pie_chart(user_data, sal_df, user_email):
    user_sal = sal_df[sal_df["email"] == user_email]

    if not user_sal.empty:
        salary = int(user_sal["salary"].values[0])
        total_expense = user_data["amount"].sum()
        remaining = max(0, salary - total_expense)

        labels = ["Expense", "Remaining"]
        values = [total_expense, remaining]

        fig, ax = plt.subplots()
        ax.pie(values, labels=labels, autopct="%1.1f%%")
        ax.set_title("Expense vs Remaining")

        st.pyplot(fig)

        return salary, total_expense, remaining
    return None, None, None
