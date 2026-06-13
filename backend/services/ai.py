from ollama import AsyncClient
import base64
from services.mode_manager import get_current_mode
from services.modes import MODE_PROMPTS

from database.memory import get_recent_conversations
from database.memory_manager import search_memory

from services.config import settings

from services.realtime import (
    build_realtime_context,
    direct_current_fact_answer,
    direct_local_realtime_answer,
    direct_news_answer,
)

from services.search import google_search


SYSTEM_PROMPT = """
You are JARVIS.

Rules:

- Answer exactly what the user asks.
- Give direct answers first.
- Be concise and precise.
- Use realtime information when available.
- Do not repeat search snippets.
- Do not mention memory unless relevant.
- Do not explain your reasoning.
- Prefer short answers.
- For factual questions, answer in 1-5 sentences.
- For news questions, summarize the latest information.
- For coding questions, provide code first then explanation.
- Sound like ChatGPT.
"""

client = AsyncClient(
    host=settings.ollama_host
)
def image_to_base64(image_path):

    with open(image_path, "rb") as img:
        return base64.b64encode(
            img.read()
        ).decode("utf-8")


async def complete_chat(
    message: str,
    image_path: str = None
) -> str:

    try:

        # ==================================
        # DIRECT REALTIME ANSWERS
        # ==================================

        direct_answer = direct_local_realtime_answer(message)

        if direct_answer:
            return direct_answer

        direct_fact_answer = await direct_current_fact_answer(message)

        if direct_fact_answer:
            return direct_fact_answer

        direct_news_answer_result = await direct_news_answer(message)

        if direct_news_answer_result:
            return direct_news_answer_result

        # ==================================
        # REALTIME CONTEXT
        # ==================================

        realtime_context = await build_realtime_context(message)

        # ==================================
        # GOOGLE SEARCH
        # ==================================

        search_keywords = [
            "latest",
            "news",
            "today",
            "current",
            "recent",
            "google",
            "search",
            "who won",
            "price of",
            "stock",
            "score",
            "result",
            "update",
        ]

        try:

            if any(
                keyword in message.lower()
                for keyword in search_keywords
            ):

                search_results = await google_search(message)

                if search_results:

                    search_context = ""

                    for item in search_results:

                        search_context += (
                            f"Title: {item.get('title', '')}\n"
                            f"Snippet: {item.get('snippet', '')}\n"
                            f"Link: {item.get('link', '')}\n\n"
                        )

                    realtime_context += (
                        "\n\nGOOGLE SEARCH RESULTS:\n"
                        + search_context
                    )

        except Exception as e:

            print(
                "GOOGLE SEARCH ERROR:",
                str(e)
            )

        # ==================================
        # CURRENT MODE
        # ==================================

        current_mode = get_current_mode()

        mode_prompt = MODE_PROMPTS.get(
            current_mode,
            ""
        )

        # ==================================
        # MEMORY
        # ==================================

        memory_context = ""

        try:

            memories = search_memory(message)

            for key, value in memories:

                memory_context += (
                    f"{key}: {value}\n"
                )

        except Exception as e:

            print(
                "MEMORY SEARCH ERROR:",
                str(e)
            )

        # ==================================
        # CHAT HISTORY
        # ==================================

        history = []

        try:

            recent = get_recent_conversations(10)

            for user_msg, ai_msg in recent:

                history.append(
                    {
                        "role": "user",
                        "content": user_msg
                    }
                )

                history.append(
                    {
                        "role": "assistant",
                        "content": ai_msg
                    }
                )

        except Exception as e:

            print(
                "HISTORY LOAD ERROR:",
                str(e)
            )
        # ==================================
        # SYSTEM MESSAGE
        # ==================================

        messages = [
            {
                "role": "system",
                "content": (
                    f"{SYSTEM_PROMPT}\n\n"
                    f"CURRENT MODE:\n"
                    f"{current_mode}\n\n"
                    f"MODE INSTRUCTIONS:\n"
                    f"{mode_prompt}\n\n"
                    f"REALTIME CONTEXT:\n"
                    f"{realtime_context}\n\n"
                    f"RELEVANT MEMORY:\n"
                    f"{memory_context}"
                )
            }
        ]

        messages.extend(history)

        # ==================================
        # USER MESSAGE / IMAGE
        # ==================================

        if image_path:

            image_base64 = image_to_base64(image_path)

            messages.append(
                {
                    "role": "user",
                    "content": message,
                    "images": [image_base64]
                }
            )

        else:

            messages.append(
                {
                    "role": "user",
                    "content": message
                }
            )

        # ==================================
        # OLLAMA CALL
        # ==================================

        response = await client.chat(
            model=settings.ollama_model,
            messages=messages,
            options={
                "num_predict": settings.ollama_num_predict,
                "temperature": settings.ollama_temperature,
            },
            keep_alive=settings.ollama_keep_alive,
        )

        return response["message"]["content"]
    except Exception as e:

        print(
            "OLLAMA ERROR:",
            str(e)
        )

        return f"Ollama Error: {str(e)}"