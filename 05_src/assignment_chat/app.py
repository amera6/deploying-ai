import os
import gradio as gr

from services.state import new_state
from services.guardrails import check_and_refuse
from services.router import route_and_respond

CHROMA_PATH = os.path.join(os.path.dirname(__file__), "chroma")

def on_submit(user_msg, chat_history, state):
    state = state or new_state()
    chat_history = chat_history or []

    refusal = check_and_refuse(user_msg)
    if refusal:
        chat_history.append({"role": "user", "content": user_msg})
        chat_history.append({"role": "assistant", "content": refusal})
        return chat_history, state

    reply, state = route_and_respond(user_msg, state, chroma_path=CHROMA_PATH)

    chat_history.append({"role": "user", "content": user_msg})
    chat_history.append({"role": "assistant", "content": reply})
    return chat_history, state

with gr.Blocks(title="QualBuddy") as demo:
    gr.Markdown("# QualBuddy — Epi Quals Study Buddy (Assignment 2)")
    chatbot = gr.Chatbot(height=520, type="messages")
    msg = gr.Textbox(placeholder="Try: 'Quiz me on proportional odds' or 'Explain multinomial logistic regression'")
    st = gr.State(new_state())
    btn = gr.Button("Send")

    btn.click(on_submit, inputs=[msg, chatbot, st], outputs=[chatbot, st])
    msg.submit(on_submit, inputs=[msg, chatbot, st], outputs=[chatbot, st])

demo.launch()