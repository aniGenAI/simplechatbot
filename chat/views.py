from rest_framework.decorators import api_view
from rest_framework.response import Response
import requests

OLLAMA_API_URL = "http://localhost:11434/api/generate"

# simple in-memory history
chat_history = [
    "You are Anita, a friendly AI assistant built with Mistral. "
    "Keep responses short and conversational."
]

@api_view(['POST'])
def chat_view(request):
    print(request.data)
    user_message = request.data.get("message", "")
    chat_history.append(f"User: {user_message}")

    # combine context
    prompt = "\n".join(chat_history) + "\nAssistant:"
    print(prompt)

    try:
        res = requests.post(OLLAMA_API_URL, json={
            "model": "mistral",
            "prompt": prompt,
            "stream": False
        })
        print(res.text)
        data = res.json()
        print(data)
        reply = data.get("response", "No response from model")

        chat_history.append(f"Assistant: {reply}")
        return Response({"reply": reply})
    except Exception as e:

        return Response({"error": str(e)}, status=500)
