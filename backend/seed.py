"""
Script di seed per popolare il database MongoDB con dati iniziali.
Eseguire una sola volta: python seed.py
"""
import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

client = MongoClient(os.getenv("MONGO_URI"))
db = client[os.getenv("MONGO_DB")]

# ─── Pulizia ──────────────────────────────────────────────────────────────────
db["studenti"].drop()
db["voti"].drop()
db["assenze"].drop()

# ─── Studenti ─────────────────────────────────────────────────────────────────
studenti_docs = [
    {"nome": "Mario Rossi",    "username": "mario.rossi"},
    {"nome": "Laura Bianchi",  "username": "laura.bianchi"},
    {"nome": "Luca Verdi",     "username": "luca.verdi"},
    {"nome": "Sofia Esposito", "username": "sofia.esposito"},
    {"nome": "Marco Russo",    "username": "marco.russo"},
]
result = db["studenti"].insert_many(studenti_docs)
ids = result.inserted_ids
print(f"Inseriti {len(ids)} studenti")

# ─── Voti ─────────────────────────────────────────────────────────────────────
voti_docs = [
    {"studente_id": str(ids[0]), "materia": "Matematica", "voto": 8,  "data": "2025-03-01", "note": "Ottimo"},
    {"studente_id": str(ids[0]), "materia": "Italiano",   "voto": 6,  "data": "2025-03-03", "note": ""},
    {"studente_id": str(ids[0]), "materia": "Storia",     "voto": 7,  "data": "2025-03-10", "note": "Buono"},
    {"studente_id": str(ids[1]), "materia": "Scienze",    "voto": 9,  "data": "2025-03-02", "note": "Eccellente"},
    {"studente_id": str(ids[1]), "materia": "Inglese",    "voto": 8,  "data": "2025-03-05", "note": ""},
    {"studente_id": str(ids[2]), "materia": "Inglese",    "voto": 5,  "data": "2025-03-04", "note": "Da rivedere"},
    {"studente_id": str(ids[2]), "materia": "Matematica", "voto": 6,  "data": "2025-03-08", "note": ""},
    {"studente_id": str(ids[3]), "materia": "Storia",     "voto": 7,  "data": "2025-03-05", "note": ""},
    {"studente_id": str(ids[3]), "materia": "Scienze",    "voto": 9,  "data": "2025-03-09", "note": "Molto brava"},
    {"studente_id": str(ids[4]), "materia": "Ed. Fisica", "voto": 10, "data": "2025-03-06", "note": "Perfetto"},
    {"studente_id": str(ids[4]), "materia": "Italiano",   "voto": 7,  "data": "2025-03-11", "note": ""},
]
result = db["voti"].insert_many(voti_docs)
print(f"Inseriti {len(result.inserted_ids)} voti")

# ─── Assenze ──────────────────────────────────────────────────────────────────
assenze_docs = [
    {"studente_id": str(ids[0]), "data": "2025-03-07"},
    {"studente_id": str(ids[1]), "data": "2025-03-08"},
    {"studente_id": str(ids[2]), "data": "2025-03-07"},
    {"studente_id": str(ids[3]), "data": "2025-03-10"},
    {"studente_id": str(ids[4]), "data": "2025-03-03"},
]
result = db["assenze"].insert_many(assenze_docs)
print(f"Inserite {len(result.inserted_ids)} assenze")

print("Seed completato.")
client.close()
