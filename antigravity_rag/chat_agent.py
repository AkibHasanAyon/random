import json
from typing import Dict, Any, List, Optional
from openai import OpenAI
from .retriever import retriever
from .backend_adapter import backend_adapter
from .utils import get_env_var, logger

class SessionManager:
    def __init__(self):
        self.sessions: Dict[str, Dict[str, Any]] = {}

    def get_session(self, session_id: str) -> Dict[str, Any]:
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "history": [],
                "state": "idle", # idle, booking_slot, booking_details, payment
                "booking_data": {}
            }
        return self.sessions[session_id]

    def update_session(self, session_id: str, data: Dict[str, Any]):
        if session_id in self.sessions:
            self.sessions[session_id].update(data)

    def add_history(self, session_id: str, role: str, content: str):
        session = self.get_session(session_id)
        session["history"].append({"role": role, "content": content})
        # Keep last 10 turns
        if len(session["history"]) > 20:
            session["history"] = session["history"][-20:]

session_manager = SessionManager()

class ChatAgent:
    def __init__(self):
        self.client = OpenAI(api_key=get_env_var("OPENAI_API_KEY"))
        self.model = get_env_var("OPENAI_CHAT_MODEL", "gpt-4o-mini")
        self.system_prompt = """You are a friendly customer assistant for our company. 
        Use the provided context to answer questions clearly and concisely. 
        If the user wants to book an appointment, guide them through the process.
        Do not invent policies. If unsure, ask for clarification.
        Do not mention internal IDs or technical details.
        """

    def classify_intent(self, message: str) -> str:
        """
        Simple intent classification.
        """
        message = message.lower()
        if any(w in message for w in ["book", "appointment", "schedule", "reserve"]):
            return "booking"
        if any(w in message for w in ["pay", "payment", "bill"]):
            return "payment"
        return "general"

    async def handle_message(self, session_id: str, message: str, company_id: int = 1) -> Dict[str, Any]:
        session = session_manager.get_session(session_id)
        state = session.get("state", "idle")
        
        # Add user message to history
        session_manager.add_history(session_id, "user", message)

        response_text = ""
        actions = []

        if state == "idle":
            intent = self.classify_intent(message)
            if intent == "booking":
                response_text = "I can help with that. What service are you looking to book?"
                session["state"] = "booking_service"
            else:
                # RAG Flow
                docs = retriever.search(message)
                context = "\n\n".join([d["content"] for d in docs])
                response_text = self.generate_response(session["history"], context)
        
        elif state == "booking_service":
            session["booking_data"]["service"] = message # Simplification
            response_text = "Great. What date and time works for you?"
            session["state"] = "booking_date"
        
        elif state == "booking_date":
            session["booking_data"]["date"] = message # Simplification
            # Check slots (mocked)
            slots = await backend_adapter.check_slots(company_id, 1, message)
            response_text = f"I have these slots available: {', '.join(slots)}. Please pick one."
            session["state"] = "booking_slot"

        elif state == "booking_slot":
            session["booking_data"]["start_time"] = message # Need to parse this properly in real app
            # Assume user picked a valid time
            response_text = "Perfect. Can I have your email address to confirm?"
            session["state"] = "booking_email"

        elif state == "booking_email":
            session["booking_data"]["client"] = message
            response_text = "And your phone number?"
            session["state"] = "booking_phone"

        elif state == "booking_phone":
            session["booking_data"]["number"] = message
            response_text = "Thanks. I'm booking that for you now..."
            
            # Create booking
            try:
                # Construct payload
                payload = {
                    "title": f"Booking for {session['booking_data'].get('service')}",
                    "start_time": "2025-12-06 10:00:00", # Mocked for now, needs parsing logic
                    "end_time": "2025-12-06 11:00:00",
                    "client": session["booking_data"].get("client"),
                    "number": session["booking_data"].get("number"),
                    "notes": f"Service: {session['booking_data'].get('service')}"
                }
                booking = await backend_adapter.create_booking(company_id, payload)
                booking_id = booking.get("id")
                
                # Create payment link
                payment_url = await backend_adapter.create_payment_link(booking_id, 100.0) # Mock amount
                
                response_text = f"Booking confirmed! Please complete your payment here: {payment_url}"
                session["state"] = "idle"
                session["booking_data"] = {}
            except Exception as e:
                logger.error(f"Booking failed: {e}")
                response_text = "I'm sorry, something went wrong with the booking. Please try again later."
                session["state"] = "idle"

        # Add assistant response to history
        session_manager.add_history(session_id, "assistant", response_text)
        
        return {
            "reply_text": response_text,
            "actions": actions
        }

    def generate_response(self, history: List[Dict[str, str]], context: str) -> str:
        messages = [{"role": "system", "content": self.system_prompt}]
        if context:
            messages.append({"role": "system", "content": f"Context:\n{context}"})
        messages.extend(history)
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.3
        )
        return response.choices[0].message.content

chat_agent = ChatAgent()
