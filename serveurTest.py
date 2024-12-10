from flask import Flask, render_template_string
from flask_socketio import SocketIO, send

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app)

@app.route('/')
def index():
    return render_template_string('''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Chat</title>
        </head>
        <body>
            <input type="text" id="messageInput">
            <button onclick="sendMessage()">Send</button>
            <ul id="messages"></ul>
            <script src="https://cdnjs.cloudflare.com/ajax/libs/socket.io/4.0.0/socket.io.js"></script>
            <script type="text/javascript">
                var socket = io();
                function sendMessage() {
                    var message = document.getElementById('messageInput').value;
                    socket.send(message);
                    document.getElementById('messageInput').value = '';
                }
                socket.on('message', function(msg) {
                    var item = document.createElement('li');
                    item.textContent = msg;
                    document.getElementById('messages').appendChild(item);
                });
            </script>
        </body>
        </html>
    ''')

@socketio.on('message')
def handleMessage(msg):
    print('Message: ' + msg)
    send(msg, broadcast=True)

if __name__ == '__main__':
    socketio.run(app, debug=True)
