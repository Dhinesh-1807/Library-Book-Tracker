
from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)


# Database connection
def get_db_connection():
    conn = sqlite3.connect("library.db")
    conn.row_factory = sqlite3.Row
    return conn


# Home page - Display and search books
@app.route("/")
@app.route("/")
def index():
    search = request.args.get("search", "")
    filter_type = request.args.get("filter", "")

    conn = get_db_connection()

    query = "SELECT * FROM books WHERE 1=1"
    params = []

    if search:
        query += " AND title LIKE ?"
        params.append("%" + search + "%")

    if filter_type == "available":
        query += " AND status = 'Available'"

    books = conn.execute(query, params).fetchall()

    total_books = conn.execute(
        "SELECT COUNT(*) FROM books"
    ).fetchone()[0]

    available_books = conn.execute(
        "SELECT COUNT(*) FROM books WHERE status = 'Available'"
    ).fetchone()[0]

    issued_books = conn.execute(
        "SELECT COUNT(*) FROM books WHERE status = 'Issued'"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        books=books,
        search=search,
        filter_type=filter_type,
        total_books=total_books,
        available_books=available_books,
        issued_books=issued_books
    )

    return render_template(
    "index.html",
    books=books,
    search=search,
    filter_type=filter_type,
    total_books=total_books,
    available_books=available_books,
    issued_books=issued_books
)



# Add new book
@app.route("/add", methods=["GET", "POST"])
def add_book():

    if request.method == "POST":
        title = request.form["title"]
        author = request.form["author"]

        conn = get_db_connection()

        conn.execute(
            "INSERT INTO books (title, author) VALUES (?, ?)",
            (title, author)
        )

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("add_book.html")


# Issue book
@app.route("/issue/<int:id>")
def issue_book(id):

    conn = get_db_connection()

    conn.execute(
        "UPDATE books SET status = 'Issued' WHERE id = ? AND status = 'Available'",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/")


# Return book
@app.route("/return/<int:id>")
def return_book(id):

    conn = get_db_connection()

    conn.execute(
        "UPDATE books SET status = 'Available' WHERE id = ? AND status = 'Issued'",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
