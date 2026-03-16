from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

tareas = [
    {"id": 1, "titulo": "Estudiar Flutter", "completada": False},
    {"id": 2, "titulo": "Conectar con Python", "completada": True},
]

contador_id = 3


@app.route('/tareas', methods=['GET'])
def obtener_tareas():
    return jsonify(tareas)


@app.route('/tareas', methods=['POST'])
def agregar_tarea():
    global contador_id
    data = request.get_json()

    if not data or 'titulo' not in data:
        return jsonify({"error": "Falta el campo 'titulo'"}), 400

    nueva_tarea = {
        "id": contador_id,
        "titulo": data['titulo'],
        "completada": False
    }

    tareas.append(nueva_tarea)
    contador_id += 1

    return jsonify(nueva_tarea), 201


@app.route('/tareas/<int:id>', methods=['PUT'])
def actualizar_tarea(id):
    data = request.get_json()

    for tarea in tareas:
        if tarea['id'] == id:
            tarea['completada'] = data.get('completada', tarea['completada'])
            tarea['titulo'] = data.get('titulo', tarea['titulo'])
            return jsonify(tarea)

    return jsonify({"error": "Tarea no encontrada"}), 404


@app.route('/tareas/<int:id>', methods=['DELETE'])
def eliminar_tarea(id):
    global tareas
    tareas = [t for t in tareas if t['id'] != id]
    return jsonify({"mensaje": "Tarea eliminada"})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)