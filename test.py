from dis import disco
from doctest import debug
import socket
from flask import Flask, render_template,request
from flask_socketio import SocketIO, emit
import random
import os
import copy
import threading
# Détermine le chemin absolu du répertoire où se trouve le script
dictionnaire_dir = os.path.dirname(os.path.abspath(__file__))
# Construit le chemin absolu du fichier dictionnaire
FichierDictionnaire = os.path.join(dictionnaire_dir, "dictionnaire.txt")

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app)

# Variables de jeu
MAX_PLAYERS = 2
players_connected = 0
ListPlayer = []
players_sid = {}
players_mots = {}
listPlusLongMot = []

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('connect')
def handle_connection():
    print("Un joueur s'est connecté")

@socketio.on('NouveauJoueur')
def handle_new_player(data):
    global players_connected
    sid = request.sid
    if sid in players_sid:
        print(f"Le joueur est déjà dans la partie.")
        return

    if players_connected < MAX_PLAYERS:
        ListPlayer.append(data)
        players_sid[sid] = data
        players_mots[sid] = []
        players_connected += 1
        print(f"Joueur {data} a rejoint. Nombre total de joueurs : {players_connected}")
        emit('majListeJoueurs', {'liste': ListPlayer}, broadcast=True)
        emit('attenteJoueur', {'message': 'En attente de joueurs...'}, broadcast=True)

        if players_connected == MAX_PLAYERS:
            emit('rediriger', {'url': '/index'}, broadcast=True)
            start_game()

@socketio.on('disconnect')
def handle_disconnect():
    global players_connected
    sid = request.sid
    if sid in players_sid:
        players_connected -= 1
        print(f"Un joueur déconnecté, nombre de joueurs est {players_connected}")
        ListPlayer.remove(players_sid[sid])
        del players_sid[sid]
        del players_mots[sid]

@socketio.on('motDuJoueur')
def handle_mot(mot):
    sid = request.sid
    if mot in listPlusLongMot and all(char in listPlusLongMot for char in mot):
        players_mots[sid].append(mot)
        print(f"Mot reçu de {players_sid[sid]}: {mot}")

def start_game():
    global listPlusLongMot
    listPlusLongMot = ListeLettre(7)
    print(f"Les lettres sont : {listPlusLongMot}")
    emit('Debutjeu', {'lettres': listPlusLongMot}, broadcast=True)
    threading.Timer(40.0, trouver_plus_long).start()

def trouver_plus_long():
    global players_mots
    mots_tous_joueurs = [mot for mots in players_mots.values() for mot in mots]
    mot_le_plus_long = max(mots_tous_joueurs, key=len) if mots_tous_joueurs else ""
    gagnants = [sid for sid, mots in players_mots.items() if mot_le_plus_long in mots]

    for sid, mots in players_mots.items():
        emit('resultatJoueur', {'mots': mots, 'estGagnant': (sid in gagnants)}, to=sid)

    emit('finJeu', {'message': 'La partie est terminée. Merci d\'avoir joué !'}, broadcast=True)

def ListeLettre(nbLettre):
    probabilteLettre = list(range(101))
    random.shuffle(probabilteLettre)
    lettres = []
    while len(lettres) < nbLettre:
        nombreAleatoire = random.choice(probabilteLettre)
        valeurLettre = [9, 11, 13, 16, 31, 33, 35, 37, 45, 46, 47, 52, 55, 61, 67, 69, 70, 76, 82, 88, 94, 96, 97, 98, 99, 101]
        alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        for i, val in enumerate(valeurLettre):
            if nombreAleatoire < val:
                lettres.append(alphabet[i])
                break
    return lettres

if __name__ == '__main__':
    socketio.run(app, debug=True)
