from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import datetime

app = FastAPI()

# CORS erlauben
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Fehler speichern
def log_error(error_message):
    with open("error_log.txt", "a") as f:
        f.write(f"{datetime.datetime.now()} - {error_message}\n")

# Test Route
@app.get("/")
def home():
    return {"message": "Server läuft 🔥"}

# Review Route
@app.post("/review")
async def review(data: dict):
    try:
        rating = data.get("rating")
        comment = data.get("comment")
        business_id = data.get("business_id")

        print("Review:", rating, comment, business_id)

        if rating is None:
            log_error("Rating fehlt!")
            return {"error": "Kein Rating"}

        google_links = {
            1: "https://g.page/r/DEIN_LINK/review"
        }

        if rating >= 4:
            return {
                "redirect": True,
                "url": google_links.get(business_id)
            }
        else:
            return {
                "redirect": False,
                "message": "Danke für dein Feedback 🙏"
            }

    except Exception as e:
        log_error(str(e))
        return {"error": "Server Fehler"}
