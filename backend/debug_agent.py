import asyncio
import traceback
from app.services.agent import AgentService

async def main() -> None:
    agent = AgentService()
    print('agent created')
    try:
        # Test Slack
        reply, calls = await agent.run(
            'Research AI news and send a summary to Slack', 
            []
        )
        print('reply:', reply[:500])
        print('calls:', calls)
        print(f'Number of tool calls: {len(calls)}')
    except Exception:
        traceback.print_exc()

asyncio.run(main())