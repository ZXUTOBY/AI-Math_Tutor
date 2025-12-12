import os
import json
import glob
import re
import pandas as pd
from tqdm import tqdm

# Import from new architecture
from config import QWEN_MODEL_NAME
from llm_service import client

# === Configuration ===
EVAL_ROOT = "eval_data"
OUTPUT_REPORT = "evaluation_report.csv"

# === Core LLM Functions ===
def get_solver_answer(question_text, options_text, grade_level):
    system_prompt = "你是一个乐于助人的数学辅导老师。请提供清晰的、分步骤的解答。"

    user_content = (
        "请分步骤解答这个数学问题：\n\n"
        f"【年级】: {grade_level}\n"
        f"【题目】: {question_text}\n"
        f"【选项】: {options_text}\n\n"
        # Add instruction for explicit conclusion to aid extraction
        "请详细讲解解题过程，并在回答的最后，明确指出正确选项是哪一个（例如：“故选A”）。"
    )

    try:
        response = client.chat.completions.create(
            model=QWEN_MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
            temperature=0.3,
            max_tokens=1024 
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"LLM Error: {e}")
        return "ERROR"

# === Answer Cleaning ===
def clean_model_output(output):

    if not output: return "NONE"
    clean_text = re.sub(r'[\$\\\{\}]', ' ', output)

    pattern = r'(?:答案|选|选项|Answer|Choice)[:\s\t]{0,4}([A-E])(?![A-Za-z])'
    matches = re.findall(pattern, clean_text, re.IGNORECASE)
    if matches:
        return matches[-1].upper()

    last_part = clean_text[-100:]
    char_matches = re.findall(r'(?:^|[^A-Za-z])([A-E])(?:$|[^A-Za-z])', last_part)
    if char_matches:
        return char_matches[-1].upper()

    return "NONE"

# === Main Flow ===
def run_evaluation():
    subfolders = sorted(glob.glob(os.path.join(EVAL_ROOT, "*")))
    all_results = []
    
    print(f"🚀 Starting full evaluation (CoT mode - no length limit)")

    for folder in subfolders:
        if not os.path.isdir(folder): continue
        grade_name = os.path.basename(folder)
        json_files = glob.glob(os.path.join(folder, "*.json"))
        
        if not json_files: continue
            
        print(f"\nEvaluating: {grade_name} ({len(json_files)} questions)")
        
        correct_count = 0
        total_count = 0
        
        for json_file in tqdm(json_files):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Read fields
                q_text = data.get("question", "")
                opts_text = data.get("options", "")
                # Clean ground truth (handle spaces)
                ground_truth = str(data.get("answer", "")).strip().upper()
                # Normalize formats like "C." or "C)"
                ground_truth = re.sub(r'[^A-E]', '', ground_truth)

                if not ground_truth: continue # Skip if no answer
                
                # Call LLM (with reasoning)
                raw_pred = get_solver_answer(q_text, opts_text, grade_name)
                
                # Extract conclusion
                clean_pred = clean_model_output(raw_pred)
                
                # Scoring
                is_correct = (clean_pred == ground_truth)
                if is_correct:
                    correct_count += 1
                
                total_count += 1
                
                all_results.append({
                    "grade": grade_name,
                    "file": os.path.basename(json_file),
                    "is_correct": is_correct,
                    "prediction": clean_pred,
                    "ground_truth": ground_truth,
                    "raw_output": raw_pred[:100] + "..." # Brief record
                })
                
            except Exception as e:
                print(f"Error: {e}")

        if total_count > 0:
            acc = (correct_count / total_count) * 100
            print(f"📊 {grade_name} Accuracy: {acc:.2f}%")

    if all_results:
        df = pd.DataFrame(all_results)
        df.to_csv(OUTPUT_REPORT, index=False, encoding='utf-8-sig')
        print(f"\n🌟 Global Average Accuracy: {df['is_correct'].mean()*100:.2f}%")
        print(f"📝 Results saved to: {OUTPUT_REPORT}")

if __name__ == "__main__":
    run_evaluation()