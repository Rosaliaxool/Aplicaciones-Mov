import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

void main() {
  runApp(const MyApp());
}

class Tarea {
  final int id;
  final String titulo;
  final bool completada;

  Tarea({
    required this.id,
    required this.titulo,
    required this.completada,
  });

  factory Tarea.fromJson(Map<String, dynamic> json) {
    return Tarea(
      id: json['id'],
      titulo: json['titulo'],
      completada: json['completada'],
    );
  }
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'Tareas Flutter + Python',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.blue),
        useMaterial3: true,
      ),
      home: const PantallaTareas(),
    );
  }
}

class PantallaTareas extends StatefulWidget {
  const PantallaTareas({super.key});

  @override
  State<PantallaTareas> createState() => _PantallaTareasState();
}

class _PantallaTareasState extends State<PantallaTareas> {
  final TextEditingController _controller = TextEditingController();
  final String baseUrl = 'http://127.0.0.1:5000';
  late Future<List<Tarea>> futureTareas;

  @override
  void initState() {
    super.initState();
    futureTareas = fetchTareas();
  }

  Future<List<Tarea>> fetchTareas() async {
    final response = await http.get(Uri.parse('$baseUrl/tareas'));

    if (response.statusCode == 200) {
      List datos = jsonDecode(response.body);
      return datos.map((e) => Tarea.fromJson(e)).toList();
    } else {
      throw Exception('Error al cargar tareas');
    }
  }

  Future<void> agregarTarea(String titulo) async {
    final response = await http.post(
      Uri.parse('$baseUrl/tareas'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'titulo': titulo}),
    );

    if (response.statusCode == 201) {
      setState(() {
        futureTareas = fetchTareas();
      });
      _controller.clear();
    } else {
      throw Exception('Error al agregar tarea');
    }
  }

  Future<void> cambiarEstado(Tarea tarea) async {
    final response = await http.put(
      Uri.parse('$baseUrl/tareas/${tarea.id}'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'completada': !tarea.completada}),
    );

    if (response.statusCode == 200) {
      setState(() {
        futureTareas = fetchTareas();
      });
    } else {
      throw Exception('Error al actualizar tarea');
    }
  }

  Future<void> eliminarTarea(int id) async {
    final response = await http.delete(Uri.parse('$baseUrl/tareas/$id'));

    if (response.statusCode == 200) {
      setState(() {
        futureTareas = fetchTareas();
      });
    } else {
      throw Exception('Error al eliminar tarea');
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  Widget buildInput() {
    return Row(
      children: [
        Expanded(
          child: TextField(
            controller: _controller,
            decoration: const InputDecoration(
              labelText: 'Nueva tarea',
              border: OutlineInputBorder(),
            ),
          ),
        ),
        const SizedBox(width: 10),
        ElevatedButton(
          onPressed: () {
            if (_controller.text.trim().isNotEmpty) {
              agregarTarea(_controller.text.trim());
            }
          },
          child: const Text('Agregar'),
        ),
      ],
    );
  }

  Widget buildLista(List<Tarea> tareas) {
    return ListView.builder(
      itemCount: tareas.length,
      itemBuilder: (context, index) {
        final tarea = tareas[index];
        return Card(
          child: ListTile(
            leading: Checkbox(
              value: tarea.completada,
              onChanged: (_) => cambiarEstado(tarea),
            ),
            title: Text(
              tarea.titulo,
              style: TextStyle(
                decoration: tarea.completada
                    ? TextDecoration.lineThrough
                    : TextDecoration.none,
              ),
            ),
            trailing: IconButton(
              icon: const Icon(Icons.delete, color: Colors.red),
              onPressed: () => eliminarTarea(tarea.id),
            ),
          ),
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Lista de tareas'),
      ),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            buildInput(),
            const SizedBox(height: 16),
            Expanded(
              child: FutureBuilder<List<Tarea>>(
                future: futureTareas,
                builder: (context, snapshot) {
                  if (snapshot.connectionState == ConnectionState.waiting) {
                    return const Center(child: CircularProgressIndicator());
                  } else if (snapshot.hasError) {
                    return Center(
                      child: Text('Error: ${snapshot.error}'),
                    );
                  } else if (!snapshot.hasData || snapshot.data!.isEmpty) {
                    return const Center(child: Text('No hay tareas'));
                  } else {
                    return buildLista(snapshot.data!);
                  }
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}