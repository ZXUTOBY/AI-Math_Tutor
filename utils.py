import base64
import io
import os
import wave
import contextlib
import re
from PIL import Image

# === Image Processing ===
def pil_to_base64_data_url(img: Image.Image) -> str:
    max_size = (1024, 1024)
    img.thumbnail(max_size, Image.Resampling.LANCZOS)
    if img.mode != 'RGB': img = img.convert('RGB')
    with io.BytesIO() as buffer:
        img.save(buffer, format="JPEG", quality=85)
        b64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return f"data:image/jpeg;base64,{b64}"

# === Audio Tools ===
def get_wav_duration(file_path):
    if not file_path or not os.path.exists(file_path): return 0
    try:
        with contextlib.closing(wave.open(file_path, 'r')) as f:
            return f.getnframes() / float(f.getframerate())
    except: return 0

def add_silence_to_wav(file_path, duration=0.8):
    """Append silence to end of WAV to prevent truncation."""
    try:
        with wave.open(file_path, 'rb') as wav_in:
            params = wav_in.getparams()
            frames = wav_in.readframes(wav_in.getnframes())
        
        silence_frames = int(params.framerate * duration)
        silence_data = b'\x00' * (silence_frames * params.nchannels * params.sampwidth)

        with wave.open(file_path, 'wb') as wav_out:
            wav_out.setparams(params)
            wav_out.writeframes(frames + silence_data)
        return True
    except Exception:
        return False

# === Text Tools ===
def split_text_intro_body(full_text, language):
    """Smartly split text into Intro and Body."""
    limit = 300
    window = full_text[:limit]
    cut_idx = -1
    
    if language == "Chinese":
        match = re.search(r'[：\n。？！]', window)
    else:
        match = re.search(r'[:\n]|\.\s', window)
        
    if match: cut_idx = match.end()

    if cut_idx != -1:
        intro = full_text[:cut_idx].strip()
        body = full_text[cut_idx:].strip()
        if len(body) < 5: return full_text, "" 
        return intro, body
    return full_text[:100] + "...", full_text