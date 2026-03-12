import google.generativeai as genai

def ask_cloud(prompt, api_key, model="gemini-2.0-flash-exp"):
    try:
        client = genai.Client(api_key=api_key)
        return client.models.generate_content(model=model, contents=prompt).text
    except Exception as e:
        return f"Error calling Google AI: {e}"