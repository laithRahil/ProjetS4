from flask import Flask, render_template
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app)

MAX_PLAYERS=1
players_connected=0


@app.route('/')
def index():
    return render_template('index.html')  # Sert un fichier HTML séparé


@socketio.on('connect')
def handel_connection(sid):
    global players_connected
    players_connected+=1
    print(f"un nouveau joueur est connecte, nombre de joueurs est {players_connected}")
    if (players_connected== MAX_PLAYERS):
        emit('Debutjeu', {'message': 'la Partie commence'},brodcast=True)
        print("la partie commence")

        
        
@socketio.on('disconnect')
def handel_disconnect(sid):
    global players_connected
    players_connected+=-1
    print(f"un joueurs deconnect nombre de  joueurs est de {players_connected}")


# Écoute l'événement 'new_message' envoyé par le client
@socketio.on('new_message')
def handleMessage(msg):
    print('Message: ' + msg)
    emit('message', msg, broadcast=True)  # Envoie le message à tous les clients

if __name__ == '__main__':
    socketio.run(app, debug=True)
