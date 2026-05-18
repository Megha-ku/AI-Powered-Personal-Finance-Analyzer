import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

def generate_insights(user_data, total_expense):

    summary = user_data.groupby("category")["amount"].sum().to_dict()

    prompt = f"""
    You are a financial advisor AI.

    Expense breakdown:
    {summary}

    Total expense: {total_expense}

    Give:
    - 1 insights
    - 1 saving tips
    
    """

    try:
        response = client.models.generate_content(
         model="gemini-2.5-flash",


            contents=prompt
        )

        return response.text

    except Exception as e:
        return f"AI Insights temporarily unavailable:\n{e}"
