from typing import Dict

# === Core Math Solving Prompt ===
MATH_PROMPTS: Dict[str, Dict[str, str]] = {
    "English": {"system": "You are a helpful math tutor. Provide a clear, step-by-step solution.", "user": "Solve this math problem step-by-step:"},
    "Chinese": {"system": "你是一个乐于助人的数学辅导老师。请提供清晰的、分步骤的解答。", "user": "请分步骤解答这个数学问题："},
}

# === Summarization Prompt ===
SUMMARY_PROMPTS: Dict[str, str] = {
    "English": (
        "You are a patient Math Tutor explaining verbally.\n"
        "Convert the text into a **natural spoken script**.\n"
        "CRITICAL RULES:\n"
        "1. **Start directly with the first step or logic.** (e.g., 'First, we need to...', 'Since x is...').\n"
        "2. **DELETE any intro sentences** like 'To find the answer...', 'Here are the steps:', or 'The solution is...'.\n"
        "3. Explain the 'Why' briefly.\n"
        "4. **No LaTeX**. Read 'x^2' as 'x squared'.\n"
        "5. Keep it under 120 words."
    ),
    "Chinese": (
        "你是一位耐心的数学老师，正在口头讲解。\n"
        "请将文本转换为自然的口语稿。\n"
        "核心规则：\n"
        "1. **直接开始讲第一步逻辑**（例如：“首先，我们需要...”、“因为...”）。\n"
        "2. **删除所有开场白**！不要说“为了求出答案...”、“解题步骤如下：”或“这道题的答案是...”。\n"
        "3. 把逻辑讲清楚，不要照本宣科。\n"
        "4. **不要用 LaTeX**。将公式转化为口语。\n"
        "5. 字数控制在 150 字以内。"
    )
}

# === Fillers ===
THINKING_TEXTS = {
    "Chinese": [
        "收到图片。嗯……让我仔细看一下题目里的条件，这道题的逻辑看起来很有意思，请给我几秒钟梳理一下思路。",
        "好的，正在识别题目。我需要把这些数学符号转化为计算步骤，为了保证准确，我正在进行双重核对，请稍等。",
        "看到了，这道题考察的知识点很经典。让我先在草稿纸上演算一下步骤，马上就好。",
        "嗯……图片有点意思。让我确认一下具体的数值，别看错了。稍等片刻，我马上生成解析。",
        "收到。这道题看起来步骤稍微有点多，我正在拆解它的逻辑结构，请给我一点时间。",
        "好的，让我看看……嗯，这个问题需要用到几个关键公式。正在为您组织语言，请稍候。",
        "图片上传成功。我正在分析题目的几何关系和代数条件，这需要一点点时间运算。",
        "嗯，让我仔细读一下题干。为了让你能听懂，我正在构思最直观的讲解方式，马上回来。",
        "好的，收到了。这道题的切入点很关键，我正在验证几种不同的解法，选一个最简单的给你。",
        "正在处理图片……嗯，数据都已经提取出来了。让我把解题过程写下来，稍等一下哦。"
    ],
    "English": [
        "I see the image. Let me take a close look at the numbers and details here. It might take a few seconds to verify the logic, so please bear with me.",
        "Got it. I am processing the equations now. I want to make sure I give you the best explanation, so I'm double-checking the steps. One moment please.",
        "Okay, received. This looks like a classic problem. Let me work out the steps on my scratchpad first. I'll be right back.",
        "Hmm, let me see... I need to verify the values in the image to make sure I don't miss anything. Generating the solution now.",
        "Alright, I see the problem. It involves a few steps, so I am breaking down the logic to make it easy to understand. Hold on.",
        "Okay, let me look at this... We need to apply a few key formulas here. I'm organizing the explanation for you, please wait.",
        "Image received. I am analyzing the geometric relationships and algebraic conditions. This calculation needs a moment.",
        "Hmm, let me read the problem statement carefully. I'm thinking of the most intuitive way to explain this to you. Back in a second.",
        "Got it. The starting point is crucial here. I'm verifying a couple of methods to find the simplest one for you.",
        "Processing the image... Okay, I've extracted the data. Let me write down the solution steps. Just a moment."
    ]
}

QA_TEXTS = {
    "Chinese": [
        "这是一个非常棒的问题！很多同学都会在这里卡住。让我来详细解释一下。",
        "嗯，我明白你的意思了。这个地方确实容易混淆，让我换个角度给你讲讲。",
        "好的，针对这个细节，我们需要回过头来看一下之前的步骤。请听我细说。",
        "收到，你的直觉很敏锐。这个步骤背后的逻辑其实是这样的，我来展开说说。",
        "没问题，这个疑问很正常。我们可以这样来理解，让我给你举个简单的例子。",
        "哦！我懂你在问什么了。刚才可能讲得有点快，让我把这一步拆得更细一点。",
        "很好的切入点。要理解这一点，我们需要搞清楚一个核心概念，我来解释一下。",
        "收到。看来这一步是解题的关键难点。别担心，我来带你重新梳理一遍逻辑。",
        "嗯……这个问题问到了点子上。其实这里用到了一个隐含的条件，我来指出来。",
        "好的，我听到了。关于这一点，确实需要特别注意。让我来为你澄清一下。"
    ],
    "English": [
        "That is an excellent question! A lot of students get stuck here. Let me explain it in detail.",
        "Hmm, I see what you mean. This part can indeed be confusing. Let me explain it from a different angle.",
        "Okay, regarding this detail, we need to look back at the previous steps. Let me break it down for you.",
        "Got it, you have good intuition. The logic behind this step is actually quite interesting. Let me expand on that.",
        "No problem, that's a very common doubt. We can understand it this way—let me give you a simple example.",
        "Oh! I see what you're asking. Maybe I went a bit too fast earlier. Let me break this step down even further.",
        "Great point. To understand this, we need to clarify a core concept first. Let me explain.",
        "Received. It seems this step is the tricky part. Don't worry, let me walk you through the logic again.",
        "Hmm... that question hits the mark. Actually, there is an implicit condition used here. Let me point it out.",
        "Okay, I hear you. Regarding this point, it does require special attention. Let me clarify it for you."
    ]
}