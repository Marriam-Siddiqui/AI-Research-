import sys
import asyncio
import json
sys.path.insert(0, '.')

from app.services.tools.registry import execute_tool

async def test():
    # Test the email tool directly with the same parameters the workflow would use
    result = await execute_tool(
        "generate_email",
        {
            "subject": "AI Research Assistant Update",
            "body": "Research Results:\nIBM Research unveiled an analog AI chip for deep learning",
            "recipient": ""
        }
    )
    print("Result:", result)
    
    # Parse and check if sent
    data = json.loads(result)
    print("Sent:", data.get("sent"))
    print("Error:", data.get("error"))

asyncio.run(test())