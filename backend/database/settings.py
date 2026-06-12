from database.db import connect


def set_setting(key: str, value: str):

    with connect() as conn:

        conn.execute(
            """
            INSERT OR REPLACE INTO assistant_settings
            (key, value)
            VALUES (?, ?)
            """,
            (key, value)
        )


def get_setting(key: str):

    with connect() as conn:

        row = conn.execute(
            """
            SELECT value
            FROM assistant_settings
            WHERE key=?
            """,
            (key,)
        ).fetchone()

    if row:
        return row[0]

    return None