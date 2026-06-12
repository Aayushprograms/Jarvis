import re

from database.memory import save_memory


def process_memory(user_message: str):

    text = user_message.lower()

    patterns = [

        (
            r"my favourite colour is (.+)",
            "favourite_colour",
        ),

        (
            r"my favorite color is (.+)",
            "favourite_colour",
        ),

        (
            r"my favourite food is (.+)",
            "favourite_food",
        ),

        (
            r"my birthday is (.+)",
            "birthday",
        ),

        (
            r"i study at (.+)",
            "college",
        ),

        (
            r"i live in (.+)",
            "city",
        ),
    ]

    for pattern, key in patterns:

        match = re.search(pattern, text)

        if match:

            value = match.group(1).strip()

            save_memory(
                key,
                value,
            )

            return True

    return False