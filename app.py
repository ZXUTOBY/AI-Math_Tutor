import gradio as gr
from logic_controller import solve_first_time_flow, chat_interaction_flow, get_example_images

with gr.Blocks(title="AI Math Tutor - Pro") as demo:
    gr.Markdown("## 🤖 AI Math Tutor (Modular Refactored)")
    
    state_img = gr.State(None)
    state_lang = gr.State("English") # Default to English

    with gr.Row():
        # === Left Control ===
        with gr.Column(scale=1):
            lang_btn = gr.Radio(["English", "Chinese"], value="English", label="Language")
            
            img_in = gr.Image(sources=["upload", "webcam"], type="pil", height=300, label="Question")
            
            # Load dynamic examples
            example_files = get_example_images()
            if example_files:
                gr.Examples(examples=example_files, inputs=img_in, label="Quick Select")

            solve_btn = gr.Button("🚀 Solve", variant="primary")
            lang_btn.change(lambda x: x, lang_btn, state_lang)

        # === Right Interaction ===
        with gr.Column(scale=2):
            chatbot = gr.Chatbot(height=500, label="Conversation", bubble_full_width=False)
            audio = gr.Audio(label="Tutor Voice", autoplay=True, interactive=False)
            msg = gr.Textbox(placeholder="Ask a follow-up...", label="User Input")

    # Event Bindings
    solve_btn.click(solve_first_time_flow, [img_in, state_lang], [chatbot, audio, state_img])
    msg.submit(chat_interaction_flow, [msg, chatbot, state_img, state_lang], [msg, chatbot, audio])

if __name__ == "__main__":
    demo.queue()
    demo.launch(server_name="127.0.0.1", server_port=7860, share=True)