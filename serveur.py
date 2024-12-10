from flask import Flask, render_template
from flask_socketio import SocketIO, emit
lettre={'A':9,'B':2,'C':2,'D':3,'E':15,'F':2,'G':2,'H':2,'I':8,'J':1,'K':1,'L':5,'M':3,'N':6,'O':6,'P':2,'Q':1,'R':6,'S':6,'T':6,'V':2,'W':1,'X':1,'Y':1,'Z':1}

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app)

@app.route('/')
def index():
    return render_template('index.html')  # Sert un fichier HTML séparé

# Écoute l'événement 'new_message' envoyé par le client
@socketio.on('new_message')
def handleMessage(msg):
    print('Message: ' + msg)
    emit('message', msg, broadcast=True)  # Envoie le message à tous les clients

if __name__ == '__main__':
    socketio.run(app, debug=True)
