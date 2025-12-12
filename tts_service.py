import os
import requests
import re
import tempfile
from config import TTS_API_URL, REF_AUDIO_PATH, REF_TEXT, REF_LANG
from utils import add_silence_to_wav

def clean_math_text(text: str, language: str = "Chinese") -> str:
    if not text: return ""
    clean = text.strip()

    # === 1. Complex Structure Regex ===
    # Fractions: \frac{a}{b}
    frac_pat = r"\\frac\s*\{(.+?)\}\s*\{(.+?)\}"
    if language == "Chinese":
        clean = re.sub(frac_pat, r" \2 分之 \1 ", clean)
        clean = re.sub(r"(\d+(?:\.\d+)?)\s*\\?%", r" 百分之\1 ", clean) # Percentages
        clean = re.sub(r"(\w+)\s*:\s*(\w+)", r" \1 比 \2 ", clean)    # Ratios
    else:
        clean = re.sub(frac_pat, r" \1 over \2 ", clean)
        clean = re.sub(r"(\d+(?:\.\d+)?)\s*\\?%", r" \1 percent ", clean)
        clean = re.sub(r"(\w+)\s*:\s*(\w+)", r" \1 to \2 ", clean)

    # === 2. Symbol Mapping ===
    if language == "Chinese":
        clean = clean.replace("\n", "。")
        replacements = {
            r"\\\(|\\\)": " ", r"\\\[|\\\]": "，", r"\(|\)": " ",
            r"\\times": " 乘以 ", r"\*": " 乘以 ", r"\\div": " 除以 ", r"/": " 除以 ",
            r"\+": " 加 ", "-": " 减 ", "=": " 等于 ", r"\\approx": " 约等于 ",
            r"\\leq": " 小于等于 ", r"\\geq": " 大于等于 ", ">": " 大于 ", "<": " 小于 ",
            r"\^2": " 的平方 ", r"\^3": " 的立方 ", r"\\sqrt": " 根号 ",
            r"\\pi": " 派 ", r"\\circ": " 度 ", r"°": " 度 "
        }
    else:
        clean = clean.replace("\n", ". ")
        replacements = {
            r"\\\(|\\\)": " ", r"\\\[|\\\]": ", ", r"\(|\)": " ",
            r"\\times": " times ", r"\*": " times ", r"\\div": " divided by ", r"/": " divided by ",
            r"\+": " plus ", "-": " minus ", "=": " equals ", r"\\approx": " approximately ",
            r"\\leq": " less or equal ", r"\\geq": " greater or equal ", ">": " greater ", "<": " less ",
            r"\^2": " squared ", r"\^3": " cubed ", r"\\sqrt": " square root of ",
            r"\\pi": " pi ", r"\\circ": " degrees ", r"°": " degrees "
        }

    for pat, repl in replacements.items():
        clean = re.sub(pat, repl, clean)

    clean = re.sub(r'[\\{}_$]', ' ', clean)
    clean = re.sub(r'\s+', ' ', clean).strip()

    # === 3. Enforce End Punctuation ===
    end_marks = r'[。？！]$' if language == "Chinese" else r'[.?!]$'
    if not re.search(end_marks, clean):
        clean += "。" if language == "Chinese" else "."

    return clean

def generate_audio(text: str, language: str) -> str | None:
    abs_ref = os.path.abspath(REF_AUDIO_PATH)
    if not os.path.exists(abs_ref): return None
    
    clean_text = clean_math_text(text, language)
    if not clean_text: return None

    payload = {
        "text": clean_text,
        "text_lang": "zh" if language == "Chinese" else "en",
        "ref_audio_path": abs_ref,
        "prompt_text": REF_TEXT,
        "prompt_lang": REF_LANG,
        "speed": 1.0
    }
    
    try:
        resp = requests.post(f"{TTS_API_URL}/tts", json=payload, stream=True)
        if resp.status_code == 200:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as fp:
                out_path = fp.name
            with open(out_path, "wb") as f:
                for chunk in resp.iter_content(1024): f.write(chunk)
            
            add_silence_to_wav(out_path, 0.8)
            return out_path
    except Exception as e:
        print(f"TTS Error: {e}")
    return None