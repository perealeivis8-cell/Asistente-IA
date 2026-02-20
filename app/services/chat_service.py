from app.core.groq_client import client
import os 

sessions = {}
MAX_HISTORY = 10 

class ChatService:
    
    @staticmethod
    async def generate_response(session_id: str, message: str = None):
        
        if session_id not in sessions:
            sessions[session_id] = {
                "stage": "ASKING_NAME",
                "name": None,
                "history": []
            }
            return "Hola bienvenido ¿Como te llamas?"
        
        session = sessions[session_id]
        
        if session["stage"] == "ASKING_NAME" and message:
            session["name"] = message.strip()
            session["stage"] = "CHAT"
            return f"Encantada {session['name']} ¿En que puedo ayudarte?"
        
        if message: 
            session["history"].append({
                "role": "user",
                "content": message
            })
            
            if len(session["history"]) > MAX_HISTORY:
                session["history"] = session["history"][-MAX_HISTORY:]
                
            messages = [
                {
                    "role": "system",
                    "content": f"""
                    Eres asistente profesional.
                    El usuario se llama {session['name']}.
                    Debes incluir su nombre en TODAS las respuestas."""
                }
            ] + session["history"]
            
            response = await client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=messages
            )
            
            ai_reply = response.choices[0].message.content
            name = session["name"]
            
            if name.lower() not in ai_reply.lower():
                ai_reply = f"{name}, {ai_reply}"
                
            session["history"].append({
                "role": "assistant",
                "content": ai_reply
            })
            
            return ai_reply
        
        return "" 