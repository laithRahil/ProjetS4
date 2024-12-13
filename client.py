import io
from time import sleep
from tracemalloc import stop
import socketio


# Connexion au serveur Socket.IO
sio = socketio.Client()

# Gestion de l'événement 'connect'
@sio.on('connect')
def on_connect():
    print("\nConnecté au serveur !")

# Gestion de l'événement 'Debutjeu'
@sio.on("Debutjeu")
def on_debut_jeu(data):
    # lettres = data['lettres']
    # print(lettres)
    print(f"Les lettres choisies sont : {data['lettres']}")
    sio.emit('ListeDeLettre', data)

# Gestion de l'événement 'motInterdit'
@sio.on("motInterdit")
def handle_mot_interdit(data):
    print(f"----{data['message']}")
    print("coucou1")
    stop_game()

# Gestion de l'événement 'messageMax'
@sio.on("messageMax")
def handle_message_max(data):
    print(f"+++++{data['message']}")
    print("coucou2")
    stop_game()

# Gestion de l'événement 'messageCorrect'
@sio.on("messageCorrect")
def handle_message_correct(data):
    print(f"///////{data['message']} - Plus long mot : {data['pluslongMOT']}")
    print("coucou3")
    stop_game() 

# Fonction pour envoyer un mot
def send_word():
    mot = input("\nEntrez votre mot : ").strip()
    if mot:
        print("\nEnvoi du mot au serveur...")
        sio.emit("motDuJoueur", mot)  # Envoie le mot au serveur
        print("\n Mot envoyer.")
    else:
        print("\nVeuillez entrer un mot valide.")

@sio.on('motDuJoueur')
def handle_mot_joueur(data):
    if data and 'message' in data:
        print(f"Réponse du serveur : {data['message']}")
        stop_game()
    else:
        print("Aucune réponse ou données incorrectes reçues du serveur.")
        stop_game()


# Déconnexion propre du jeu
def stop_game():
    print("\nFin du jeu. Merci d'avoir joué.")
    sio.disconnect()    

# fin_de_jeu = False


sio.connect("http://127.0.0.1:5000")
nom_joueur = input("\nEntrez votre nom : ")
sio.emit('NouveauJoueur',nom_joueur)
if nom_joueur:
    send_word()

# try:
    
    
# except Exception as e:
#     print(f"Erreur : {e}")
# finally:
#     print("\nDéconnexion...")
#     sio.disconnect()

