import requests

from services.config import settings


SERPER_URL = "https://google.serper.dev/search"


async def google_search(query: str):

    try:

        headers = {
            "X-API-KEY": settings.serper_api_key,
            "Content-Type": "application/json"
        }

        payload = {
            "q": query
        }

        response = requests.post(
            SERPER_URL,
            json=payload,
            headers=headers,
            timeout=10
        )

        data = response.json()

        results = []

        for item in data.get("organic", [])[:5]:

            results.append({
                "title": item.get("title"),
                "link": item.get("link"),
                "snippet": item.get("snippet")
            })

        return results

    except Exception as e:

        print("SEARCH ERROR:", str(e))

        return []