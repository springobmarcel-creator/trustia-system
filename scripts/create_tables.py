from app.db.session import engine
from app.db.models import Base

print("🚀 Erstelle Tabellen...")

Base.metadata.create_all(bind=engine)

print("✅ Tabellen erstellt!")
