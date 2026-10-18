import os

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit

from warehouse import WarehouseBuffer
from synchronization import WarehouseSynchronization
from threads import ThreadManager, MAX_PRODUCERS, MAX_CONSUMERS, clamp_rate
from logger import TransactionLogger

# --- Configuration (all overridable with environment variables) ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BUILD_DIR = os.environ.get('FRONTEND_BUILD_DIR', os.path.join(BASE_DIR, 'build'))
CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*')
CAPACITY = int(os.environ.get('WAREHOUSE_CAPACITY', '50'))
PORT = int(os.environ.get('PORT', '5000'))

cors_origins = '*' if CORS_ORIGINS.strip() == '*' else [o.strip() for o in CORS_ORIGINS.split(',') if o.strip()]

# --- Flask Setup ---
# static_folder=None: the React build is served by the explicit routes at the bottom.
app = Flask(__name__, static_folder=None)
CORS(app, resources={r"/api/*": {"origins": cors_origins}})

# --- SocketIO Setup ---
# "threading" mode keeps the producer/consumer threads as real OS threads.
# In production this runs under gunicorn (gthread worker) with simple-websocket.
socketio = SocketIO(app, cors_allowed_origins=cors_origins, async_mode='threading')

# --- Core Initialization ---
warehouse = WarehouseBuffer(capacity=CAPACITY)
sync = WarehouseSynchronization(capacity=CAPACITY)
logger = TransactionLogger(db_path=os.environ.get('DB_PATH', 'logs/transactions.db'))
thread_manager = ThreadManager(warehouse, sync, logger, socketio)

simulation_running = False


def body():
    """JSON body as a dict, tolerant of missing or invalid JSON."""
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def count(value, default):
    """Parse a thread count and keep it within sane limits."""
    try:
        return max(0, int(value))
    except (TypeError, ValueError):
        return default


# ------------------- ROUTES -------------------

@app.route('/healthz', methods=['GET'])
def healthz():
    return jsonify({'status': 'ok'})


@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({
        'warehouse': warehouse.get_stats(),
        'threads': thread_manager.get_status(),
        'simulation_running': simulation_running
    })


@app.route('/api/inventory', methods=['GET'])
def get_inventory():
    return jsonify({
        'items': warehouse.get_inventory_list(),
        'stats': warehouse.get_stats()
    })


@app.route('/api/logs', methods=['GET'])
def get_logs():
    limit = min(max(request.args.get('limit', 100, type=int), 1), 500)
    action_filter = request.args.get('action', None)
    logs = logger.get_logs(limit=limit, action_filter=action_filter)
    return jsonify({'logs': logs})


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    return jsonify(logger.get_statistics())


@app.route('/api/simulation/start', methods=['POST'])
def start_simulation():
    global simulation_running

    if simulation_running:
        return jsonify({'error': 'Simulation already running'}), 400

    data = body()
    num_producers = min(count(data.get('producers', 2), 2), MAX_PRODUCERS)
    num_consumers = min(count(data.get('consumers', 2), 2), MAX_CONSUMERS)
    producer_rate = clamp_rate(data.get('producer_rate', 2), 2)
    consumer_rate = clamp_rate(data.get('consumer_rate', 3), 3)

    for _ in range(num_producers):
        thread_manager.add_producer(rate=producer_rate)

    for _ in range(num_consumers):
        thread_manager.add_consumer(rate=consumer_rate)

    simulation_running = True

    socketio.emit('simulation_started', {
        'producers': num_producers,
        'consumers': num_consumers
    })

    return jsonify({
        'message': 'Simulation started',
        'threads': thread_manager.get_status()
    })


@app.route('/api/simulation/stop', methods=['POST'])
def stop_simulation():
    global simulation_running
    thread_manager.stop_all()
    simulation_running = False
    socketio.emit('simulation_stopped', {})
    return jsonify({'message': 'Simulation stopped'})


@app.route('/api/simulation/pause', methods=['POST'])
def pause_simulation():
    thread_manager.pause_all()
    socketio.emit('simulation_paused', {})
    return jsonify({'message': 'Simulation paused'})


@app.route('/api/simulation/resume', methods=['POST'])
def resume_simulation():
    thread_manager.resume_all()
    socketio.emit('simulation_resumed', {})
    return jsonify({'message': 'Simulation resumed'})


@app.route('/api/threads/add_producer', methods=['POST'])
def add_producer():
    rate = clamp_rate(body().get('rate', 2), 2)
    thread_id = thread_manager.add_producer(rate=rate)
    if thread_id is None:
        return jsonify({'error': f'Maximum of {MAX_PRODUCERS} producers reached'}), 400

    socketio.emit('producer_added', {'thread_id': thread_id})

    return jsonify({
        'message': 'Producer added',
        'thread_id': thread_id,
        'threads': thread_manager.get_status()
    })


@app.route('/api/threads/add_consumer', methods=['POST'])
def add_consumer():
    rate = clamp_rate(body().get('rate', 3), 3)
    thread_id = thread_manager.add_consumer(rate=rate)
    if thread_id is None:
        return jsonify({'error': f'Maximum of {MAX_CONSUMERS} consumers reached'}), 400

    socketio.emit('consumer_added', {'thread_id': thread_id})

    return jsonify({
        'message': 'Consumer added',
        'thread_id': thread_id,
        'threads': thread_manager.get_status()
    })


@app.route('/api/threads/remove_producer', methods=['POST'])
def remove_producer():
    success = thread_manager.remove_producer()
    if success:
        socketio.emit('producer_removed', {})
        return jsonify({
            'message': 'Producer removed',
            'threads': thread_manager.get_status()
        })
    return jsonify({'error': 'No producers to remove'}), 400


@app.route('/api/threads/remove_consumer', methods=['POST'])
def remove_consumer():
    success = thread_manager.remove_consumer()
    if success:
        socketio.emit('consumer_removed', {})
        return jsonify({
            'message': 'Consumer removed',
            'threads': thread_manager.get_status()
        })
    return jsonify({'error': 'No consumers to remove'}), 400


@app.route('/api/threads/set_rate', methods=['POST'])
def set_thread_rate():
    data = body()
    thread_type = data.get('type')

    if thread_type == 'producer':
        rate = clamp_rate(data.get('rate', 2), 2)
        thread_manager.set_producer_rate(rate)
    elif thread_type == 'consumer':
        rate = clamp_rate(data.get('rate', 3), 3)
        thread_manager.set_consumer_rate(rate)
    else:
        return jsonify({'error': 'Invalid thread type'}), 400

    return jsonify({'message': f'{thread_type} rate updated to {rate}'})


@app.route('/api/logs/clear', methods=['POST'])
def clear_logs():
    success = logger.clear_logs()
    if success:
        return jsonify({'message': 'Logs cleared successfully'})
    return jsonify({'error': 'Failed to clear logs'}), 500


# ------------------- SOCKET EVENTS -------------------

@socketio.on('connect')
def handle_connect():
    emit('connected', {'message': 'Connected to warehouse system'})
    emit('status_update', {
        'warehouse': warehouse.get_stats(),
        'threads': thread_manager.get_status()
    })


@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')


# ------------------- FRONTEND (React build) -------------------

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_frontend(path):
    if path.startswith(('api/', 'socket.io')):
        return jsonify({'error': 'Not found'}), 404
    if not os.path.isdir(BUILD_DIR):
        return jsonify({
            'error': 'Frontend build not found. Run "npm run build" first, '
                     'or use the Docker image which builds it for you.'
        }), 404
    requested = os.path.join(BUILD_DIR, path)
    if path and os.path.isfile(requested):
        return send_from_directory(BUILD_DIR, path)
    return send_from_directory(BUILD_DIR, 'index.html')


# ------------------- ENTRY POINT (local development only) -------------------
# In production gunicorn imports `app:app` (see Dockerfile); this block is not used.

if __name__ == '__main__':
    socketio.run(
        app,
        host='0.0.0.0',
        port=PORT,
        debug=os.environ.get('FLASK_DEBUG') == '1',
        allow_unsafe_werkzeug=True,
    )
