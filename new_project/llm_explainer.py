from openai import OpenAI

client = OpenAI(api_key="YOUR_API_KEY")

def generate_explanation(transaction_data, risk_score):
    prompt = f"""
    You are an AML (Anti-Money Laundering) assistant.

    Analyze the transaction and explain why it is risky.

    Transaction Details:
    {transaction_data}

    Risk Score: {risk_score}

    Give a short and clear explanation.
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )

    return response.choices[0].message.content