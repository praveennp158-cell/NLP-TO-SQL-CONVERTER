from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def explain_result(user_query, columns, rows):
    """
    Converts raw SQL query results into a short, plain-English
    explanation for a non-technical user.
    """

    if not rows:
        return "No results were found for this query."

    result_preview = {
        "columns": columns,
        "sample_rows": rows[:5]
    }

    prompt = f"""
User Question:
{user_query}

Query Result (sample):
{result_preview}

Task:
Explain this result in 2-3 simple sentences for a non-technical business user.
Do not mention SQL or databases.
Be concise and clear.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    explanation = response.choices[0].message.content.strip()

    return explanation
