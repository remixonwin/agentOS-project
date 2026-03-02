import asyncio
from pydantic_ai import Agent

async def main():
    agent = Agent('test')
    result1 = await agent.run('Hello')
    print("History 1 type:", type(result1.all_messages))
    if callable(result1.all_messages):
        history = result1.all_messages()
    else:
        history = result1.all_messages
        
    result2 = await agent.run('Are you there?', message_history=history)
    print("Run 2 success")
    
asyncio.run(main())
