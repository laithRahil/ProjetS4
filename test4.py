import socketio
import sys
import time

# Créer une instance de client Socket.IO
sio = socketio.Client()

# Définir ce qui se passe lors de la connexion
@sio.on('connect')
def connect():
    print("✅ Connecté au serveur !")

# Écouter 'attenteJoueur' pour savoir si des joueurs sont encore attendus
@sio.on('attenteJoueur')
def attente_joueur(data):
    print(f"\n{data['message']}")
    print(f"Joueurs en attente : {data['joueursEnAttente']}")

# Écouter 'Debutjeu' pour démarrer la partie
@sio.on("Debutjeu")
def on_debut_jeu(data):
    print(f"\n🎮 {data['message']}")
    taille = data['tailleLettres']
    print(f"Nombre maximum de lettres : {taille}")
    demande_lettre()

# Écouter 'receptionVoyelle'
@sio.on('receptionVoyelle')
def reception_voyelle(data):
    print(f"✅ Voyelle ajoutée : {data['Voyelle']}")
    demande_lettre()

# Écouter 'receptionConsonne'
@sio.on('receptionConsonne')
def reception_consonne(data):
    print(f"✅ Consonne ajoutée : {data['Consonne']}")
    demande_lettre()

# Écouter 'tailleMaxAtteinte' pour la fin de la demande de lettres
@sio.on('tailleMaxAtteinte')
def taille_max_atteinte(data):
    print(f"\n🚨 Taille maximale de lettres atteinte : {data['lettresFinales']}")
    print("Vous pouvez maintenant soumettre un mot.")
    send_word()

# Écouter 'tonTour' pour notifier le joueur de son tour
@sio.on('tonTour')
def ton_tour(data):
    print(f"\n🕒 {data['message']}")
    demande_lettre()

# Écouter 'motInterdit' pour gérer un mot invalide
@sio.on("motInterdit")
def handle_mot_interdit(data):
    print(f"❌ {data['message']}")

# Écouter 'messageCorrect' pour confirmer un mot valide
@sio.on("messageCorrect")
def handle_message_correct(data):
    print(f"✅ {data['message']} - Plus long mot : {data['pluslongMOT']}")
    stop_game()

# Écouter 'messagePerdant'
@sio.on("messagePerdant")
def handle_message_perdant(data):
    print(f"😢 {data['message']}")
    stop_game()

# Définir ce qui se passe lorsqu'un message est reçu
@sio.event
def message(data):
    print(f"🔔 Message reçu du serveur : {data}")

# Fonction pour demander une voyelle ou une consonne
def demande_lettre():
    choix = input("\nVoulez-vous une (V)oyelle ou une (C)onsonne ? ").strip().upper()
    if choix == 'V':
        print("Demande d'une voyelle...")
        sio.emit('demandeDeVoyelle')
    elif choix == 'C':
        print("Demande d'une consonne...")
        sio.emit('demandeDeConsonnes')
    else:
        print("❌ Choix invalide. Veuillez entrer 'V' ou 'C'.")
        demande_lettre()

# Fonction pour envoyer un mot
def send_word():
    mot = input("\n✏️ Entrez votre mot : ").strip()
    if mot:
        print(f"Envoi du mot : {mot}")
        sio.emit("motDuJoueur", mot)
    else:
        print("❌ Mot invalide. Réessayez.")
        send_word()

# Déconnexion propre du jeu
def stop_game():
    print("\n🛑 Fin du jeu. Merci d'avoir joué.")
    sio.disconnect()

# Connexion au serveur Socket.IO
if __name__ == "__main__":
    try:
        print("Connexion au serveur...")
        sio.connect('http://127.0.0.1:5000')  # URL du serveur Flask-SocketIO
        print("🔗 Connexion réussie !")

        # Envoyer le nom du joueur
        nom_joueur = input("\nEntrez votre nom : ").strip()
        if nom_joueur:
            sio.emit('NouveauJoueurOpti', nom_joueur)
        else:
            print("❌ Vous devez entrer un nom valide pour jouer.")
            sys.exit(1)

        # Attendre les événements
        sio.wait()

    except KeyboardInterrupt:
        print("\n🔌 Déconnexion du client...")
    finally:
        sio.disconnect()
