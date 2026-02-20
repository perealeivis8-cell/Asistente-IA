from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import uuid
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",      
        "http://127.0.0.1:5173",      
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    print("⚠️ ADVERTENCIA: GROQ_API_KEY no está configurada")
    client = None
else:
    client = Groq(api_key=GROQ_API_KEY)

class ChatMessage(BaseModel):
    session_id: Optional[str] = None
    message: str

sessions = {}

BASE_SYSTEM_PROMPT = {
    "role": "system", 
    "content": "Eres un asistente amigable y servicial. Responde de forma natural y conversacional."
}

def get_system_prompt_with_name(user_name=None):
    """Genera el system prompt incluyendo el nombre del usuario si se conoce"""
    if user_name:
        return {
            "role": "system", 
            "content": f"Eres un asistente amigable y servicial. El usuario se llama {user_name}. Es OBLIGATORIO que te dirijas a él/ella por su nombre ({user_name}) al INICIO de CADA respuesta. Responde de forma natural y conversacional."
        }
    return BASE_SYSTEM_PROMPT.copy()

@app.post("/chat")
async def chat(msg: ChatMessage):
    if not msg.session_id:
        session_id = str(uuid.uuid4())
        welcome_message = "¡Hola! Soy tu asistente. ¿Cuál es tu nombre?"
        sessions[session_id] = {
            "history": [BASE_SYSTEM_PROMPT.copy(), {"role": "assistant", "content": welcome_message}],
            "user_name": None,
            "asked_for_name": True  
        }
        
        return {
            "response": welcome_message,
            "session_id": session_id,
            "user_name": None,
            "history": [{"role": "assistant", "content": welcome_message}]
        }
    
    session_id = msg.session_id
    if session_id not in sessions:
        sessions[session_id] = {
            "history": [BASE_SYSTEM_PROMPT.copy()],
            "user_name": None,
            "asked_for_name": False
        }
    
    user_input = msg.message
    
    if not sessions[session_id]["user_name"] and sessions[session_id]["asked_for_name"]:
        possible_name = user_input.strip().capitalize()
        if len(possible_name.split()) <= 2 and not any(q in user_input.lower() for q in ['?', 'qué', 'que', 'cómo', 'como', 'cuál', 'cual']):
            sessions[session_id]["user_name"] = possible_name
            sessions[session_id]["history"][0] = get_system_prompt_with_name(possible_name)
            print(f" Nombre detectado: {possible_name}")
            
            response_text = f"Hola {possible_name}, ¿en qué puedo ayudarte hoy?"
            
            sessions[session_id]["history"].append({"role": "user", "content": user_input})
            sessions[session_id]["history"].append({"role": "assistant", "content": response_text})
            
            return {
                "response": response_text,
                "session_id": session_id,
                "user_name": possible_name,
                "history": sessions[session_id]["history"][1:]
            }
    
    sessions[session_id]["history"].append({"role": "user", "content": user_input})
    
    if client:
        try:
            completion = client.chat.completions.create(
                model="llama-3.1-8b-instant",  
                messages=sessions[session_id]["history"],
                temperature=0.7,
                max_tokens=256 
            )
            response_text = completion.choices[0].message.content
        except Exception as e:
            print(f"Error con GROQ: {e}")
            if sessions[session_id]["user_name"]:
                response_text = f"Disculpa, {sessions[session_id]['user_name']}. Tuve un problema. Intenta de nuevo."
            else:
                response_text = "Disculpa, tuve un problema. Intenta de nuevo."
    else:
        if sessions[session_id]["user_name"]:
            response_text = f"Hola {sessions[session_id]['user_name']}, ¿en qué puedo ayudarte?"
        else:
            response_text = f"Echo: {user_input}"
    
    sessions[session_id]["history"].append({"role": "assistant", "content": response_text})
    
    return {
        "response": response_text,
        "session_id": session_id,
        "user_name": sessions[session_id]["user_name"],
        "history": sessions[session_id]["history"][1:]
    }

@app.get("/chat/{session_id}")
def get_chat_history(session_id: str):
    if session_id in sessions:
        history = [msg for msg in sessions[session_id]["history"] if msg["role"] != "system"]
        return {
            "history": history,
            "user_name": sessions[session_id]["user_name"]
        }
    return {"error": "Sesión no encontrada"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)