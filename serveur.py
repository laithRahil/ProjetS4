from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app)

# Changer à 2 ou plus si vous souhaitez tester avec plusieurs joueurs
MAX_PLAYERS = 1  
players_connected = 0

@app.route('/')
def index():
    return render_template('index.html')  # Sert un fichier HTML séparé


@socketio.on('connect')
def handle_connection(sid):  # Correction du nom de la fonction
    global players_connected
    players_connected += 1
    print(f"Un nouveau joueur est connecté, nombre de joueurs est {players_connected}")
    
    if players_connected == MAX_PLAYERS:
        # Générer la liste des lettres
        l = ListeLettre(7)
        # Envoyer le message au client avec la bonne syntaxe de formatage
        emit('Debutjeu', {'message': f'La partie commence, voici ta liste des lettres :', 'lettres': l}, broadcast=True)
        print("La partie commence")


@socketio.on('disconnect')
def handle_disconnect(sid):  # Correction du nom de la fonction
    global players_connected
    players_connected -= 1  # Décrémente correctement le nombre de joueurs
    print(f"Un joueur déconnecté, nombre de joueurs est {players_connected}")


# Écoute l'événement 'new_message' envoyé par le client
@socketio.on('new_message')
def handleMessage(msg):
    print('Message: ' + msg)
    emit('message', msg, broadcast=True)  # Envoie le message à tous les clients


<<<<<<< HEAD
# Fonction pour générer une lettre aléatoire en fonction d'un nombre
probabilteLettre = list(range(101))
=======
probabilteLettre = list(range(101)) # 0 a 100
>>>>>>> 0b988f26e30477c8cf94424f4781bf1f8a4d047f
random.shuffle(probabilteLettre)  


def LettreAleatoire():
    nombreAleatoire = random.choice(probabilteLettre)
    valeurLettre = [9, 11, 13, 16, 31, 33, 35, 37, 45, 46, 47, 52, 55, 61, 67, 69, 70, 76, 82, 88, 94, 96, 97, 98, 99, 101]
    alphabet = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']

    # Boucle pour vérifier où le nombre aléatoire se situe dans les intervalles de valeurLettre
    for i in range(len(valeurLettre) - 1):
        if nombreAleatoire >= valeurLettre[i] and nombreAleatoire < valeurLettre[i + 1]:
            return alphabet[i]
<<<<<<< HEAD
    
    # Si le nombreAleatoire correspond à la dernière valeur
    if nombreAleatoire == valeurLettre[-1]:
=======
    if nombreAleatoire == valeurLettre[-1]: # si nombreAleatoire = 101 lettre Z est renvoyer car probabilteLettre vas de 0 a 100
>>>>>>> 0b988f26e30477c8cf94424f4781bf1f8a4d047f
        return alphabet[-1]

    return None  # Retourne None si aucune lettre ne correspond


# Fonction pour générer une liste de lettres aléatoires
def ListeLettre(nbLettre):
    listeFinale = []
    
    while len(listeFinale) < nbLettre:
        lettre = LettreAleatoire()
        if lettre is not None:
            listeFinale.append(lettre)
    return listeFinale


if __name__ == '__main__':
    socketio.run(app, debug=True)
