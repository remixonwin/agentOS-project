import asyncio
from dotenv import load_dotenv
load_dotenv()

from agent import ai_agent

async def main():
    print(f"Agent Name: {ai_agent.name}")
    print(f"Agent Tools: {ai_agent._function_toolset}")
    
    msg = "[INST] <<SYS>>\nYou are Grace, an intelligent TelegramBot.\nYou MUST answer the user's questions clearly, concisely, and conversationally.\nDO NOT repeat what the user says. DO NOT output 'User:', 'Assistant:', or any similar prefixes.\nIf asked who you are or what your name is, say your name is Grace.\n<</SYS>>\n\nQuestion: Search Hugging Face datasets for 'llama' [/INST]"
    print(f"Query: {msg}")
    result = await ai_agent.run(msg)
    print("Response:", result.output)
    
asyncio.run(main())
