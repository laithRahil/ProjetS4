import socketio
import io
from time import sleep
from tracemalloc import stop



# Créer une instance de client Socket.IO
sio = socketio.Client()

# Définir ce qui se passe lors de la connexion
@sio.on('connect')
def connect():
    print("Connecté au serveur")

@sio.on("Debutjeu")
def on_debut_jeu(data):
    # lettres = data['lettres']
    # print(lettres)
    print(f"Les lettres choisies sont : {data['lettres']}")
    sio.emit('ListeDeLettre', data)

# Fonction pour envoyer un mot
def send_word():
    mot = input("\nEntrez votre mot : ").strip()
    if mot:
        print("\nEnvoi du mot au serveur..."+mot)
        sio.emit("motDuJoueur", mot)  # Envoie le mot au serveur
        print("\n Mot envoyer.")
    else:
        print("\nVeuillez entrer un mot valide.")

# Gestion de l'événement 'motInterdit'
@sio.on("motInterdit")
def handle_mot_interdit(data):
    print(f"{data['message']}")
    
    stop_game()

# Gestion de l'événement 'messageCorrect'
@sio.on("messageCorrect")
def handle_message_correct(data):
    print(f"{data['message']} - Plus long mot : {data['pluslongMOT']}")
    
    stop_game() 


# Définir ce qui se passe lorsqu'un message est reçu
@sio.event
def message(data):
    print(f"Message reçu du serveur: {data}")

# Déconnexion propre du jeu
def stop_game():
    print("\nFin du jeu. Merci d'avoir joué.")
    sio.disconnect()    
# Connexion au serveur Socket.IO
sio.connect('http://127.0.0.1:5000')  # L'URL du serveur Socket.IO

# Attendre la réception de messages
try:
    nom_joueur = input("\nEntrez votre nom : ")
    sio.emit('NouveauJoueur',nom_joueur)
    if(nom_joueur):
        send_word()

    # Boucle d'attente pour écouter les événements en continu
    sio.wait()

except KeyboardInterrupt:
    print("Déconnexion du client...")

finally:
    # Déconnexion propre
    sio.disconnect()
