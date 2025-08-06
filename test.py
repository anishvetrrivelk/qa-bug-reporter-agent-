import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()  # Load your .env file

genai.configure(api_key=os.getenv("AIzaSyBeNEsJjYYCTwgiaotRprMcDsfh0c74sr8"))

models = genai.list_models()

print("\n🧠 Available Gemini Models:\n")
for model in models:
    print(f"🧩 Model: {model.name}")
    print(f"🔧 Supported methods: {model.supported_generation_methods}")
    print("—" * 50)
