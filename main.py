import psycopg2
from fastmcp import FastMCP

mcp = FastMCP("Expense_Tracker")

def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="expense_db",
        user="my_mcp_user",
        password="Atifkhan@1"
    )

# create table safely on startup
def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id SERIAL PRIMARY KEY,
        title VARCHAR(255) NOT NULL,
        amount DECIMAL(10,2) NOT NULL,
        category VARCHAR(100) NOT NULL,
        summary TEXT,
        expense_date DATE NOT NULL
    )
    """)

    conn.commit()
    cur.close()
    conn.close()

init_db()


@mcp.tool()
def add_expense(title: str, summary: str, amount: float, category: str, expense_date: str):
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO expenses
            (title, amount, category, summary, expense_date)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (title, amount, category, summary, expense_date)
        )

        conn.commit()
        cur.close()
        conn.close()

        return f"Expense '{title}' added successfully."

    except Exception as e:
        return f"Error: {str(e)}"


@mcp.tool()
def view_list():
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT * FROM expenses")
        rows = cur.fetchall()

        conn.close()

        return [
            {
                "id": r[0],
                "title": r[1],
                "amount": float(r[2]),
                "category": r[3],
                "summary": r[4],
                "expense_date": str(r[5])
            }
            for r in rows
        ]

    except Exception as e:
        return {"error": str(e)}  

@mcp.tool()
def delete_expense(expense_id: int):
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            "DELETE FROM expenses WHERE id = %s",
            (expense_id,)
        )

        conn.commit()
        conn.close()

        if cur.rowcount == 0:
            return {"status": "not_found", "message": f"No expense with id {expense_id}"}

        return {"status": "success", "message": f"Expense {expense_id} deleted"}

    except Exception as e:
        return {"status": "error", "message": str(e)}


@mcp.tool()
def update_expense_by_id(expense_id: int, title: str, amount: float, category: str, summary: str, expense_date: str):
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            """
            UPDATE expenses
            SET title = %s,
                amount = %s,
                category = %s,
                summary = %s,
                expense_date = %s
            WHERE id = %s
            """,
            (title, amount, category, summary, expense_date, expense_id)
        )

        conn.commit()
        conn.close()

        if cur.rowcount == 0:
            return {"status": "not_found", "message": f"No expense with id {expense_id}"}

        return {"status": "success", "message": f"Expense {expense_id} updated"}

    except Exception as e:
        return {"status": "error", "message": str(e)}


if __name__ == "__main__":
    mcp.run()