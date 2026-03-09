from flask import Flask, request, jsonify, g
from flask_cors import CORS
from auth import require_auth, require_role, get_roles

app = Flask(__name__)
CORS(app)

#lista condivisa tra tutti gli utenti
#niente db per ora (ve lo lascio come esercizio)
#se l'avete già fatto vedete voi come fare
shopping_list: list = []
counter: int = 1

@app.route("/items", methods=["GET"])
@require_auth
def get_items():
    #tutti gli utenti autenticati possono vedere la lista
    return jsonify({"items": shopping_list})

@app.route("/items", methods=["POST"])
@require_auth
@require_role("user_plus")  #solo user_plus può aggiungere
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
@require_role("user_plus")  #solo user_plus può eliminare
def delete_item(item_id):
    for i, item in enumerate(shopping_list):
        if item["id"] == item_id:
            shopping_list.pop(i)
            return '', 204

    return jsonify({"error": "Elemento non trovato"}), 404

# ─── REGISTRO ELETTRONICO ────────────────────────────────────────────────────

# Dati in-memory pre-popolati
studenti = [
    {"id": 1, "nome": "Mario Rossi",    "username": "mario.rossi"},
    {"id": 2, "nome": "Laura Bianchi",  "username": "laura.bianchi"},
    {"id": 3, "nome": "Luca Verdi",     "username": "luca.verdi"},
    {"id": 4, "nome": "Sofia Esposito", "username": "sofia.esposito"},
    {"id": 5, "nome": "Marco Russo",    "username": "marco.russo"},
]

materie = ["Matematica", "Italiano", "Storia", "Scienze", "Inglese", "Ed. Fisica"]

voti = [
    {"id": 1, "studente_id": 1, "materia": "Matematica", "voto": 8, "data": "2025-03-01", "note": "Ottimo"},
    {"id": 2, "studente_id": 1, "materia": "Italiano",   "voto": 6, "data": "2025-03-03", "note": ""},
    {"id": 3, "studente_id": 2, "materia": "Scienze",    "voto": 9, "data": "2025-03-02", "note": "Eccellente"},
    {"id": 4, "studente_id": 3, "materia": "Inglese",    "voto": 5, "data": "2025-03-04", "note": "Da rivedere"},
    {"id": 5, "studente_id": 4, "materia": "Storia",     "voto": 7, "data": "2025-03-05", "note": ""},
    {"id": 6, "studente_id": 5, "materia": "Ed. Fisica", "voto": 10,"data": "2025-03-06", "note": "Perfetto"},
]

assenze = [
    {"id": 1, "studente_id": 1, "data": "2025-03-07"},
    {"id": 2, "studente_id": 2, "data": "2025-03-08"},
    {"id": 3, "studente_id": 3, "data": "2025-03-07"},
]

voti_counter    = 7
assenze_counter = 4

def _studente_nome(studente_id):
    for s in studenti:
        if s["id"] == studente_id:
            return s["nome"]
    return "Sconosciuto"

def _studente_id_by_username(username):
    for s in studenti:
        if s["username"] == username:
            return s["id"]
    return None


# GET /registro/studenti — solo professore
@app.route("/registro/studenti", methods=["GET"])
@require_auth
@require_role("user_plus")
def get_studenti():
    return jsonify({"studenti": studenti})


# GET /registro/materie — tutti gli autenticati
@app.route("/registro/materie", methods=["GET"])
@require_auth
def get_materie():
    return jsonify({"materie": materie})


# GET /registro/voti — professore vede tutti (filtro ?studente_id=N), studente vede i propri
@app.route("/registro/voti", methods=["GET"])
@require_auth
def get_voti():
    roles = get_roles(g.user)
    if "user_plus" in roles:
        studente_id = request.args.get("studente_id", type=int)
        risultati = [v for v in voti if v["studente_id"] == studente_id] if studente_id else voti[:]
    else:
        username = g.user.get("preferred_username", "")
        sid = _studente_id_by_username(username)
        risultati = [v for v in voti if v["studente_id"] == sid] if sid is not None else []

    arricchiti = [{**v, "studente_nome": _studente_nome(v["studente_id"])} for v in risultati]
    return jsonify({"voti": arricchiti})


# POST /registro/voti — solo professore
@app.route("/registro/voti", methods=["POST"])
@require_auth
@require_role("user_plus")
def add_voto():
    global voti_counter
    data = request.get_json()
    studente_id = data.get("studente_id")
    materia     = data.get("materia", "").strip()
    voto        = data.get("voto")
    data_voto   = data.get("data", "")
    note        = data.get("note", "")

    if not studente_id or not materia or voto is None:
        return jsonify({"error": "Campi obbligatori mancanti"}), 400
    if not (1 <= int(voto) <= 10):
        return jsonify({"error": "Il voto deve essere tra 1 e 10"}), 400

    nuovo = {"id": voti_counter, "studente_id": studente_id,
             "materia": materia, "voto": int(voto), "data": data_voto, "note": note}
    voti.append(nuovo)
    voti_counter += 1
    return jsonify({**nuovo, "studente_nome": _studente_nome(studente_id)}), 201


# DELETE /registro/voti/<id> — solo professore
@app.route("/registro/voti/<int:voto_id>", methods=["DELETE"])
@require_auth
@require_role("user_plus")
def delete_voto(voto_id):
    for i, v in enumerate(voti):
        if v["id"] == voto_id:
            voti.pop(i)
            return '', 204
    return jsonify({"error": "Voto non trovato"}), 404


# GET /registro/assenze — stessa logica di /voti
@app.route("/registro/assenze", methods=["GET"])
@require_auth
def get_assenze():
    roles = get_roles(g.user)
    if "user_plus" in roles:
        studente_id = request.args.get("studente_id", type=int)
        risultati = [a for a in assenze if a["studente_id"] == studente_id] if studente_id else assenze[:]
    else:
        username = g.user.get("preferred_username", "")
        sid = _studente_id_by_username(username)
        risultati = [a for a in assenze if a["studente_id"] == sid] if sid is not None else []

    arricchite = [{**a, "studente_nome": _studente_nome(a["studente_id"])} for a in risultati]
    return jsonify({"assenze": arricchite})


# POST /registro/assenze — solo professore, blocca duplicati
@app.route("/registro/assenze", methods=["POST"])
@require_auth
@require_role("user_plus")
def add_assenza():
    global assenze_counter
    data = request.get_json()
    studente_id = data.get("studente_id")
    data_assenza = data.get("data", "")

    if not studente_id or not data_assenza:
        return jsonify({"error": "Campi obbligatori mancanti"}), 400

    # blocca duplicati
    for a in assenze:
        if a["studente_id"] == studente_id and a["data"] == data_assenza:
            return jsonify({"error": "Assenza già registrata per questo studente in questa data"}), 409

    nuova = {"id": assenze_counter, "studente_id": studente_id, "data": data_assenza}
    assenze.append(nuova)
    assenze_counter += 1
    return jsonify({**nuova, "studente_nome": _studente_nome(studente_id)}), 201


# DELETE /registro/assenze/<id> — solo professore
@app.route("/registro/assenze/<int:assenza_id>", methods=["DELETE"])
@require_auth
@require_role("user_plus")
def delete_assenza(assenza_id):
    for i, a in enumerate(assenze):
        if a["id"] == assenza_id:
            assenze.pop(i)
            return '', 204
    return jsonify({"error": "Assenza non trovata"}), 404


if __name__ == "__main__":
    app.run(debug=True)
