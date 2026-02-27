from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
from core.wifi_scanner import WifiScanner
from core.network_scanner import NetworkScanner
from core.deauth import DeauthAttack
from core.evil_twin import EvilTwin
from core.mitm import MitM
from core.vuln_scan import VulnScanner
import threading
import time

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app, async_mode='eventlet', cors_allowed_origins='*')

# Initialize Modules
wifi_scanner = WifiScanner()
network_scanner = NetworkScanner()
deauth_module = DeauthAttack()
evil_twin_module = EvilTwin()
mitm_module = MitM()
# vuln_scanner will be instantiated per request or used statically if possible,
# but Nmap objects can be heavy. Let's keep it global for now.
vuln_scanner = VulnScanner()

# --- Routes ---
@app.route('/')
def index():
    return render_template('index.html')

# --- SocketIO Events: WiFi Scanning ---
@socketio.on('start_wifi_scan')
def handle_wifi_scan(data):
    interface = data.get('interface', 'wlan0mon')
    wifi_scanner.interface = interface
    wifi_scanner.start_scan()
    emit('status_update', {'message': 'WiFi Scan Started'})

    def background_thread():
        while wifi_scanner.scanning:
            time.sleep(2)
            results = wifi_scanner.get_results()
            socketio.emit('wifi_scan_results', results)

    socketio.start_background_task(target=background_thread)

@socketio.on('stop_wifi_scan')
def handle_stop_wifi_scan():
    wifi_scanner.stop_scan()
    emit('status_update', {'message': 'WiFi Scan Stopped'})

# --- SocketIO Events: Network Scanning ---
@socketio.on('start_network_scan')
def handle_network_scan(data):
    target_range = data.get('target', '192.168.1.0/24')
    network_scanner.target_range = target_range
    emit('status_update', {'message': f'Scanning Network {target_range}...'})

    def background_scan():
        results = network_scanner.scan()
        socketio.emit('network_scan_results', results)
        emit('status_update', {'message': 'Network Scan Complete'})

    socketio.start_background_task(target=background_scan)

# --- SocketIO Events: Deauth ---
@socketio.on('start_deauth')
def handle_deauth(data):
    target_mac = data.get('target_mac')
    gateway_mac = data.get('gateway_mac')
    interface = data.get('interface', 'wlan0mon')

    if not target_mac or not gateway_mac:
        emit('error', {'message': 'Missing MAC addresses'})
        return

    deauth_module.interface = interface
    deauth_module.start_attack(target_mac, gateway_mac)
    emit('status_update', {'message': f'Deauth Attack Started on {target_mac} via {interface}'})

@socketio.on('stop_deauth')
def handle_stop_deauth():
    deauth_module.stop_attack()
    emit('status_update', {'message': 'Deauth Attack Stopped'})

# --- SocketIO Events: Evil Twin ---
@socketio.on('start_evil_twin')
def handle_evil_twin(data):
    ssid = data.get('ssid')
    channel = int(data.get('channel', 6))
    interface = data.get('interface', 'wlan0mon')

    evil_twin_module.interface = interface
    success, msg = evil_twin_module.start_evil_twin(ssid, channel)
    if success:
        emit('status_update', {'message': f'Evil Twin "{ssid}" Started via {interface}'})
    else:
        emit('error', {'message': f'Failed to start Evil Twin: {msg}'})

@socketio.on('stop_evil_twin')
def handle_stop_evil_twin():
    evil_twin_module.stop_evil_twin()
    emit('status_update', {'message': 'Evil Twin Stopped'})

# --- SocketIO Events: MitM ---
@socketio.on('start_mitm')
def handle_mitm(data):
    target_ip = data.get('target_ip')
    gateway_ip = data.get('gateway_ip')
    target_mac = data.get('target_mac')
    gateway_mac = data.get('gateway_mac')
    interface = data.get('interface', 'eth0')

    if not all([target_ip, gateway_ip, target_mac, gateway_mac]):
        emit('error', {'message': 'Missing MitM Parameters'})
        return

    mitm_module.interface = interface
    mitm_module.start_attack(target_ip, gateway_ip, target_mac, gateway_mac)
    emit('status_update', {'message': f'MitM Attack Started on {target_ip} via {interface}'})

    def background_log():
        while mitm_module.running:
            time.sleep(2)
            logs = mitm_module.get_logs()
            socketio.emit('mitm_logs', logs)

    socketio.start_background_task(target=background_log)

@socketio.on('stop_mitm')
def handle_stop_mitm():
    mitm_module.stop_attack()
    emit('status_update', {'message': 'MitM Attack Stopped'})

# --- SocketIO Events: Vuln Scan ---
@socketio.on('start_vuln_scan')
def handle_vuln_scan(data):
    target_ip = data.get('target_ip')
    emit('status_update', {'message': f'Scanning Vulnerabilities on {target_ip}...'})

    def background_scan():
        results = vuln_scanner.scan_vulns(target_ip)
        socketio.emit('vuln_scan_results', results)
        emit('status_update', {'message': 'Vulnerability Scan Complete'})

    socketio.start_background_task(target=background_scan)

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
