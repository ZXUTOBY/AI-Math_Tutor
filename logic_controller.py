import glob
import os
import random
import time
from config import ASSETS_DIR, DATA_DIR
from utils import get_wav_duration, split_text_intro_body
from llm_service import get_math_solution, get_summarized_script, get_chat_response
from tts_service import generate_audio

# === Resource Loading ===
def load_assets(prefix, lang_code):
    pattern = f"{ASSETS_DIR}/{prefix}_{lang_code}_*.wav"
    files = glob.glob(pattern)
    return sorted(files)

ASSETS = {
    "Chinese": {"thinking": load_assets("thinking", "zh"), "qa": load_assets("qa", "zh")},
    "English": {"thinking": load_assets("thinking", "en"), "qa": load_assets("qa", "en")}
}

def get_example_images():
    """Scan data/ dir for images"""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR, exist_ok=True)
        return []
    extensions = ['*.jpg', '*.jpeg', '*.png', '*.bmp', '*.webp']
    files = []
    for ext in extensions:
        files.extend(glob.glob(os.path.join(DATA_DIR, ext)))
    return [[f] for f in sorted(files)]

# === Flow A: First-time Solve ===
def solve_first_time_flow(image, language):
    if image is None: return [[None, "Please upload or capture an image first."]], None, None

    # Stage 1: Warm-up
    fillers = ASSETS[language]["thinking"]
    filler_audio = random.choice(fillers) if fillers else None
    filler_duration = get_wav_duration(filler_audio)
    
    history = [[f"Analyze this image ({language})", None]]
    yield history, filler_audio, image 
    
    t_start = time.time()
    
    # Stage 2: Core calc & preview
    full_text = get_math_solution(image, language)
    intro_text, body_text = split_text_intro_body(full_text, language)
    preview_audio = generate_audio(intro_text, language)
    preview_duration = get_wav_duration(preview_audio)
    
    wait_1 = filler_duration - (time.time() - t_start) + 0.2
    if wait_1 > 0: time.sleep(wait_1)
    
    history[-1][1] = full_text 
    t_stage2 = time.time()
    yield history, preview_audio, image

    # Stage 3: Full explanation
    src_text = body_text if body_text else intro_text
    script = get_summarized_script(src_text, language)
    final_audio = generate_audio(script, language)
    
    wait_2 = preview_duration - (time.time() - t_stage2)
    if wait_2 > 0: time.sleep(wait_2)

    yield history, final_audio, image

# === Flow B: Chat QA ===
def chat_interaction_flow(message, history, image_state, language):
    if not message: return "", history, None

    new_history = history + [[message, None]]
    yield "", new_history, None # Clear input immediately

    # Stage 1: Warm-up
    qa_list = ASSETS[language]["qa"]
    qa_audio = random.choice(qa_list) if qa_list else None
    qa_duration = get_wav_duration(qa_audio)
    
    yield "", new_history, qa_audio
    t_qa_start = time.time()

    # Stage 2: Generate text & preview
    if image_state is None:
        full_resp = "请先上传题目图片。"
    else:
        full_resp = get_chat_response(history, message, image_state, language)
    
    new_history[-1][1] = full_resp
    intro_text, body_text = split_text_intro_body(full_resp, language)
    preview_audio = generate_audio(intro_text, language)
    preview_duration = get_wav_duration(preview_audio)

    wait_1 = qa_duration - (time.time() - t_qa_start) + 0.2
    if wait_1 > 0: time.sleep(wait_1)
    
    t_stage2 = time.time()
    yield "", new_history, preview_audio

    # Stage 3: Detailed summary
    if body_text:
        script = get_summarized_script(body_text, language) if len(body_text) > 100 else body_text
        final_audio = generate_audio(script, language)
        wait_2 = preview_duration - (time.time() - t_stage2)
        if wait_2 > 0: time.sleep(wait_2)
        yield "", new_history, final_audio