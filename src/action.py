def generate_image(details):
    prompt = f"{details.get('style', '')} image of {details.get('subject', '')} in a {details.get('scene', '')} doing {details.get('action', '')}"
    return f"https://fakeimg.ai/generate?prompt={prompt.replace(' ', '+')}"

def generate_audio(details):
    return f"Audio generated for text: {details.get('text', '')}"
