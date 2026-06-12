from database.db import connect


def save_conversation(user_text: str, assistant_text: str):
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO conversations
            (user_text, assistant_text)
            VALUES (?, ?)
            """,
            (user_text, assistant_text),
        )


def get_recent_conversations(limit: int = 10):
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT user_text, assistant_text
            FROM conversations
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return list(reversed(rows))


def save_memory(
    key: str,
    value: str,
    category: str = "personal",
    importance: int = 5,
):
    with connect() as conn:

        existing = conn.execute(
            """
            SELECT id
            FROM memories
            WHERE key = ?
            """,
            (key,),
        ).fetchone()

        if existing:

            conn.execute(
                """
                UPDATE memories
                SET value = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE key = ?
                """,
                (value, key),
            )

        else:

            conn.execute(
                """
                INSERT INTO memories
                (key, value, category, importance)
                VALUES (?, ?, ?, ?)
                """,
                (
                    key,
                    value,
                    category,
                    importance,
                ),
            )


def get_memory(key: str):

    with connect() as conn:

        row = conn.execute(
            """
            SELECT value
            FROM memories
            WHERE key = ?
            """,
            (key,),
        ).fetchone()

    return row[0] if row else None


def get_all_memories():

    with connect() as conn:

        rows = conn.execute(
            """
            SELECT key, value
            FROM memories
            ORDER BY importance DESC
            """
        ).fetchall()

    return rows