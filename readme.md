# 🧠 AI Chatbot using Django + Mistral + PostgreSQL

This project is an **AI Chatbot backend** built with **Django** and **Django REST Framework**, powered by the **open-source Mistral model** served locally through **Ollama**.  
It includes both normal (non-streaming) and real-time (streaming) chat APIs, stores chat history in PostgreSQL, and exposes all APIs via Swagger UI for easy testing.  

---

## 🚀 Features

- 🤖 **Generative AI Chatbot** using open-source **Mistral** model (via [Ollama](https://ollama.com/))  
- 💬 **Two APIs**:  
  - `/api/chat/` → Standard full-response API  
  - `/api/chat/stream/` → Real-time **streaming API** (ChatGPT-style typing effect)  
- 💾 **Persistent chat**: all messages stored in **PostgreSQL**  
- 📘 **Swagger UI & ReDoc** integrated for easy testing and documentation  
- ⚙️ Built using **Django REST Framework + drf-yasg**

---

## 🧰 Prerequisites

Make sure the following are installed:

- Python **3.9+**
- PostgreSQL **14+**
- [Ollama](https://ollama.com/download) (for running Mistral locally)
- Git

---

## 🏗️ Installation Steps

### 1. Clone the repository

```bash
git clone https://github.com/aniGenAI/simplechatbot
cd simplechatbot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

- On macOS/Linux:
  ```bash
  source venv/bin/activate
  ```
- On Windows:
  ```bash
  venv\Scripts\activate
  ```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Create a new PostgreSQL database and user:

```sql
CREATE DATABASE chatbot_db;
CREATE USER chatbot_user WITH PASSWORD 'yourpassword';
ALTER ROLE chatbot_user SET client_encoding TO 'utf8';
ALTER ROLE chatbot_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE chatbot_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE chatbot_db TO chatbot_user;
```

Then update your **`settings.py`**:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'chatbot_db',
        'USER': 'chatbot_user',
        'PASSWORD': 'yourpassword',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### 5. Run database migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Start Ollama (for Mistral model)

If you haven’t already:

```bash
ollama pull mistral
```

Then run Ollama in the background:

```bash
ollama serve
```

By default, it listens at:  
➡️ `http://localhost:11434/api/generate`

### 7. Run the Django server

```bash
python manage.py runserver
```

The app will start at:  
➡️ **http://127.0.0.1:8000**

---

## 🔌 API Endpoints

### 1. **POST `/api/chat/`**

Send a message and receive a full AI response (non-streaming).

**Request:**
```json
{
  "message": "Tell me a joke"
}
```

**Response:**
```json
{
  "reply": "Why did the computer crash? Because it had a bad byte!",
  "session_id": "9c8a3f4c-7d9a-4b02-9f8e-3f123b927f92"
}
```

### 2. **POST `/api/chat/stream/`**

Get a **streaming response** in real-time (like ChatGPT typing).

**Request:**
```json
{
  "message": "Write a short poem"
}
```

**Response (Server-Sent Events):**
```
data: Roses are red,
data: violets are blue,
data: I write in Python,
data: and so can you!
data: [DONE]
```

---

## 📖 Swagger & ReDoc Documentation

Swagger and ReDoc are already integrated using **drf-yasg**.

### ➤ Open in browser:
- Swagger UI → [http://127.0.0.1:8000/swagger/](http://127.0.0.1:8000/swagger/)  
- ReDoc → [http://127.0.0.1:8000/redoc/](http://127.0.0.1:8000/redoc/)

You can test `/api/chat/` directly from Swagger UI.

---

## 🧠 How it Works

1. When a user sends a message, it’s stored in PostgreSQL with a `session_id`.  
2. The app sends the full chat context to the **Mistral model** (via Ollama API).  
3. The model responds:
   - `/api/chat/` returns a full response at once.  
   - `/api/chat/stream/` streams the output token-by-token in real-time.  
4. Both user and assistant messages are stored persistently in PostgreSQL.

---



## 🏁 Example Run

Once everything is running:

```bash
curl -X POST http://127.0.0.1:8000/api/chat/      -H "Content-Type: application/json"      -d '{"message":"Hello!"}'
```

Output:
```json
{
  "reply": "Hi there! How can I assist you?",
  "session_id": "3e3d7e6b-4e9a-45b7-98f9-dfcddcc76543"
}
```

---

## 🧑‍🔧 Author

**Anirban Das**  
*Full-Stack Developer | LLM Expert |python,  Go & Node.js Developer*  
🔗 [LinkedIn](https://www.linkedin.com/in/anirban-das-64642096/) | [GitHub](https://github.com/aniGenAI)
