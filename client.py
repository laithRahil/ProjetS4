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
def handle_debutjeu(data):
    lettres = data.get('lettres', [])
    # print(f"Les lettres choisies sont : {lettres}")
    if lettres:
        print(f"Vous pouvez former des mots avec les lettres : {', '.join(lettres)}")
        sio.emit("ListeDeLettre", lettres) 
    else:
        print("\nAucune lettre reçue du serveur.")

# Gestion de l'événement 'motInterdit'
@sio.on("motInterdit")
def handle_mot_interdit(data):
    print(f"{data['message']}")
    stop_game()

# Gestion de l'événement 'messageMax'
@sio.on("messageMax")
def handle_message_max(data):
    print(f"{data['message']}")
    stop_game()

# Gestion de l'événement 'messageCorrect'
@sio.on("messageCorrect")
def handle_message_correct(data):
    print(f"{data['message']} - Plus long mot : {data.get('pluslongMOT')}")

# Fonction pour envoyer un mot
def send_word():
    mot = input("Entrez votre mot : ").strip()
    if mot:
        print("\nEnvoi du mot au serveur...")
        sio.emit("motDuJoueur", mot)  # Envoie le mot au serveur
        return mot
    else:
        print("\nVeuillez entrer un mot valide.")

# Déconnexion propre du jeu
def stop_game():
    print("\nFin du jeu. Merci d'avoir joué.")
    sio.disconnect()

fin_de_jeu = False

try:
    sio.connect("http://127.0.0.1:5000")
    
    while not fin_de_jeu:
        sleep(1)
        mot = input("\nEntrez votre mot : ").strip()  # Demande un mot au joueur
        if mot == "quiter":
            fin_de_jeu = True
            stop_game()
        if mot:  # Si le joueur a entré un mot
            print("\nEnvoi du mot au serveur...")
            sio.emit("motDuJoueur", mot)  # Envoie le mot au serveur
        else:
            print("\nAucun mot saisi. Veuillez entrer un mot valide.")

        # Option pour quitter le jeu
        

except Exception as e:
    print(f"Erreur : {e}")
finally:
    print("\nDéconnexion...")
    sio.disconnect()
