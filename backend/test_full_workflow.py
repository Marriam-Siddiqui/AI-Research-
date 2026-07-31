import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.agent import AgentService

async def test_workflow():
    agent = AgentService()
    
    # Test with email
    print("Testing: Research AI news and send email summary")
    reply, calls = await agent.run(
        "Research latest AI news and send email summary", 
        []
    )
    print("Reply:", reply[:500])
    print("Calls:", [call.name for call in calls])
    print("Total calls:", len(calls))
    print("\n" + "="*50 + "\n")
    
    # Test with Slack
    print("Testing: Research AI news and send to Slack")
    reply2, calls2 = await agent.run(
        "Research AI trends and send to Slack", 
        []
    )
    print("Reply:", reply2[:500])
    print("Calls:", [call.name for call in calls2])
    print("Total calls:", len(calls2))

if __name__ == "__main__":
    asyncio.run(test_workflow())