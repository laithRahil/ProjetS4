from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import random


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
        l=ListeLettre(7)
        emit('Debutjeu', {'message':f'la partie commence  ton liste des lettre est {l}','lettres':l},broadcast=True)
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

probabilteLettre = list(range(101)) # 0 a 100
random.shuffle(probabilteLettre)  


def LettreAleatoire():
    nombreAleatoire = random.choice(probabilteLettre)  
    valeurLettre = [9, 11, 13, 16, 31, 33, 35, 37, 45, 46, 47, 52, 55, 61, 67, 69, 70, 76, 82, 88, 94, 96, 97, 98, 99, 101]
    alphabet = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
    
    if nombreAleatoire < valeurLettre[0]:
        return alphabet[0]
    for i in range(len(valeurLettre) - 1):
        if nombreAleatoire >= valeurLettre[i] and nombreAleatoire <= valeurLettre[i + 1]:
            return alphabet[i]
    if nombreAleatoire == valeurLettre[-1]: # si nombreAleatoire = 101 lettre Z est renvoyer car probabilteLettre vas de 0 a 100
        return alphabet[-1]


def ListeLettre(nbLettre):
    listeFinale = []
    
    while len(listeFinale) < nbLettre:
        lettre = LettreAleatoire()
        if lettre is not None:  
            listeFinale.append(lettre)
    return listeFinale



FichierDictionnaire = "projetproggroupe35/dictionnaire.txt" 

