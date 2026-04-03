from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
import datetime
import sqlite3
import os
from openai import OpenAI
import qrcode

app = FastAPI()
client = OpenAI()

# ✅ CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🧾 Error Log
def log_error(error_message):
    with open("error_log.txt", "a") as f:
        f.write(f"{datetime.datetime.now()} - {error_message}\n")

# 🤖 AI RESPONSE
def generate_ai_response(rating, comment):
    prompt = f"""
Du bist ein freundlicher, professioneller Kundenservice.

Bewertung: {rating} Sterne
Kommentar: {comment or "Kein Kommentar"}

Antworte kurz, persönlich und professionell (max 2–3 Sätze).
"""
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Premium Kundenservice"},
                {"role": "user", "content": prompt}
            ],
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        log_error(str(e))
        return "Danke für dein Feedback 🙏"

# 🗄️ DB INIT
def init_db():
    conn = sqlite3.connect("reviews.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rating INTEGER,
            comment TEXT,
            business_id INTEGER,
            created_at TEXT,
            ai_response TEXT
        )
    """)

    conn.commit()
    conn.close()

# 💾 SAVE
def save_review(rating, comment, business_id):
    conn = sqlite3.connect("reviews.db")
    cursor = conn.cursor()

    ai_response = generate_ai_response(rating, comment)

    cursor.execute("""
        INSERT INTO reviews (rating, comment, business_id, created_at, ai_response)
        VALUES (?, ?, ?, ?, ?)
    """, (rating, comment or "", business_id, str(datetime.datetime.now()), ai_response))

    conn.commit()
    conn.close()

    return ai_response

# 📦 MODELS
class ReviewRequest(BaseModel):
    rating: int
    comment: str | None = None
    business_id: int

class BusinessCreate(BaseModel):
    name: str
    google_link: str

# 🏢 BUSINESSES (in Memory – später DB)
businesses = {
    1: {
        "name": "Friseur Müller",
        "google_link": "https://search.google.com/local/writereview?placeid=XXXX"
    }
}

# 🌐 FRONTEND
@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <html>
    <body style="font-family: Arial; text-align: center; margin-top: 100px; background:#f5f5f5;">

        <div style="background:white; padding:30px; border-radius:12px; width:350px; margin:auto;">
            <h2>Wie war deine Erfahrung?</h2>

            <div>
                <button onclick="setRating(1)">⭐</button>
                <button onclick="setRating(2)">⭐⭐</button>
                <button onclick="setRating(3)">⭐⭐⭐</button>
                <button onclick="setRating(4)">⭐⭐⭐⭐</button>
                <button onclick="setRating(5)">⭐⭐⭐⭐⭐</button>
            </div>

            <br>

            <textarea id="text" placeholder="Optionales Feedback..." style="width:100%;height:100px;"></textarea>

            <br><br>

            <button onclick="sendReview()">Senden</button>
        </div>

        <script>
        let selectedRating = 0;

        const params = new URLSearchParams(window.location.search);
        const businessId = parseInt(params.get("business_id")) || 1;

        function setRating(rating) {
            selectedRating = rating;
        }

        async function sendReview() {
            if (selectedRating === 0) {
                alert("Bitte wähle eine Bewertung");
                return;
            }

            const text = document.getElementById("text").value;

            const res = await fetch("/review", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({
                    rating: selectedRating,
                    comment: text,
                    business_id: businessId
                })
            });

            const data = await res.json();

            if (data.redirect && data.url) {
                document.body.innerHTML = `
                    <h2>⭐ Danke dir!</h2>
                    <a href="${data.url}" target="_blank">
                        <button>👉 Google Bewertung</button>
                    </a>
                    <p id="aiText">${data.ai_response}</p>
                    <button onclick="copyAI()">📋 Kopieren</button>
                `;
            } else {
                document.body.innerHTML = `
                    <h2>🙏 Danke für dein Feedback</h2>
                    <p>${data.message}</p>
                    <p id="aiText">${data.ai_response}</p>
                    <button onclick="copyAI()">📋 Kopieren</button>
                `;
            }
        }

        function copyAI() {
            navigator.clipboard.writeText(document.getElementById("aiText").innerText);
            alert("Kopiert!");
        }
        </script>
    </body>
    </html>
    """

# 🚀 REVIEW
@app.post("/review")
async def review(data: ReviewRequest):
    try:
        if data.business_id not in businesses:
            raise HTTPException(status_code=404, detail="Business nicht gefunden")

        ai_response = save_review(data.rating, data.comment, data.business_id)
        review_link = businesses[data.business_id]["google_link"]

        if data.rating >= 4:
            return {"redirect": True, "url": review_link, "ai_response": ai_response}

        return {"redirect": False, "message": "Was lief schief? 🙏", "ai_response": ai_response}

    except Exception as e:
        log_error(str(e))
        raise HTTPException(status_code=500, detail="Server Fehler")

# 📊 DASHBOARD
@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    conn = sqlite3.connect("reviews.db")
    cursor = conn.cursor()

    cursor.execute("SELECT rating, comment, created_at, ai_response, business_id FROM reviews ORDER BY id DESC")
    reviews = cursor.fetchall()
    conn.close()

    html = "<h1>📊 Dashboard</h1><table border='1'>"

    for r in reviews:
        name = businesses.get(r[4], {}).get("name", "Unbekannt")
        html += f"<tr><td>{name}</td><td>{'⭐'*r[0]}</td><td>{r[1]}</td><td>{r[3]}</td></tr>"

    html += "</table>"
    return html

# 🧑‍💼 ADMIN PANEL
@app.get("/admin", response_class=HTMLResponse)
def admin():
    html = "<h1>🏢 Kunden</h1><ul>"

    for id, b in businesses.items():
        html += f"""
        <li>
            {b['name']}<br>
            <a href='/?business_id={id}'>🔗 Öffnen</a><br>
            <a href='/qr/{id}'>📱 QR Code</a><br><br>
        </li>
        """

    html += "</ul>"
    return html

# ➕ ADD BUSINESS
@app.post("/add-business")
def add_business(data: BusinessCreate):
    new_id = max(businesses.keys()) + 1

    businesses[new_id] = {
        "name": data.name,
        "google_link": data.google_link
    }

    return {"business_id": new_id, "qr": f"/qr/{new_id}"}

# 📱 QR CODE
@app.get("/qr/{business_id}")
def qr(business_id: int):
    if business_id not in businesses:
        raise HTTPException(status_code=404, detail="Business nicht gefunden")

    url = f"http://192.168.0.195:8000/?business_id={business_id}"

    img = qrcode.make(url)
    path = f"qr_{business_id}.png"
    img.save(path)

    return FileResponse(path)

# 🚀 INIT
init_db()