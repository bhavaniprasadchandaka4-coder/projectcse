from flask import Flask, render_template, request, redirect
import sqlite3
import pickle
import matplotlib.pyplot as plt

app = Flask(__name__)

model = pickle.load(open("model.pkl", "rb"))

# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect("database.db")
    
    conn.execute('''CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT)''')

    conn.execute('''CREATE TABLE IF NOT EXISTS students(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        aat FLOAT, gat FLOAT, math FLOAT,
        english FLOAT, cs FLOAT,
        predicted_gpa FLOAT)''')

    conn.close()

init_db()

# ---------------- LOGIN ----------------
@app.route('/')
def login_page():
    return render_template("login.html")

@app.route('/login', methods=['POST'])
def login():
    user = request.form['username']
    pwd = request.form['password']

    conn = sqlite3.connect("database.db")
    data = conn.execute("SELECT * FROM users WHERE username=? AND password=?", (user, pwd)).fetchone()
    conn.close()

    if data:
        return redirect('/dashboard')
    else:
        return "Invalid Login"

# ---------------- REGISTER ----------------
@app.route('/register')
def register_page():
    return render_template("register.html")

@app.route('/register_user', methods=['POST'])
def register_user():
    user = request.form['username']
    pwd = request.form['password']

    conn = sqlite3.connect("database.db")
    conn.execute("INSERT INTO users (username, password) VALUES (?,?)", (user, pwd))
    conn.commit()
    conn.close()

    return redirect('/')

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():
    conn = sqlite3.connect("database.db")
    data = conn.execute("SELECT * FROM students").fetchall()
    conn.close()
    return render_template("dashboard.html", data=data)

# ---------------- PREDICTION ----------------
@app.route('/predict_page')
def predict_page():
    return render_template("predict.html")

@app.route('/predict', methods=['POST'])
def predict():
    aat = float(request.form['aat'])
    gat = float(request.form['gat'])
    math = float(request.form['math'])
    english = float(request.form['english'])
    cs = float(request.form['cs'])

    pred = model.predict([[aat, gat, math, english, cs]])
    result = round(pred[0], 2)

    conn = sqlite3.connect("database.db")
    conn.execute("INSERT INTO students (aat, gat, math, english, cs, predicted_gpa) VALUES (?,?,?,?,?,?)",
                 (aat, gat, math, english, cs, result))
    conn.commit()
    conn.close()

    return render_template("result.html", prediction=result)

# ---------------- GRAPH ----------------
@app.route('/graph')
def graph():
    conn = sqlite3.connect("database.db")
    data = conn.execute("SELECT predicted_gpa FROM students").fetchall()
    conn.close()

    gpas = [x[0] for x in data]

    plt.figure()
    plt.hist(gpas)
    plt.title("GPA Distribution")
    plt.savefig("static/graph.png")

    return render_template("graph.html")

# ---------------- PDF REPORT ----------------
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

@app.route('/report')
def report():
    doc = SimpleDocTemplate("report.pdf")
    styles = getSampleStyleSheet()

    content = []
    content.append(Paragraph("Student Performance Report", styles['Title']))
    content.append(Paragraph("Generated using ML Model", styles['Normal']))

    doc.build(content)

    return "Report Generated Successfully!"

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)