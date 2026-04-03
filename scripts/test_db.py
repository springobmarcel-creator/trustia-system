from app.db.session import engine

try:
    connection = engine.connect()
    print("✅ DB Verbindung erfolgreich!")
    connection.close()

except Exception as e:
    print("❌ Fehler:", e)
