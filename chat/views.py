import json
import requests
from django.http import JsonResponse, StreamingHttpResponse
from django.views.decorators.csrf import csrf_exempt
from .models import ChatMessage
import uuid
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from rest_framework.decorators import api_view
from rest_framework.response import Response

OLLAMA_API_URL = "http://localhost:11434/api/generate"
MODEL = "mistral"

message_param = openapi.Parameter(
    'message', openapi.IN_BODY, description="User's message", type=openapi.TYPE_STRING
)
session_param = openapi.Parameter(
    'session_id', openapi.IN_BODY, description="Existing session ID (optional)", type=openapi.TYPE_STRING
)

# ========== Normal Chat Endpoint ==========

@swagger_auto_schema(
    method='post',
    operation_description="Send a message and get a full AI response (non-streaming).",
    request_body=openapi.Schema(
        type=openapi.TYPE_OBJECT,
        properties={
            'message': openapi.Schema(type=openapi.TYPE_STRING, description='User input message'),
            'session_id': openapi.Schema(type=openapi.TYPE_STRING, description='Optional session ID'),
        },
        required=['message'],
    ),
    responses={200: openapi.Response("Chat response")},
)
@api_view(['POST'])
def chat(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST allowed"}, status=405)

    body = json.loads(request.body.decode("utf-8"))
    user_message = body.get("message", "")
    session_id = body.get("session_id") or str(uuid.uuid4())

    # Save user message
    ChatMessage.objects.create(role="user", content=user_message, session_id=session_id)

    # Build conversation context
    history = ChatMessage.objects.filter(session_id=session_id).order_by("created_at")
    context = "\n".join([f"{m.role}: {m.content}" for m in history])

    # Call Ollama
    res = requests.post(OLLAMA_API_URL, json={"model": MODEL, "prompt": context,"stream": False})
    data = res.json()
    reply = data.get("response", "No response from model")

    # Save assistant reply
    ChatMessage.objects.create(role="assistant", content=reply, session_id=session_id)

    return JsonResponse({"reply": reply, "session_id": session_id})


# ========== Streaming Chat Endpoint ==========

@swagger_auto_schema(
    method='post',
    operation_description="Stream AI responses in real-time (Server-Sent Events).",
    request_body=openapi.Schema(
        type=openapi.TYPE_OBJECT,
        properties={
            'message': openapi.Schema(type=openapi.TYPE_STRING, description='User message'),
            'session_id': openapi.Schema(type=openapi.TYPE_STRING, description='Optional session ID'),
        },
        required=['message'],
    ),
    responses={
        200: openapi.Response(
            description="SSE stream of incremental AI responses",
            examples={
                "text/event-stream": "data: Hello\n\ndata: there!\n\ndata: [DONE]\n\n"
            },
        )
    },
)
@api_view(['POST'])
def chat_stream(request):
    if request.method != "POST":
        return StreamingHttpResponse("Only POST allowed", status=405)

    body = json.loads(request.body.decode("utf-8"))
    user_message = body.get("message", "")
    session_id = body.get("session_id") or str(uuid.uuid4())

    # Save user message
    ChatMessage.objects.create(role="user", content=user_message, session_id=session_id)

    # Build conversation context
    history = ChatMessage.objects.filter(session_id=session_id).order_by("created_at")
    context = "\n".join([f"{m.role}: {m.content}" for m in history])

    def stream():
        res = requests.post(
            OLLAMA_API_URL,
            json={"model": MODEL, "prompt": context, "stream": True},
            stream=True,
        )

        assistant_reply = ""

        for line in res.iter_lines():
            if not line:
                continue
            data = json.loads(line.decode("utf-8"))
            if "response" in data:
                chunk = data["response"]
                assistant_reply += chunk
                yield f"data: {chunk}\n\n"
            if data.get("done"):
                break

        # Save assistant reply
        ChatMessage.objects.create(role="assistant", content=assistant_reply, session_id=session_id)
        yield f"data: [DONE]\n\n"

    return StreamingHttpResponse(stream(), content_type="text/event-stream")
