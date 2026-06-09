# 🏥 AI Health Assistant Chatbot

> **Capstone Project – Web Development**
> Supporting **UN SDG 3: Good Health & Well-being**

An intelligent web-based health assistant that helps users manage medications, track health metrics, and get AI-powered health guidance 24/7.

---

## 🌟 Features

| Feature | Description |
|---|---|
| 🤖 AI Health Chatbot | Powered by OpenAI GPT – answers health & medication questions |
| 💊 Medication Tracker | Add medications, mark as taken, track daily adherence |
| 📊 Health Log | Log blood pressure, blood sugar, weight, sleep, exercise |
| 💡 AI Insights | Personalized alerts based on your health data |
| 🔐 User Auth | Secure registration and login with hashed passwords |
| 📋 Dashboard | Daily health summary at a glance |

---

## 🛠️ Tech Stack

- **Backend:** Python 3.x + Flask
- **AI:** OpenAI API (GPT-3.5-turbo)
- **Database:** SQLite + SQLAlchemy ORM
- **Frontend:** HTML5, CSS3, Bootstrap 5, JavaScript
- **Auth:** Flask-Login + Werkzeug password hashing

---

## 🚀 Setup & Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/ai-health-assistant-chatbot.git
cd ai-health-assistant-chatbot
```

### 2. Create and activate a virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Create a `.env` file in the root directory:
```
OPENAI_API_KEY=your-openai-api-key-here
SECRET_KEY=any-random-secret-string
```
Get your OpenAI API key from: https://platform.openai.com/api-keys

### 5. Run the application
```bash
python app.py
```

Open your browser and go to: **http://127.0.0.1:5000**

---

## 📁 Project Structure

```
ai-health-assistant-chatbot/
│
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── .env                    # API keys (not committed to GitHub)
├── .gitignore
│
├── templates/              # HTML pages (Jinja2)
│   ├── base.html           # Navbar + layout
│   ├── index.html          # Landing page
│   ├── register.html       # Registration
│   ├── login.html          # Login
│   ├── dashboard.html      # Main dashboard
│   ├── medications.html    # Medication tracker
│   ├── health_log.html     # Health logging
│   ├── chat.html           # AI chatbot interface
│   └── profile.html        # User profile
│
└── static/
    └── css/
        └── style.css       # Custom styling
```

---

## 🎯 SDG Alignment

This project directly supports **UN Sustainable Development Goal 3 – Good Health & Well-being** by:

- Improving medication adherence for chronic disease patients
- Providing 24/7 AI health guidance for underserved communities
- Enabling preventive care through daily health monitoring
- Making health literacy accessible to everyone for free

---

## 🔮 Future Scope

- 📱 Mobile app (Flutter / React Native)
- 🗣️ Voice interface for elderly users
- 🌐 Multilingual support (Hindi, Telugu, Tamil)
- 👨‍⚕️ Doctor portal for remote patient monitoring
- ⌚ Wearable device integration
- 📷 Prescription scanner using OCR

---

## ⚠️ Disclaimer

This application provides general health information only and is not a substitute for professional medical advice. Always consult a qualified healthcare provider for medical decisions.

---

*Made with ❤️ for LeapNextGen Scholar Capstone – SDG 3*
