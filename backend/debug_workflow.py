import sys
import asyncio
sys.path.insert(0, '.')

from app.services.agent import AgentService

async def test():
    agent = AgentService()
    steps = agent._infer_workflow_steps('Research AI news and email me')
    print('Steps:', steps)
    reply, calls = await agent._execute_workflow('Research AI news and email me', steps)
    print('Reply:', reply[:300])
    print('Calls:', [c.name for c in calls])
    print('Full reply:', reply)

asyncio.run(test())