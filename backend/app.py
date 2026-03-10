import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify, g
from flask_cors import CORS
from pymongo import MongoClient
from pymongo.collection import Collection
from bson import ObjectId
from auth import require_auth, require_role, get_roles

load_dotenv()

app = Flask(__name__)
CORS(app)

# ─── MongoDB ──────────────────────────────────────────────────────────────────
_client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
_db     = _client[os.getenv("MONGO_DB", "registro_elettronico")]

studenti_col: Collection = _db["studenti"]
voti_col:     Collection = _db["voti"]
assenze_col:  Collection = _db["assenze"]


def _serialize(doc):
    """Converte ObjectId in stringa per la serializzazione JSON."""
    doc["_id"] = str(doc["_id"])
    return doc


def _studente_nome(studente_id: str) -> str:
    s = studenti_col.find_one({"_id": ObjectId(studente_id)})
    return s["nome"] if s else "Sconosciuto"


def _studente_id_by_username(username: str):
    s = studenti_col.find_one({"username": username})
    return str(s["_id"]) if s else None


# ─── SHOPPING LIST (invariata) ────────────────────────────────────────────────

shopping_list: list = []
counter: int = 1

@app.route("/items", methods=["GET"])
@require_auth
def get_items():
    return jsonify({"items": shopping_list})

@app.route("/items", methods=["POST"])
@require_auth
@require_role("docente")
def add_item():
    global counter
    data = request.get_json()
    item = data.get("item", "").strip()
    if not item:
        return jsonify({"error": "Item non può essere vuoto"}), 400
    nuovo = {"id": counter, "nome": item}
    shopping_list.append(nuovo)
    counter += 1
    return jsonify({"message": "Aggiunto", "items": shopping_list}), 201

@app.route("/items/<int:item_id>", methods=["DELETE"])
@require_auth
@require_role("docente")
def delete_item(item_id):
    for i, item in enumerate(shopping_list):
        if item["id"] == item_id:
            shopping_list.pop(i)
            return '', 204
    return jsonify({"error": "Elemento non trovato"}), 404


# ─── REGISTRO ELETTRONICO ────────────────────────────────────────────────────

# GET /registro/studenti — solo professore
@app.route("/registro/studenti", methods=["GET"])
@require_auth
@require_role("docente")
def get_studenti():
    studenti = [_serialize(s) for s in studenti_col.find()]
    return jsonify({"studenti": studenti})


# GET /registro/materie — tutti gli autenticati
@app.route("/registro/materie", methods=["GET"])
@require_auth
def get_materie():
    materie = ["Matematica", "Italiano", "Storia", "Scienze", "Inglese", "Ed. Fisica"]
    return jsonify({"materie": materie})


# GET /registro/voti — professore vede tutti, studente vede i propri
@app.route("/registro/voti", methods=["GET"])
@require_auth
def get_voti():
    roles = get_roles(g.user)
    if "docente" in roles:
        studente_id = request.args.get("studente_id")
        query = {"studente_id": studente_id} if studente_id else {}
        risultati = list(voti_col.find(query))
    else:
        username = g.user.get("preferred_username", "")
        sid = _studente_id_by_username(username)
        risultati = list(voti_col.find({"studente_id": sid})) if sid else []

    arricchiti = [{**_serialize(v), "studente_nome": _studente_nome(v["studente_id"])} for v in risultati]
    return jsonify({"voti": arricchiti})


# POST /registro/voti — solo professore
@app.route("/registro/voti", methods=["POST"])
@require_auth
@require_role("docente")
def add_voto():
    data       = request.get_json()
    studente_id = data.get("studente_id")
    materia    = data.get("materia", "").strip()
    voto       = data.get("voto")
    data_voto  = data.get("data", "")
    note       = data.get("note", "")

    if not studente_id or not materia or voto is None:
        return jsonify({"error": "Campi obbligatori mancanti"}), 400
    if not (1 <= int(voto) <= 10):
        return jsonify({"error": "Il voto deve essere tra 1 e 10"}), 400

    nuovo = {"studente_id": studente_id, "materia": materia,
             "voto": int(voto), "data": data_voto, "note": note}
    result = voti_col.insert_one(nuovo)
    nuovo["_id"] = str(result.inserted_id)
    return jsonify({**nuovo, "studente_nome": _studente_nome(studente_id)}), 201


# DELETE /registro/voti/<id> — solo professore
@app.route("/registro/voti/<voto_id>", methods=["DELETE"])
@require_auth
@require_role("docente")
def delete_voto(voto_id):
    result = voti_col.delete_one({"_id": ObjectId(voto_id)})
    if result.deleted_count == 0:
        return jsonify({"error": "Voto non trovato"}), 404
    return '', 204


# GET /registro/assenze — professore vede tutti, studente vede le proprie
@app.route("/registro/assenze", methods=["GET"])
@require_auth
def get_assenze():
    roles = get_roles(g.user)
    if "docente" in roles:
        studente_id = request.args.get("studente_id")
        query = {"studente_id": studente_id} if studente_id else {}
        risultati = list(assenze_col.find(query))
    else:
        username = g.user.get("preferred_username", "")
        sid = _studente_id_by_username(username)
        risultati = list(assenze_col.find({"studente_id": sid})) if sid else []

    arricchite = [{**_serialize(a), "studente_nome": _studente_nome(a["studente_id"])} for a in risultati]
    return jsonify({"assenze": arricchite})


# POST /registro/assenze — solo professore, blocca duplicati
@app.route("/registro/assenze", methods=["POST"])
@require_auth
@require_role("docente")
def add_assenza():
    data         = request.get_json()
    studente_id  = data.get("studente_id")
    data_assenza = data.get("data", "")

    if not studente_id or not data_assenza:
        return jsonify({"error": "Campi obbligatori mancanti"}), 400

    if assenze_col.find_one({"studente_id": studente_id, "data": data_assenza}):
        return jsonify({"error": "Assenza già registrata per questo studente in questa data"}), 409

    nuova = {"studente_id": studente_id, "data": data_assenza}
    result = assenze_col.insert_one(nuova)
    nuova["_id"] = str(result.inserted_id)
    return jsonify({**nuova, "studente_nome": _studente_nome(studente_id)}), 201


# DELETE /registro/assenze/<id> — solo professore
@app.route("/registro/assenze/<assenza_id>", methods=["DELETE"])
@require_auth
@require_role("docente")
def delete_assenza(assenza_id):
    result = assenze_col.delete_one({"_id": ObjectId(assenza_id)})
    if result.deleted_count == 0:
        return jsonify({"error": "Assenza non trovata"}), 404
    return '', 204


if __name__ == "__main__":
    app.run(debug=True)
