import google.generativeai as genai
from config import API_KEY

genai.configure(api_key=API_KEY)

for m in genai.list_models():
    print(m.name, m.supported_generation_methods)
