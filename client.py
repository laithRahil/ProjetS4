import socketio

# Connexion au serveur SocketIO
sio = socketio.Client()

# Fonction pour envoyer un mot
def send_word():
    mot_joueur = input("Entrez votre mot : ")  # Récupère le mot
    sio.emit("motDuJoueur", mot_joueur)  # Envoie le mot au serveur
    print("Mot envoyé au serveur.")

# Gestion de l'événement 'motInterdit'
@sio.on("motInterdit")
def handle_mot_interdit(data):
    print(f"Mot interdit : {data['message']}")

# Gestion de l'événement 'messageMax'
@sio.on("messageMax")
def handle_message_max(data):
    print(f"Message Max : {data['message']}")

# Gestion de l'événement 'messageCorrect'
@sio.on("messageCorrect")
def handle_message_correct(data):
    print(f"Message Correct : {data['message']} - Plus long mot : {data.get('pluslongMOT', '')}")

# Fonction pour envoyer un message
def send_message():
    message = input("Entrez votre message : ")  # Récupère le message
    sio.emit("new_message", message)  # Envoie le message au serveur
    print("Message envoyé au serveur.")

# Gestion de l'événement 'message'
@sio.on("message")
def handle_message(msg):
    print(f"Nouveau message reçu : {msg}")

# Gestion de l'événement 'Debutjeu'
@sio.on("Debutjeu")
def handle_debutjeu(data):
    print(f"Les lettres choisies sont : {data['lettres']}")
    lettres_envoyees = data['lettres']
    print(f"Envoi de la liste de lettres : {lettres_envoyees}")
    sio.emit("ListeDeLettre", lettres_envoyees)

# Gestion de l'événement 'motsPlusLong'
@sio.on("motsPlusLong")
def handle_mots_plus_long(data):
    print(f"Liste des mots les plus longs : {data.get('PlusLongMot', [])}")

# Connexion au serveur
sio.connect("http://127.0.0.1:5000")

# Menu interactif
while True:
    print("\nChoisissez une action :")
    print("1. Envoyer un mot")
    print("2. Envoyer un message")
    choix = input("Votre choix : ")

    if choix == "1":
        send_word()
    elif choix == "2":
        send_message()
    else:
        print("Choix invalide. Veuillez réessayer.")
