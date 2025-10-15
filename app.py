from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit

# Import your custom modules
from warehouse import WarehouseBuffer
from synchronization import WarehouseSynchronization
from threads import ThreadManager
from logger import TransactionLogger

# --- Flask Setup ---
app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# --- SocketIO Setup ---
# Use "threading" mode for full compatibility with Python 3.12 and Windows.
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# --- Core Initialization ---
CAPACITY = 50
warehouse = WarehouseBuffer(capacity=CAPACITY)
sync = WarehouseSynchronization(capacity=CAPACITY)
logger = TransactionLogger()
thread_manager = ThreadManager(warehouse, sync, logger, socketio)

simulation_running = False

# ------------------- ROUTES -------------------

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
    limit = request.args.get('limit', 100, type=int)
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

    data = request.json or {}
    num_producers = data.get('producers', 2)
    num_consumers = data.get('consumers', 2)
    producer_rate = data.get('producer_rate', 2)
    consumer_rate = data.get('consumer_rate', 3)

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
    data = request.json or {}
    rate = data.get('rate', 2)
    thread_id = thread_manager.add_producer(rate=rate)

    socketio.emit('producer_added', {'thread_id': thread_id})

    return jsonify({
        'message': 'Producer added',
        'thread_id': thread_id,
        'threads': thread_manager.get_status()
    })


@app.route('/api/threads/add_consumer', methods=['POST'])
def add_consumer():
    data = request.json or {}
    rate = data.get('rate', 3)
    thread_id = thread_manager.add_consumer(rate=rate)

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
    data = request.json
    thread_type = data.get('type')
    rate = data.get('rate', 2)

    if thread_type == 'producer':
        thread_manager.set_producer_rate(rate)
    elif thread_type == 'consumer':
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


# ------------------- ENTRY POINT -------------------

if __name__ == '__main__':
    # Run the Flask-SocketIO app safely
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
