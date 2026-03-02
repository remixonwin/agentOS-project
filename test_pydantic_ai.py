import asyncio
from pydantic_ai import Agent

async def main():
    agent = Agent('test')
    result = await agent.run('Hello')
    print("Attributes:", dir(result))
    
asyncio.run(main())
