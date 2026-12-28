import sqlite3
from langchain_core.tools import tool


db = sqlite3.connect("memory.db")
# db.execute("""CREATE TABLE IF NOT EXISTS memory (
#     id INTEGER PRIMARY KEY,
#     text TEXT NOT NULL,
#     tag TEXT,
#     created_at TEXT DEFAULT CURRENT_TIMESTAMP
# )""")

@tool
def save_memory(text, tag="preference"):
    """Tool used to save memory to the database of important things to remember.

    Args:
        text (str): Text that to remember
        tag (str, optional): For searching. Defaults to "preference".

    Returns:
        str: "saved" for successfull saving | Error 
    """
    with db:
        db.execute("INSERT INTO memory (text, tag) VALUES (?, ?)", (text, tag))
    return "saved"

@tool
def search_memory(query, limit=5):
    """Get saved memory from the database.

    Args:
        query (str): query to search.
        limit (int, optional): maximum number of records to fetch from database. Defaults to 5.

    Returns:
        list[str]: List of saved memory as text.
    """
    words = query.split()
    if not words:
        return []
    where = " OR ".join(["text LIKE ? OR tag LIKE ?"] * len(words))
    params = [f"%{w}%" for w in words for _ in range(2)]
    rows = db.execute(
        f"SELECT text, tag, created_at FROM memory WHERE {where} ORDER BY id DESC LIMIT ?",
        (*params, limit),
    )
    return rows.fetchall()

if __name__ == "__main__":
    save_memory("Keep tweets short, no hashtags", "style")
    print(search_memory("tweets style"))