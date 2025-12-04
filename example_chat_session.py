import asyncio
from antigravity_rag import get_response

async def main():
    session_id = "demo_user"
    
    print("User: Hello")
    resp = await get_response(session_id, "Hello")
    print(f"Bot: {resp['reply_text']}")
    
    print("\nUser: I want to book a massage")
    resp = await get_response(session_id, "I want to book a massage")
    print(f"Bot: {resp['reply_text']}")
    
    # ... continue flow ...

if __name__ == "__main__":
    asyncio.run(main())
