from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.secret_key = "secret123"

# ================= DATABASE SETUP =================

basedir = os.path.abspath(os.path.dirname(__file__))

db_path = os.path.join(basedir, "students.db")

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# ================= UPLOAD FOLDER =================

UPLOAD_FOLDER = os.path.join(basedir, "uploads")

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

db = SQLAlchemy(app)

# ================= MODEL =================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)

# ================= HOME =================

@app.route('/')
def home():
    return render_template("home.html")

# ================= REGISTER =================

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            return "User already exists"

        new_user = User(
            email=email,
            password=password,
            role="student"
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for('login'))

    return render_template("register.html")

# ================= LOGIN =================

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(
            email=email,
            password=password
        ).first()

        if user:

            session['user'] = user.email
            session['role'] = user.role

            if user.role == "admin":
                return redirect(url_for('admin'))

            return redirect(url_for('dashboard'))

        else:
            return "Invalid Email or Password"

    return render_template("login.html")

# ================= DASHBOARD =================

@app.route('/dashboard')
def dashboard():

    if 'user' not in session:
        return redirect(url_for('login'))

    return render_template(
        "dashboard.html",
        user=session['user']
    )

# ================= ADMIN =================

@app.route('/admin')
def admin():

    if 'role' not in session:
        return "Access Denied"

    if session['role'] != "admin":
        return "Access Denied"

    users = User.query.all()

    return render_template(
        "admin.html",
        users=users
    )

# ================= FILE UPLOAD =================

@app.route('/upload', methods=['POST'])
def upload():

    if 'user' not in session:
        return redirect(url_for('login'))

    if 'file' not in request.files:
        return "No file selected"

    file = request.files['file']

    if file.filename == '':
        return "No file selected"

    filepath = os.path.join(
        app.config['UPLOAD_FOLDER'],
        file.filename
    )

    file.save(filepath)

    return "File Uploaded Successfully"

# ================= LOGOUT =================

@app.route('/logout')
def logout():

    session.clear()

    return redirect(url_for('home'))

# ================= INITIAL DATABASE =================

with app.app_context():

    db.create_all()

    admin_exists = User.query.filter_by(
        email="admin@gmail.com"
    ).first()

    if not admin_exists:

        admin = User(
            email="admin@gmail.com",
            password="admin123",
            role="admin"
        )

        db.session.add(admin)
        db.session.commit()

# ================= RUN APP =================

if __name__ == '__main__':

    port = int(os.environ.get("PORT", 5000))

    app.run(
        host='0.0.0.0',
        port=port,
        debug=True
    )