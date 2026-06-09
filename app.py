from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "your-secret-key-change-this")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///healthbot.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ─── MODELS ───────────────────────────────────────────────────────────────────

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    age = db.Column(db.Integer)
    conditions = db.Column(db.String(300))  # e.g. "diabetes, hypertension"
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    medications = db.relationship("Medication", backref="user", lazy=True)
    health_logs = db.relationship("HealthLog", backref="user", lazy=True)
    chat_messages = db.relationship("ChatMessage", backref="user", lazy=True)

class Medication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    dosage = db.Column(db.String(50))        # e.g. "500mg"
    frequency = db.Column(db.String(50))     # e.g. "Twice daily"
    time_of_day = db.Column(db.String(50))   # e.g. "Morning, Night"
    taken_today = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class HealthLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    log_date = db.Column(db.Date, default=date.today)
    blood_pressure = db.Column(db.String(20))   # e.g. "120/80"
    blood_sugar = db.Column(db.Float)            # mg/dL
    weight = db.Column(db.Float)                 # kg
    sleep_hours = db.Column(db.Float)
    exercise_minutes = db.Column(db.Integer)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    role = db.Column(db.String(10))   # "user" or "assistant"
    content = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ─── HELPERS ──────────────────────────────────────────────────────────────────

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def get_current_user():
    return User.query.get(session["user_id"]) if "user_id" in session else None

def build_system_prompt(user):
    conditions = user.conditions or "none reported"
    meds = [f"{m.name} ({m.dosage}, {m.frequency})" for m in user.medications]
    med_str = ", ".join(meds) if meds else "none"
    return f"""You are an AI Health Assistant Chatbot. You help users manage medications, track health, and answer health-related questions in a clear, safe, and friendly manner.

Current user profile:
- Name: {user.name}
- Age: {user.age or 'Not provided'}
- Known conditions: {conditions}
- Current medications: {med_str}

Guidelines:
- Always be empathetic, clear, and supportive.
- Provide general health information and guidance based on the user's profile.
- For medication questions, reference the user's medication list when relevant.
- Always recommend consulting a doctor for serious symptoms or medical decisions.
- Keep responses concise and easy to understand.
- Never diagnose diseases or prescribe medications.
- If asked about an emergency, immediately advise calling emergency services."""

# ─── ROUTES: AUTH ─────────────────────────────────────────────────────────────

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        age = request.form.get("age", "")
        conditions = request.form.get("conditions", "").strip()

        if not name or not email or not password:
            flash("Name, email and password are required.", "danger")
            return redirect(url_for("register"))

        if User.query.filter_by(email=email).first():
            flash("Email already registered. Please log in.", "warning")
            return redirect(url_for("login"))

        user = User(
            name=name, email=email,
            password=generate_password_hash(password),
            age=int(age) if age.isdigit() else None,
            conditions=conditions
        )
        db.session.add(user)
        db.session.commit()
        session["user_id"] = user.id
        flash(f"Welcome, {user.name}! Your account has been created.", "success")
        return redirect(url_for("dashboard"))

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            flash(f"Welcome back, {user.name}!", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))

# ─── ROUTES: DASHBOARD ────────────────────────────────────────────────────────

@app.route("/dashboard")
@login_required
def dashboard():
    user = get_current_user()
    today_log = HealthLog.query.filter_by(user_id=user.id, log_date=date.today()).first()
    recent_logs = HealthLog.query.filter_by(user_id=user.id).order_by(HealthLog.log_date.desc()).limit(5).all()
    medications = Medication.query.filter_by(user_id=user.id).all()
    taken = sum(1 for m in medications if m.taken_today)
    return render_template("dashboard.html", user=user, today_log=today_log,
                           recent_logs=recent_logs, medications=medications,
                           taken=taken, total=len(medications))

# ─── ROUTES: MEDICATIONS ──────────────────────────────────────────────────────

@app.route("/medications")
@login_required
def medications():
    user = get_current_user()
    meds = Medication.query.filter_by(user_id=user.id).order_by(Medication.created_at.desc()).all()
    return render_template("medications.html", user=user, medications=meds)

@app.route("/medications/add", methods=["POST"])
@login_required
def add_medication():
    user = get_current_user()
    med = Medication(
        user_id=user.id,
        name=request.form.get("name", "").strip(),
        dosage=request.form.get("dosage", "").strip(),
        frequency=request.form.get("frequency", "").strip(),
        time_of_day=request.form.get("time_of_day", "").strip()
    )
    db.session.add(med)
    db.session.commit()
    flash(f"Medication '{med.name}' added successfully!", "success")
    return redirect(url_for("medications"))

@app.route("/medications/toggle/<int:med_id>", methods=["POST"])
@login_required
def toggle_medication(med_id):
    med = Medication.query.get_or_404(med_id)
    if med.user_id != session["user_id"]:
        return jsonify({"error": "Unauthorized"}), 403
    med.taken_today = not med.taken_today
    db.session.commit()
    return jsonify({"taken": med.taken_today, "name": med.name})

@app.route("/medications/delete/<int:med_id>", methods=["POST"])
@login_required
def delete_medication(med_id):
    med = Medication.query.get_or_404(med_id)
    if med.user_id != session["user_id"]:
        flash("Unauthorized.", "danger")
        return redirect(url_for("medications"))
    db.session.delete(med)
    db.session.commit()
    flash(f"Medication '{med.name}' removed.", "info")
    return redirect(url_for("medications"))

# ─── ROUTES: HEALTH LOG ───────────────────────────────────────────────────────

@app.route("/health-log")
@login_required
def health_log():
    user = get_current_user()
    logs = HealthLog.query.filter_by(user_id=user.id).order_by(HealthLog.log_date.desc()).limit(30).all()
    today_log = HealthLog.query.filter_by(user_id=user.id, log_date=date.today()).first()
    return render_template("health_log.html", user=user, logs=logs, today_log=today_log)

@app.route("/health-log/add", methods=["POST"])
@login_required
def add_health_log():
    user = get_current_user()
    existing = HealthLog.query.filter_by(user_id=user.id, log_date=date.today()).first()
    if existing:
        existing.blood_pressure = request.form.get("blood_pressure", "").strip()
        existing.blood_sugar = float(request.form.get("blood_sugar") or 0) or None
        existing.weight = float(request.form.get("weight") or 0) or None
        existing.sleep_hours = float(request.form.get("sleep_hours") or 0) or None
        existing.exercise_minutes = int(request.form.get("exercise_minutes") or 0) or None
        existing.notes = request.form.get("notes", "").strip()
        flash("Today's health log updated!", "success")
    else:
        log = HealthLog(
            user_id=user.id,
            blood_pressure=request.form.get("blood_pressure", "").strip(),
            blood_sugar=float(request.form.get("blood_sugar") or 0) or None,
            weight=float(request.form.get("weight") or 0) or None,
            sleep_hours=float(request.form.get("sleep_hours") or 0) or None,
            exercise_minutes=int(request.form.get("exercise_minutes") or 0) or None,
            notes=request.form.get("notes", "").strip()
        )
        db.session.add(log)
        flash("Health log saved for today!", "success")
    db.session.commit()
    return redirect(url_for("health_log"))

# ─── ROUTES: CHAT ─────────────────────────────────────────────────────────────

@app.route("/chat")
@login_required
def chat():
    user = get_current_user()
    history = ChatMessage.query.filter_by(user_id=user.id).order_by(ChatMessage.created_at.asc()).limit(50).all()
    return render_template("chat.html", user=user, history=history)

@app.route("/chat/send", methods=["POST"])
@login_required
def chat_send():
    user = get_current_user()
    data = request.get_json()
    user_message = data.get("message", "").strip()
    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    # Save user message
    db.session.add(ChatMessage(user_id=user.id, role="user", content=user_message))
    db.session.commit()

    # Build conversation history for context
    history = ChatMessage.query.filter_by(user_id=user.id).order_by(ChatMessage.created_at.asc()).limit(20).all()
    messages = [{"role": "system", "content": build_system_prompt(user)}]
    messages += [{"role": m.role, "content": m.content} for m in history]

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=500,
            temperature=0.7
        )
        reply = response.choices[0].message.content.strip()
    except Exception as e:
        reply = f"I'm sorry, I encountered an error: {str(e)}. Please check your OpenAI API key."

    # Save assistant reply
    db.session.add(ChatMessage(user_id=user.id, role="assistant", content=reply))
    db.session.commit()

    return jsonify({"reply": reply})

@app.route("/chat/clear", methods=["POST"])
@login_required
def clear_chat():
    ChatMessage.query.filter_by(user_id=session["user_id"]).delete()
    db.session.commit()
    return jsonify({"status": "cleared"})

# ─── ROUTES: PROFILE ──────────────────────────────────────────────────────────

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user = get_current_user()
    if request.method == "POST":
        user.name = request.form.get("name", user.name).strip()
        user.age = int(request.form.get("age") or 0) or user.age
        user.conditions = request.form.get("conditions", "").strip()
        db.session.commit()
        flash("Profile updated successfully!", "success")
        return redirect(url_for("profile"))
    return render_template("profile.html", user=user)

# ─── MAIN ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
