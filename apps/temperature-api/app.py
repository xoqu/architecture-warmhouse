import random
from datetime import datetime, timezone

from flask import Flask, jsonify, request

app = Flask(__name__)


def resolve_location_and_sensor_id(
    location: str,
    sensor_id: str
) -> tuple[str, str]:
    if not location:
        match sensor_id:
            case '1':
                location = 'Living Room'
            case '2':
                location = 'Bedroom'
            case '3':
                location = 'Kitchen'
            case _:
                location = 'Unknown'

    if not sensor_id:
        match location:
            case 'Living Room':
                sensor_id = '1'
            case 'Bedroom':
                sensor_id = '2'
            case 'Kitchen':
                sensor_id = '3'
            case _:
                sensor_id = '0'

    return location, sensor_id


def build_response(location: str, sensor_id: str) -> dict:
    return {
        'value': round(random.uniform(18.0, 28.0), 1),
        'unit': '°C',
        'timestamp': datetime.now(timezone.utc).isoformat(),
        'location': location,
        'status': 'active',
        'sensor_id': sensor_id,
        'sensor_type': 'temperature',
        'description': f'Temperature reading for {location}',
    }


@app.get('/temperature')
def temperature_query():
    location = request.args.get('location', '')
    sensor_id = (request.args.get('sensorId', '') or
                 request.args.get('sensor_id', ''))
    location, sensor_id = resolve_location_and_sensor_id(location, sensor_id)
    return jsonify(build_response(location, sensor_id))


@app.get('/temperature/<sensor_id>')
def temperature_by_id(sensor_id: str):
    location = request.args.get('location', '')
    location, sensor_id = resolve_location_and_sensor_id(location, sensor_id)
    return jsonify(build_response(location, sensor_id))


@app.get('/health')
def health():
    return jsonify({'status': 'ok'})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8081)
