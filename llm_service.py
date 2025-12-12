from openai import OpenAI
from config import LOCAL_OPENAI_BASE_URL, LOCAL_OPENAI_API_KEY, QWEN_MODEL_NAME
from prompts import MATH_PROMPTS, SUMMARY_PROMPTS
from utils import pil_to_base64_data_url
from PIL import Image

client = OpenAI(base_url=LOCAL_OPENAI_BASE_URL, api_key=LOCAL_OPENAI_API_KEY)

# === Math Solution Generation ===
def get_math_solution(image: Image.Image, language: str) -> str:
    prompts = MATH_PROMPTS.get(language, MATH_PROMPTS["English"])
    image_url = pil_to_base64_data_url(image)
    try:
        response = client.chat.completions.create(
            model=QWEN_MODEL_NAME,
            messages=[
                {"role": "system", "content": prompts["system"]},
                {"role": "user", "content": [{"type": "text", "text": prompts["user"]}, {"type": "image_url", "image_url": {"url": image_url}}]},
            ],
        )
        return response.choices[0].message.content.strip()
    except Exception as e: return f"Error: {e}"

# === Script Summarization ===
def get_summarized_script(full_text: str, language: str) -> str:
    sys_prompt = SUMMARY_PROMPTS.get(language, SUMMARY_PROMPTS["English"])
    instruction = "Convert this body text into a spoken script. JUMP STRAIGHT INTO THE LOGIC. NO INTRO."
    try:
        response = client.chat.completions.create(
            model=QWEN_MODEL_NAME,
            messages=[
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": f"{instruction}\n\nText:\n{full_text}"},
            ],
            temperature=0.7,
        )
        return response.choices[0].message.content.strip()
    except: return full_text[:200]

# === Chat Response ===
def get_chat_response(history, user_input, image, language):
    sys_text = "You are a patient Math Tutor." if language == "English" else "你是一位耐心的数学老师。"
    messages = [{"role": "system", "content": sys_text}]

    if image:
        img_url = pil_to_base64_data_url(image)
        messages.append({"role": "user", "content": [{"type": "text", "text": "Context: Math problem."}, {"type": "image_url", "image_url": {"url": img_url}}]})

    for h in history:
        if h[0]: messages.append({"role": "user", "content": h[0]})
        if h[1]: messages.append({"role": "assistant", "content": h[1]})
    
    messages.append({"role": "user", "content": user_input})

    try:
        response = client.chat.completions.create(
            model=QWEN_MODEL_NAME, messages=messages, temperature=0.7, max_tokens=600
        )
        return response.choices[0].message.content.strip()
    except Exception as e: return f"Error: {e}"