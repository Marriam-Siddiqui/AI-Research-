import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.tools.notifications import generate_email

async def test_email():
    result = await generate_email(
        subject='Test from marriamsiddiqui4',
        body='This is a test email from marriamsiddiqui4@gmail.com',
        recipient='smarriamzzz@gmail.com'
    )
    print(result)

asyncio.run(test_email())