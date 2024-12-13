from dis import disco
from doctest import debug
import socket
from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit
import random
import os
import threading

dictionnaire_dir = os.path.dirname(os.path.abspath(__file__))
FichierDictionnaire = os.path.join(dictionnaire_dir, "dictionnaire.txt")

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app)

MAX_PLAYERS = 2
players_connected = 0
ListPlayer = []
players_sid = {}
players_mots = {}
timer_active = False
l = []  # Liste des lettres disponibles
listPlusLongMot = []

def start_timer():
    global timer_active
    timer_active = True
    threading.Timer(40.0, end_game).start()

def end_game():
    global timer_active
    timer_active = False
    mots_tous_joueurs = [mot for mots in players_mots.values() for mot in mots]
    mot_le_plus_long = max(mots_tous_joueurs, key=len) if mots_tous_joueurs else ""
    gagnants = [sid for sid, mots in players_mots.items() if mot_le_plus_long in mots]

    for gagnant in gagnants:
        mots_du_gagnant = players_mots[gagnant]
        a_trouve_long_mot = any(mot in listPlusLongMot for mot in mots_du_gagnant)
        mot_a_la_bonne_longueur = any(
            len(mot) == len(listPlusLongMot[0]) and all(mot.count(lettre) <= l.count(lettre) for lettre in set(mot))
            for mot in mots_du_gagnant
        )
        if a_trouve_long_mot:
            emit('messageMax', {'message': 'Bravo, vous avez trouvé un des mots les plus longs!'}, to=gagnant)
        elif mot_a_la_bonne_longueur:
            emit('messageMax', {'message': 'Bravo, vous avez trouvé un des mots les plus longs!'}, to=gagnant)
        else:
            emit('messageCorrect', {'message': 'Bravo, vous avez gagné sans trouver le plus long mot.', 'pluslongMOT': listPlusLongMot}, to=gagnant)

    for sid in players_sid.keys():
        if sid not in gagnants:
            emit('messagePerdant', {'message': 'Vous avez perdu.'}, to=sid)

    emit('finJeu', {'message': 'La partie est terminée. Merci d\'avoir joué!'}, broadcast=True)
    reset_game()

def reset_game():
    global players_mots, players_sid, players_connected, ListPlayer
    players_mots = {}
    players_sid = {}
    players_connected = 0
    ListPlayer = []

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('connect')
def handle_connection():
    print("Un joueur s'est connecté")

@socketio.on('NouveauJoueur')
def handle_New_Player(data):
    global ListPlayer, players_connected, l

    nom_joueur = data
    sid = request.sid
    if sid in players_sid:
        print(f"Le joueur {nom_joueur} est déjà dans la partie.")
        return

    if players_connected < MAX_PLAYERS:
        ListPlayer.append(nom_joueur)
        players_connected += 1
        players_sid[sid] = nom_joueur
        print(f"Joueur {nom_joueur} a rejoint. Nombre total de joueurs : {players_connected}")
        emit('majListeJoueurs', {'liste': ListPlayer}, broadcast=True)
        emit('attenteJoueur', {'message': 'En attente de joueurs...'}, broadcast=True)

    if players_connected == MAX_PLAYERS:
        emit('rediriger', {'url': '/index'}, broadcast=True)
        l = ListeLettre(7)
        print(l)
        emit('Debutjeu', {'message': 'La partie commence, voici ta liste des lettres :', 'lettres': l}, broadcast=True)
        start_timer()

@socketio.on('disconnect')
def handle_disconnect():
    global players_connected
    players_connected -= 1
    print(f"Un joueur déconnecté, nombre de joueurs est {players_connected}")

@socketio.on('motDuJoueur')
def handle_mot(mot):
    sid = request.sid
    global players_mots, l

    if not timer_active:
        emit('enAttente', {'message': 'Le jeu est terminé. Veuillez patienter.'}, to=sid)
        return

    for i in range(len(mot)):
        if mot[i] not in l:
            emit('motInterdit', {'message': 'Le mot saisi doit contenir les lettres proposées'}, to=sid)
            return

    if not dansDictionnaire(mot):
        emit('motInterdit', {'message': 'Mot introuvable dans le dictionnaire'}, to=sid)
        return

    if sid not in players_mots:
        players_mots[sid] = []

    players_mots[sid].append(mot)
    emit('motEnregistre', {'message': f'Mot "{mot}" enregistré!'}, to=sid)

# Les fonctions auxiliaires restent inchangées (ListeLettre, dansDictionnaire, etc.)
if __name__ == '__main__':
    socketio.run(app, debug=True)
