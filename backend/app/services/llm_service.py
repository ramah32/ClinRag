import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def call_llm(prompt: str) -> str:
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",  # fast + cost-efficient

            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a strict clinical decision support AI. "
                        "You must follow all instructions exactly, be concise, "
                        "and avoid repetition."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.1,        # 🔥 more deterministic (important for medical)
            max_tokens=350,         # 🔥 avoid cutoff but still controlled
            top_p=0.9,
        )

        content = response.choices[0].message.content.strip()

        if len(content) > 3000:
            content = content[:3000]

        return content

    except Exception as e:
        return f"LLM Error: {str(e)}"