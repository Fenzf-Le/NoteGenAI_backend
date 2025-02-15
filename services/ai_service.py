import google.generativeai as genai
import os
from dotenv import load_dotenv
from fastapi import HTTPException

load_dotenv()
api_key = os.getenv('GEMINI_APIKEY')

def read_template(file_path):
    with open(file_path, 'r') as file:
        return file.read()

def generate_response(task_input: str, user_input: str):
    if not api_key:
        raise HTTPException(status_code=500, detail="API Key for Gemini is missing")
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")
    Prompt_Template = read_template('services/Prompt_Template.txt')
    if task_input == "summarize":
        task = "Provide a concise summary of the paragraph."
    elif task_input == "note":
        task = "List every important topics and key sentences."
    prompt = Prompt_Template.format(task_input=task, user_input=user_input)
    response = model.generate_content(prompt)
    return response.text