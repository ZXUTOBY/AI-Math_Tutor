import os
import json
import glob
import time
import random
import re
from collections import defaultdict
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm import tqdm

from config import QWEN_MODEL_NAME, ASSETS_DIR
from prompts import MATH_PROMPTS
from llm_service import client, get_summarized_script
from tts_service import generate_audio
from utils import get_wav_duration, split_text_intro_body

# === Configuration ===
EVAL_ROOT = "eval_data"
OUTPUT_CSV = "latency_report.csv"
OUTPUT_IMG = "latency_timeline.png"
SAMPLES_PER_GROUP = 10  # Total samples to test per folder (e.g., "1-3")

# === Pipeline Simulation ===
def simulate_pipeline(question, options, grade):
    """
    Fully simulates the App's data flow without extra evaluation instructions.
    """
    timeline = {}
    
    # 1. Start global timer
    t_start = time.time()
    
    # 2. Simulate Stage 1: Play Warm-up (Filler)
    fillers = glob.glob(os.path.join(ASSETS_DIR, "thinking_zh_*.wav"))
    if fillers:
        filler_path = random.choice(fillers)
        filler_duration = get_wav_duration(filler_path)
    else:
        filler_duration = 5.0 
    
    timeline['filler_duration'] = filler_duration

    # 3. Simulate Stage 2: LLM Generation + Intro TTS
    prompts = MATH_PROMPTS["Chinese"]
    system_prompt = prompts["system"]
    
    user_content_prefix = prompts["user"] 
    full_user_content = f"{user_content_prefix}\n{question}\nOptions: {options}\nGrade: {grade}"
    
    t_llm_start = time.time()
    try:
        response = client.chat.completions.create(
            model=QWEN_MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": full_user_content},
            ],
            temperature=0.7, 
        )
        full_text = response.choices[0].message.content.strip()
    except Exception as e:
        print(f"LLM Error: {e}")
        return None
    
    intro_text, body_text = split_text_intro_body(full_text, "Chinese")
    
    intro_audio_path = generate_audio(intro_text, "Chinese")
    t_intro_ready = time.time() 
    
    intro_duration = get_wav_duration(intro_audio_path)
    timeline['intro_duration'] = intro_duration
    
    # === Gap 1 ===
    time_consumed_1 = t_intro_ready - t_start
    gap_1 = time_consumed_1 - filler_duration
    timeline['gap_1'] = gap_1

    # 4. Simulate Stage 3: LLM Summary + Body TTS
    t_body_start = time.time()
    
    if body_text:
        script = get_summarized_script(body_text, "Chinese")
        body_audio_path = generate_audio(script, "Chinese")
    else:
        script = ""
        body_audio_path = None
        
    t_body_ready = time.time()
    
    # === Gap 2 ===
    body_gen_time = t_body_ready - t_body_start
    gap_2 = body_gen_time - intro_duration
    timeline['gap_2'] = gap_2
    
    timeline['text_len'] = len(full_text)
    
    return timeline

# === Main Program ===
def run_latency_test():
    group_folders = sorted(glob.glob(os.path.join(EVAL_ROOT, "*")))
    results = []
    
    print(f"⏱️ Starting Real-World Latency Test (Balanced Selection)...")
    
    for folder in group_folders:
        if not os.path.isdir(folder): continue
        group_name = os.path.basename(folder)
        
        # 1. Collect all files and group by specific grade
        all_files = glob.glob(os.path.join(folder, "*.json"))
        if not all_files: continue

        files_by_grade = defaultdict(list)
        for f in all_files:
            # Extract specific grade: problem_10_012.json -> 10
            match = re.search(r'problem_(\d+)_', os.path.basename(f))
            if match:
                g = int(match.group(1))
                files_by_grade[g].append(f)
            else:
                files_by_grade["unknown"].append(f)
        
        # 2. Calculate distribution (Target: 10 per group folder)
        grades = sorted([k for k in files_by_grade.keys() if isinstance(k, int)])
        if not grades: continue # Skip if no valid files

        num_grades = len(grades)
        base_count = SAMPLES_PER_GROUP // num_grades
        remainder = SAMPLES_PER_GROUP % num_grades

        selected_files = []
        
        # Distribute: Add remainder to the LAST grades (e.g., 1,2,3 -> 3,3,4)
        for i, g in enumerate(grades):
            # If current index is in the last 'remainder' elements, add 1
            extra = 1 if i >= (num_grades - remainder) else 0
            count_needed = base_count + extra
            
            # Select files (take first N)
            selected_files.extend(files_by_grade[g][:count_needed])

        print(f"Testing Group {group_name} ({len(selected_files)} items, Grades: {grades})...")
        
        # 3. Run Simulation
        for json_file in tqdm(selected_files):
            try:
                # Re-extract grade for context
                filename = os.path.basename(json_file)
                match = re.search(r'problem_(\d+)_', filename)
                specific_grade = match.group(1) if match else group_name

                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                metrics = simulate_pipeline(
                    data.get("question", ""),
                    data.get("options", ""),
                    specific_grade
                )
                
                if metrics:
                    results.append({
                        "grade": int(specific_grade) if specific_grade.isdigit() else specific_grade,
                        "group": group_name,
                        "file": filename,
                        "gap_1": metrics['gap_1'],
                        "gap_2": metrics['gap_2'],
                        "filler_len": metrics['filler_duration'],
                        "intro_len": metrics['intro_duration'],
                        "total_text_len": metrics['text_len']
                    })
            except Exception as e:
                print(f"Error processing {json_file}: {e}")

    # === Analysis & Plotting ===
    if results:
        df = pd.DataFrame(results)
        if pd.api.types.is_numeric_dtype(df['grade']):
            df = df.sort_values(by="grade")
        
        df.to_csv(OUTPUT_CSV, index=False)
        
        print("\n" + "="*30)
        print("⚡ Real-World Latency Report")
        print("="*30)
        
        avg_gap1 = df["gap_1"].mean()
        avg_gap2 = df["gap_2"].mean()
        
        print(f"Gap 1 (Warm-up -> Intro): {avg_gap1:+.2f}s")
        print(f"Gap 2 (Intro -> Body): {avg_gap2:+.2f}s")
        print(f"Avg Generated Length: {df['total_text_len'].mean():.0f} chars")

        plt.figure(figsize=(12, 6))
        
        plot_df = df.copy()
        plot_df["Wait_Time_1"] = plot_df["gap_1"].apply(lambda x: max(0, x))
        plot_df["Wait_Time_2"] = plot_df["gap_2"].apply(lambda x: max(0, x))
        
        melted = plot_df.melt(id_vars=["grade"], value_vars=["Wait_Time_1", "Wait_Time_2"], 
                              var_name="Stage", value_name="Silence_Seconds")
        
        melted["Stage"] = melted["Stage"].replace({"Wait_Time_1": "After Filler", "Wait_Time_2": "After Intro"})

        sns.boxplot(x="grade", y="Silence_Seconds", hue="Stage", data=melted, palette="RdYlGn_r")
        plt.title("User Waiting Time (Silence Gaps) per Grade")
        plt.ylabel("Seconds of Silence (Lower is Better)")
        plt.axhline(0, color='gray', linestyle='--', alpha=0.5)
        
        plt.savefig(OUTPUT_IMG)
        print(f"📊 Chart saved: {OUTPUT_IMG}")

if __name__ == "__main__":
    run_latency_test()