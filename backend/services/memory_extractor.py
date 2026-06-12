from database.memory_manager import save_memory


def extract_memory(text: str):

    lower = text.lower()

    patterns = [
        "my favourite colour is",
        "my favorite colour is",
        "my favorite color is",
        "my favourite color is",
        "i like",
        "my birthday is",
        "i live in",
        "my name is",
        "i study",
        "i work at"
    ]

    for pattern in patterns:
        if pattern in lower:
            save_memory(
                text,
                category="personal",
                importance=5
            )
            return True

    return False