import asyncio
import sys
import os

# Add the backend folder to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.tools.notifications import generate_email

async def test_email():
    result = await generate_email(
        subject='Test Email',
        body='This is a test.',
        recipient='marriamsiddiqui@gmail.com'
    )
    print(result)

asyncio.run(test_email())