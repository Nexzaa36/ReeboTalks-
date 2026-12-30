
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()


class GroqService:

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        self.model = os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-20b"
        )

        if not api_key:
            raise ValueError("GROQ_API_KEY is missing from .env")

        self.client = Groq(api_key=api_key)

    def generate_response(self, prompt, temperature=0.2):

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=temperature
            )

            return response.choices[0].message.content

        except Exception as error:
            print("Groq API Error:", error)
            raise


if __name__ == "__main__":

    print("\n========== REEBOTALKS GROQ TEST ==========\n")

    groq_service = GroqService()

    response = groq_service.generate_response(
        "Introduce yourself as ReeboTalks, "
        "an AI-powered conversational data analysis assistant."
    )

    print(response)

    print("\n========== TEST COMPLETED ==========\n")
