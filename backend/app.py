from flask import Flask, request, jsonify
from flask_cors import CORS
import redis

app = Flask(__name__)
CORS(app) # Permite que el frontend consulte esta API

# Nos conectamos al contenedor de Redis (nota que el host es 'redis', no 'localhost')
r = redis.Redis(host='redis', port=6379, decode_responses=True)

# --- PUNTO 2: AGREGAR LUGARES ---
@app.route('/api/lugares', methods=['POST'])
def agregar_lugar():
    datos = request.json
    # Comando GEOADD: Agrega longitud, latitud y nombre a una categoría
    r.geoadd(f"turismo:{datos['grupo']}", (datos['lon'], datos['lat'], datos['nombre']))
    return jsonify({"mensaje": "Lugar guardado exitosamente"})

# --- PUNTO 3: MOSTRAR LUGARES A 5 KM ---
@app.route('/api/cercanos', methods=['GET'])
def lugares_cercanos():
    grupo = request.args.get('grupo')
    lon = float(request.args.get('lon'))
    lat = float(request.args.get('lat'))
    
    # Comando GEOSEARCH: Busca en un radio de 5km
    lugares = r.geosearch(
        f"turismo:{grupo}", 
        longitude=lon, 
        latitude=lat, 
        radius=5, 
        unit='km'
    )
    return jsonify({"lugares_cercanos": lugares})

# --- PUNTO 4: DISTANCIA EXACTA ---
@app.route('/api/distancia', methods=['GET'])
def calcular_distancia():
    grupo = request.args.get('grupo')
    lugar = request.args.get('lugar')
    lon = float(request.args.get('lon'))
    lat = float(request.args.get('lat'))
    
    # RECETA REDIS: Para medir la distancia entre dos puntos (GEODIST), ambos deben existir en la base.
    # Así que agregamos temporalmente al usuario, medimos, y lo borramos.
    r.geoadd(f"turismo:{grupo}", (lon, lat, "usuario_temp"))
    distancia = r.geodist(f"turismo:{grupo}", "usuario_temp", lugar, unit='km')
    r.zrem(f"turismo:{grupo}", "usuario_temp")
    
    return jsonify({"distancia_km": distancia})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)