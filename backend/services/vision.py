# services/vision.py

from ollama import AsyncClient

client = AsyncClient()

async def analyze_screenshot(image_path):

    response = await client.chat(
        model="llava",
        messages=[
            {
                "role": "user",
                "content": "Describe what is visible on this screen.",
                "images": [image_path]
            }
        ]
    )

    return response["message"]["content"]