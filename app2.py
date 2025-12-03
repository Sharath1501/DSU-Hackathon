from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import socket

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app)

# Setup UDP socket
server_ip = '0.0.0.0'
server_port = 8080
buffer_size = 1024

try:
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_socket.bind((server_ip, server_port))
    print(f"Listening on {server_ip}:{server_port}")
except Exception as e:
    print(f"Failed to bind socket: {e}")
    exit()

@app.route('/chart')
def index():
    return render_template('index.html')  # Frontend will be here

def receive_data():
    while True:
        try:
            data, addr = server_socket.recvfrom(buffer_size)
            if data:
                data_str = data.decode('utf-8')
                print(f"Received data from {addr}: {data_str}")

                # Parse and broadcast data
                data_values = data_str.split(',')
                socketio.emit('update_chart', {
                    'HeartRate': data_values[0],
                    'SpO2': data_values[1],
                    'SystolicBP': data_values[2],
                    'DiastolicBP': data_values[3],
                    'TemperatureC': data_values[4]
                })
        except Exception as e:
            print(f"Error receiving data: {e}")

@socketio.on('connect')
def handle_connect():
    print('Client connected')

if __name__ == '__main__':
    from threading import Thread
    Thread(target=receive_data, daemon=True).start()
    socketio.run(app, host='0.0.0.0', port=5000)
