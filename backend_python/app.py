# Importamos Flask para crear el servidor web,
# request para recibir datos enviados por el cliente,
# y jsonify para devolver respuestas en formato JSON.
from flask import Flask, request, jsonify

# Importamos CORS para permitir que Flutter pueda comunicarse
# con este backend aunque estén corriendo en puertos distintos.
from flask_cors import CORS

# Creamos la aplicación Flask.
# __name__ ayuda a Flask a saber dónde está este archivo.
app = Flask(__name__)

# Activamos CORS en toda la aplicación.
# Esto evita bloqueos al hacer peticiones desde Flutter o desde Chrome.
CORS(app)

# Creamos una lista inicial de tareas.
# Aquí se almacenan temporalmente en memoria.
# Cada tarea tiene:
# - id: identificador único
# - titulo: nombre de la tarea
# - completada: estado de la tarea
tareas = [
    {"id": 1, "titulo": "Estudiar Flutter", "completada": False},
    {"id": 2, "titulo": "Conectar con Python", "completada": True},
]

# Este contador se usa para asignar un nuevo id
# a cada tarea que se vaya agregando.
contador_id = 3


# Definimos una ruta llamada /tareas que responderá a peticiones GET.
# GET se usa para consultar o leer información.
@app.route('/tareas', methods=['GET'])
def obtener_tareas():
    # Devolvemos la lista completa de tareas en formato JSON.
    return jsonify(tareas)


# Definimos la ruta /tareas para peticiones POST.
# POST se usa para enviar datos y crear nuevos registros.
@app.route('/tareas', methods=['POST'])
def agregar_tarea():
    # Indicamos que usaremos la variable global contador_id
    # para poder modificarla dentro de esta función.
    global contador_id

    # Obtenemos los datos enviados por el cliente en formato JSON.
    data = request.get_json()

    # Validamos que sí se hayan recibido datos
    # y que exista el campo 'titulo'.
    # Si no existe, regresamos un error 400.
    if not data or 'titulo' not in data:
        return jsonify({"error": "Falta el campo 'titulo'"}), 400

    # Creamos un nuevo diccionario con la tarea nueva.
    nueva_tarea = {
        "id": contador_id,              # asignamos el id actual
        "titulo": data['titulo'],       # guardamos el título recibido
        "completada": False             # por defecto inicia como no completada
    }

    # Agregamos la nueva tarea a la lista.
    tareas.append(nueva_tarea)

    # Aumentamos el contador para que la siguiente tarea tenga otro id.
    contador_id += 1

    # Devolvemos la tarea recién creada en formato JSON
    # y el código 201, que significa "creado correctamente".
    return jsonify(nueva_tarea), 201


# Definimos la ruta /tareas/<id> para peticiones PUT.
# PUT se usa para actualizar información existente.
# <int:id> significa que recibiremos un id numérico en la URL.
@app.route('/tareas/<int:id>', methods=['PUT'])
def actualizar_tarea(id):
    # Obtenemos los datos enviados desde el cliente en formato JSON.
    data = request.get_json()

    # Recorremos la lista de tareas para encontrar la tarea con ese id.
    for tarea in tareas:
        if tarea['id'] == id:
            # Actualizamos el valor de "completada" si fue enviado,
            # y si no fue enviado, dejamos el valor actual.
            tarea['completada'] = data.get('completada', tarea['completada'])

            # Actualizamos el título si fue enviado,
            # y si no, dejamos el que ya tenía.
            tarea['titulo'] = data.get('titulo', tarea['titulo'])

            # Regresamos la tarea actualizada en formato JSON.
            return jsonify(tarea)

    # Si no se encontró ninguna tarea con ese id,
    # devolvemos un error 404.
    return jsonify({"error": "Tarea no encontrada"}), 404


# Definimos la ruta /tareas/<id> para peticiones DELETE.
# DELETE se usa para eliminar registros.
@app.route('/tareas/<int:id>', methods=['DELETE'])
def eliminar_tarea(id):
    # Indicamos que modificaremos la variable global tareas.
    global tareas

    # Creamos una nueva lista que contiene todas las tareas
    # excepto la que tenga el id que queremos eliminar.
    tareas = [t for t in tareas if t['id'] != id]

    # Devolvemos un mensaje confirmando la eliminación.
    return jsonify({"mensaje": "Tarea eliminada"})


# Este bloque solo se ejecuta si este archivo se corre directamente.
# Sirve para iniciar el servidor Flask.
if __name__ == '__main__':
    # debug=True permite ver errores más detallados durante desarrollo.
    # host='0.0.0.0' permite que el servidor acepte conexiones desde la red local.
    # port=5000 indica que el servidor correrá en el puerto 5000.
    app.run(debug=True, host='0.0.0.0', port=5000)


#pa ejecutar 
    #cd flutter_app_demo
#flutter run -d chrome