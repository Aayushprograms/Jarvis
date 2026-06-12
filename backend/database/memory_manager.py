from database.db import connect


def save_memory(
    key: str,
    value: str,
    category: str = "general"
):
    with connect() as conn:

        conn.execute(
            """
            INSERT INTO memories
            (
                memory_key,
                memory_value,
                category
            )
            VALUES (?, ?, ?)
            """,
            (
                key,
                value,
                category
            )
        )


def get_all_memories():

    with connect() as conn:

        return conn.execute(
            """
            SELECT
                memory_key,
                memory_value,
                category
            FROM memories
            """
        ).fetchall()


def search_memory(query: str):

    query = query.lower()

    memories = get_all_memories()

    results = []

    for key, value, category in memories:

        text = f"{key} {value}".lower()

        if any(
            word in text
            for word in query.split()
        ):
            results.append(
                (key, value)
            )

    return results[:10]