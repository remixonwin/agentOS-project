import asyncio
from pydantic_ai import Agent
import os

async def main():
    agent = Agent('test')
    result = await agent.run('Hello')
    print("Result dir:", dir(result))
    try:
        print("Result data:", result.data)
    except AttributeError:
        print("No result.data")
        
    try:
        print("Result output:", getattr(result, 'output', 'No target'))
    except Exception as e:
        print("Exception:", e)

    try:
        print("Result response:", result.response)
    except Exception:
        pass
    
asyncio.run(main())
