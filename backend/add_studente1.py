"""Aggiunge studente1 al db con voti e assenze."""
import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
client = MongoClient(os.getenv("MONGO_URI"))
db = client[os.getenv("MONGO_DB")]

# Inserisci lo studente
result = db["studenti"].insert_one({"nome": "Studente Uno", "username": "studente1"})
sid = str(result.inserted_id)
print(f"Studente inserito: {sid}")

db["voti"].insert_many([
    {"studente_id": sid, "materia": "Matematica", "voto": 7,  "data": "2025-03-01", "note": ""},
    {"studente_id": sid, "materia": "Italiano",   "voto": 8,  "data": "2025-03-03", "note": "Bene"},
    {"studente_id": sid, "materia": "Storia",     "voto": 5,  "data": "2025-03-05", "note": "Da rivedere"},
    {"studente_id": sid, "materia": "Inglese",    "voto": 9,  "data": "2025-03-07", "note": "Ottimo"},
])
print("Voti inseriti: 4")

db["assenze"].insert_many([
    {"studente_id": sid, "data": "2025-03-04"},
    {"studente_id": sid, "data": "2025-03-10"},
])
print("Assenze inserite: 2")

client.close()
print("Fatto.")
