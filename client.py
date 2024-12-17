import socketio
from time import sleep

# Créer une instance de client Socket.IO
sio = socketio.Client()

# Connexion au serveur
@sio.event
def connect():
    print("Connecté au serveur")

# Enregistrement du joueur
def register_player():
    nom_joueur = input("\nEntrez votre nom : ").strip()
    if nom_joueur:
        sio.emit('NouveauJoueur', nom_joueur)
        print(f"Enregistrement de {nom_joueur}...")
    else:
        print("Nom invalide. Recommencez.")
        register_player()

# Gestion du début de la partie
@sio.on('Debutjeu')
def on_debut_jeu(data):
    print(data['message'])
    print(f"Nombre maximal de lettres : {data['tailleLettres']}")

# Réception du tour actuel
@sio.on('tonTour')
def handle_tour(data):
    print(data['message'])
    demander_lettre()

# Demander une lettre
def demander_lettre():
    choix_valide = False
    while not choix_valide:
        choix = input("Voulez-vous une voyelle (V) ou une consonne (C) ? ").upper()
        if choix == 'V':
            sio.emit('demandeDeVoyelle', {})
            choix_valide = True
        elif choix == 'C':
            sio.emit('demandeDeConsonnes', {})
            choix_valide = True
        else:
            print("Choix invalide, réessayez.")


# Réception d'une voyelle
@sio.on('receptionVoyelle')
def on_reception_voyelle(data):
    print(f"Voyelles choisies : {data['Voyelle']}")

# Réception d'une consonne
@sio.on('receptionConsonne')
def on_reception_consonne(data):
    print(f"Consonnes choisies : {data['Consonne']}")

# Taille maximale des lettres atteinte
@sio.on('tailleMaxAtteinte')
def on_taille_max(data):
    print(f"Nombre de lettres atteint : {data['lettresFinales']}")
    send_word()

# Soumission du mot par le joueur
def send_word():
    mot = input("\nEntrez votre mot : ").strip()
    if mot:
        sio.emit("motDuJoueur", mot)
    else:
        print("Mot invalide. Réessayez.")
        send_word()

# Mot interdit
@sio.on("motInterdit")
def handle_mot_interdit(data):
    print(data['message'])

# Mot valide
@sio.on("messageCorrect")
def handle_message_correct(data):
    print(f"{data['message']} - Plus long mot : {data['pluslongMOT']}")

# Message pour les perdants
@sio.on("messagePerdant")
def handle_perdant(data):
    print(data['message'])

# Timer commence
@sio.on('timerCommence')
def on_timer_start(data):
    print(data['message'])

# Déconnexion propre
@sio.event
def disconnect():
    print("\nDéconnecté du serveur.")

# Connexion au serveur Socket.IO
if __name__ == '__main__':
    try:
        sio.connect('http://127.0.0.1:5000')  # URL du serveur
        register_player()  # Enregistrer le joueur
        sio.wait()  # Attente d'événements
    except KeyboardInterrupt:
        print("Déconnexion du client...")
    finally:
        sio.disconnect()
