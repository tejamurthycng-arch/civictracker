from flask import Flask, render_template, request, redirect, session, send_from_directory
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "civictrack_secret"

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ---------------- DATABASE ---------------- #

def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS issues(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    description TEXT,
    location TEXT,
    image TEXT,
    status TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()


# ---------------- HOME ---------------- #

@app.route("/")
def home():
    return redirect("/login")


# ---------------- SIGNUP ---------------- #

@app.route("/signup", methods=["GET","POST"])
def signup():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        try:
            c.execute("INSERT INTO users(username,password) VALUES (?,?)",
                      (username,password))
            conn.commit()
        except:
            conn.close()
            return "Username already exists"

        conn.close()
        return redirect("/login")

    return render_template("signup.html")


# ---------------- LOGIN ---------------- #

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        c.execute("SELECT * FROM users WHERE username=? AND password=?",
                  (username,password))

        user = c.fetchone()
        conn.close()

        if user:
            session["user"] = username
            return redirect("/dashboard")

        return "Invalid login"

    return render_template("login.html")


# ---------------- LOGOUT ---------------- #

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# ---------------- DASHBOARD ---------------- #

@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    return render_template("index.html")


# ---------------- REPORT ISSUE ---------------- #

@app.route("/report", methods=["GET","POST"])
def report():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        title = request.form["title"]
        description = request.form["description"]
        location = request.form["location"]

        image = request.files["image"]
        filename = ""

        if image:
            filename = image.filename
            image.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        c.execute("""
        INSERT INTO issues(title,description,location,image,status)
        VALUES (?,?,?,?,?)
        """,(title,description,location,filename,"Pending"))

        conn.commit()
        conn.close()

        return redirect("/issues")

    return render_template("report.html")


# ---------------- VIEW ISSUES ---------------- #

@app.route("/issues")
def issues():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT * FROM issues")
    issues = c.fetchall()

    conn.close()

    return render_template("issues.html", issues=issues)


# ---------------- ADMIN DASHBOARD ---------------- #

@app.route("/admin")
def admin():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM issues")
    total = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM issues WHERE status='Pending'")
    pending = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM issues WHERE status='Resolved'")
    resolved = c.fetchone()[0]

    conn.close()

    return render_template("admin.html",
                           total=total,
                           pending=pending,
                           resolved=resolved)


# ---------------- MAP ---------------- #

@app.route("/map")
def map_view():

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT * FROM issues")
    issues = c.fetchall()

    conn.close()

    return render_template("map.html", issues=issues)


# ---------------- HEATMAP ---------------- #

@app.route("/heatmap")
def heatmap():

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT * FROM issues")
    issues = c.fetchall()

    conn.close()

    return render_template("heatmap.html", issues=issues)


# ---------------- IMAGE ROUTE ---------------- #

@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory("uploads", filename)


if __name__ == "__main__":
    app.run(debug=True)