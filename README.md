# AI Math Tutor

## Project Overview

This project implements a low-latency, voice-interactive AI tutor designed to help students solve mathematics problems. Unlike standard chatbots that simply output text, this system mimics a human tutor by analyzing images of math problems, reasoning through them verbally, and engaging in follow-up conversations.

The core engineering challenge addressed in this project is **latency**. Traditional pipelines (Speech-to-Text -\> LLM Generation -\> Text-to-Speech) often result in long, unnatural pauses. This project utilizes a modular architecture with parallel processing to achieve a near-instant conversational flow.

### Core Technology Stack

  * **LLM (Logic):** `Qwen2-VL-7B-Instruct-AWQ`. A Vision-Language Model optimized for mathematical reasoning.
  * **TTS (Voice):** `GPT-SoVITS`. Chosen for its high-fidelity, emotional speech synthesis and low inference time.
  * **Frontend:** `Gradio`. Provides the web interface for image upload and audio interaction.

-----

## 1\. System Architecture & File Structure

The system is designed as a modular pipeline where the UI, Logic, and Model Services are decoupled. This ensures the User Interface never freezes while heavy computation happens in the background.

### File Structure & Responsibilities

**`app.py` (The Entry Point)**
This sets up the Gradio UI. It handles user inputs (images, text) and updates the chat history. It does not contain business logic; it acts as the view layer and delegates tasks to the controller.

**`logic_controller.py` (The Orchestrator)**
This contains the core "Stream & Split" business logic. It manages the multi-stage generation flow to minimize perceived latency:

  * **Stage 1 (Filler):** Immediately selects and plays a "Filler" audio (e.g., "Let me think...") to fill the initial silence.
  * **Stage 2 (Intro):** Calls the LLM and monitors the text stream. Once `utils.py` detects a complete introductory sentence, this controller triggers the TTS service immediately.
  * **Stage 3 (Body):** Asynchronously generates the rest of the explanation (Body) while the Intro audio is playing to the user.

**`llm_service.py` (The Reasoner)**
Handles all communication with the Qwen model running in Terminal 1. It manages prompt engineering (System Prompts defined in `prompts.py`) and handles the streaming response from the vLLM API.

**`tts_service.py` (The Voice)**
Handles communication with the GPT-SoVITS model running in Terminal 2. It sends text and reference audio to the API and retrieves the generated WAV files.

**`utils.py` (The Processor)**
Contains low-level helper functions. Crucially, it includes the Regex Logic used to split the LLM's raw text stream into "Intro" (short summary) and "Body" (detailed steps), enabling the pipelined playback.

-----

## 2\. Environment Setup

Due to the complex dependencies required for the LLM, TTS engine, and the main application, this project uses **four distinct Conda environments**. This isolation prevents version conflicts (e.g., between different CUDA or PyTorch versions).

If you encounter issues running the project, please create the environments using the frozen requirement files located in the `env_download/` folder.

Run the following commands to create the necessary environments:

```bash
# 1. Environment for the LLM Service (Terminal 1)
conda create --name vllm_env --file env_download/t1.txt

# 2. Environment for the TTS Service (Terminal 2)
conda create --name gptsovits --file env_download/t2.txt

# 3. Environment for the Main Application (Terminal 3)
conda create --name tts_only_env --file env_download/t3.txt

# 4. Environment for Evaluation Scripts
conda create --name nlp --file env_download/t4.txt
```

-----

## 3\. How to Run the Project

To maximize performance, this system runs as three independent, communicating services. Please open **three separate terminal windows**.

### Terminal 1: Start the LLM Service

This terminal runs the Vision-Language Model server (vLLM).

```bash
conda activate vllm_env

python -m vllm.entrypoints.openai.api_server \
  --model Qwen/Qwen2-VL-7B-Instruct-AWQ \
  --host 0.0.0.0 \
  --port 8000 \
  --trust-remote-code \
  --quantization awq \
  --max-model-len 4096
```

### Terminal 2: Start the TTS Service

This terminal runs the GPT-SoVITS Text-to-Speech engine.

```bash
cd GPT-SoVITS
conda activate gptsovits

python api_v2.py
```

### Terminal 3: Run the Main Application

This terminal runs the logic controller and the Gradio UI.

```bash
conda activate tts_only_env

python app.py
```

Once running, open the provided local URL (usually `http://127.0.0.1:7860`) in your web browser.

-----

## 4\. Evaluation & Benchmarks

To ensure the system is effective for education, we conducted rigorous testing using the **CMM-Math** (`ecnu-icalk/cmm-math`) dataset.

### Dataset & Filtering Logic

We utilized the CMM-Math dataset, a Chinese K-12 math benchmark. To ensure accurate, programmatic evaluation, we filtered the data using the following criteria:

  * **Subject:** Arithmetic and Algebra only. (Geometry was excluded as it requires specialized visual encoders not currently integrated).
  * **Format:** Multiple Choice Questions (MCQ) only.
  * **Grouping:** Problems were categorized into four difficulty bands: Grades 1-3, 4-6, 7-9, and 10-12.

### 1\. Correctness Evaluation

We evaluated the model's accuracy on 30 random samples per grade band. The results show strong performance in primary education, with expected degradation in advanced high school mathematics.

| Grade Level | Accuracy | Analysis |
| :--- | :--- | :--- |
| **Grades 1-3** | **80.00%** | **Excellent.** The model is highly reliable for basic arithmetic and logic. |
| **Grades 4-6** | **70.00%** | **Strong.** Effectively handles intermediate algebra and word problems. |
| **Grades 7-9** | **50.00%** | **Moderate.** Performance begins to dip with complex linear equations and functions. |
| **Grades 10-12**| **33.33%** | **Limitation.** Advanced curriculum (Calculus, complex functions) often requires longer reasoning chains than the 7B model can consistently support. |

To reproduce these results, activate the `nlp` environment and run:

```bash
python eval_correct.py
```

### 2\. Latency Evaluation

We measured the "Silence Gaps"—the time a user waits in silence—to validate the architecture.

  * **Gap 1 (Filler -\> Intro):** The time between the filler audio ending and the introduction starting.
  * **Gap 2 (Intro -\> Body):** The time between the introduction ending and the detailed explanation starting.

**Results:**
In Grades 1-6, the system consistently achieves **negative gaps** (e.g., Gap 1 is often negative). This means the "Intro" audio is generated and ready to play *before* the "Filler" audio has even finished. This confirms that the parallel processing architecture successfully masks the inference time, creating a seamless, zero-wait user experience.

To reproduce these results, activate the `nlp` environment and run:

```bash
python eval_latency.py
```

-----

## 5\. Weaknesses and Future Directions

  * **High-School Level Difficulty:** As seen in the evaluation (33% accuracy), the 7B model struggles with Grade 10-12 problems. These problems also require longer "thinking time" (CoT), which occasionally exceeds the length of the filler audio, leading to small pauses. Future iterations may require a larger model (e.g., Qwen-72B) or specialized distillation.
  * **Geometry Support:** The current pipeline filters out Geometry problems. Integrating a specialized visual encoder to interpret diagrams (e.g., calculating angles) is a planned future upgrade.
  * **Interaction Mode:** The system currently relies on a "turn-based" flow (User speaks -\> AI speaks). Future work will implement "Duplex" mode, allowing the user to interrupt the AI mid-explanation for clarifications, creating a more natural tutoring dynamic.