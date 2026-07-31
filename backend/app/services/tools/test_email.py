import asyncio
from notifications import generate_email

async def test_email():
    result = await generate_email(
        subject='Test Email from AI Assistant',
        body='This is a test email to verify SMTP configuration.',
        recipient='marriamsiddiqui@gmail.com'
    )
    print(result)

asyncio.run(test_email())