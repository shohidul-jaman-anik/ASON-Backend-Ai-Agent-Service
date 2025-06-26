import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage

from audio_gen import generate_audio_with_gemini
from image_gen import generate_image_with_gemini
from utils import extract_json_block

load_dotenv()
llm = ChatOpenAI(model="gpt-4", temperature=0.7)

# Agent step
def agent_step(messages: list, confirmed: bool = False) -> AIMessage:
    task_instruction = """
You're a smart assistant that helps users with tasks like generating images or audio.

Steps:
1. Detect the user’s intent.
2. Ask follow-up questions to gather all necessary information.
3. Once enough information is gathered, summarize what you've collected so far.
4. Once ready, summarize the details collected and output this JSON at the end:
   {"intent": "image" | "audio" | "video" | "conversation", "confirmation_state": true}
5. If user confirms, generate a response like “✅ Task complete: [result or fake URL]”
6. If user says anything that refers they are done or they are satisfied with their prompt, generate a response like “Summary of the prompt and provide a json {"confirmation_state": True}”
Your job is to keep the conversation natural and user-friendly.
"""

    # If user confirmed, simulate task
    if confirmed:
        user_text = " ".join([m.content for m in messages if isinstance(m, HumanMessage)])
        latest_ai = next((m.content for m in reversed(messages) if isinstance(m, AIMessage)), "")
        print(f"Latest AI message: {latest_ai}")
        parsed = extract_json_block(latest_ai)
        print(f"Parsed JSON: {parsed}")
        intent = parsed.get("intent", "")

        if intent == "image":
            image_data = generate_image_with_gemini(user_text)
            return AIMessage(content="✅ Here’s your image:", additional_kwargs={"image": image_data})
        elif intent == "audio":
            # audio_data = generate_audio_with_gemini(user_text)
            return AIMessage(content="✅ Here’s your audio:")
        elif intent == "video":
            return AIMessage(content="✅ Here’s your video:")
        else:
            return AIMessage(content="❓ I couldn’t detect the task type. Please clarify.")

    response = llm.invoke([
        HumanMessage(content=task_instruction)
    ] + messages)
    print(response.content)
    return response
