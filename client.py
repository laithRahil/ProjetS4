import socketio

# Initialiser le client SocketIO
sio = socketio.Client()

# Variables globales pour stocker l'état du jeu
lettres_disponibles = []
taille_max_lettres = 0

# Se connecter au serveur
@sio.event
def connect():
    print("Connecté au serveur !")
    # Demander le nom du joueur
    nom = input("Entrez votre nom : ")
    sio.emit('NouveauJoueur', nom)

@sio.on('attenteJoueur')
def en_attente(data):
    print(data['message'])
    print(f"Joueurs en attente : {data['joueursEnAttente']}")

@sio.on('Debutjeu')
def debut_jeu(data):
    global taille_max_lettres
    taille_max_lettres = data['tailleLettres']
    print(data['message'])
    print(f"Taille maximum de lettres : {taille_max_lettres}")
    demander_une_lettre()

@sio.on('receptionVoyelle')
def recevoir_voyelle(data):
    global lettres_disponibles
    lettres_disponibles = data['Voyelle']
    print(f"Lettres actuelles (voyelle ajoutée) : {''.join(lettres_disponibles)}")
    if len(lettres_disponibles) < taille_max_lettres:
        demander_une_lettre()

@sio.on('receptionConsonne')
def recevoir_consonne(data):
    global lettres_disponibles
    lettres_disponibles = data['Consonne']
    print(f"Lettres actuelles (consonne ajoutée) : {''.join(lettres_disponibles)}")
    if len(lettres_disponibles) < taille_max_lettres:
        demander_une_lettre()

@sio.on('tailleMaxAtteinte')
def lettres_finales(data):
    global lettres_disponibles
    lettres_disponibles = data['lettresFinales']
    print(f"Les lettres finales sont : {''.join(lettres_disponibles)}")
    print("Vous pouvez maintenant soumettre vos mots !")
    soumettre_mots()

@sio.on('tonTour')
def tour_joueur(data):
    print(data['message'])
    demander_une_lettre()

@sio.on('pasTonTour')
def pas_ton_tour(data):
    print(data['message'])

@sio.on('motInterdit')
def mot_interdit(data):
    print(data['message'])

@sio.on('pasDeSoummision')
def soumission_terminee(data):
    print(data['message'])

@sio.on('messageMax')
def victoire_message(data):
    print(data['message'])

@sio.on('messageCorrect')
def victoire_message_correct(data):
    print(data['message'])

@sio.on('messagePerdant')
def message_perdant(data):
    print(data['message'])

@sio.on('disconnect')
def deconnecte():
    print("Déconnecté du serveur.")

def demander_une_lettre():
    print("\nQue voulez-vous demander ?")
    print("1. Voyelle")
    print("2. Consonne")
    choix = input("Entrez votre choix (1 ou 2) : ")

    if choix == '1':
        sio.emit('demandeDeVoyelle', {})
    elif choix == '2':
        sio.emit('demandeDeConsonnes', {})
    else:
        print("Choix invalide, réessayez.")
        demander_une_lettre()

def soumettre_mots():
    print("Entrez vos mots un par un. Tapez 'STOP' pour terminer.")
    while True:
        mot = input("Votre mot : ")
        if mot.upper() == "STOP":
            print("Soumission terminée.")
            break
        else:
            sio.emit('motDuJoueur', mot)

if __name__ == "__main__":
    serveur_url = input("Entrez l'URL du serveur (par défaut : http://localhost:5000) : ") or "http://localhost:5000"
    try:
        sio.connect(serveur_url)
        sio.wait()
    except Exception as e:
        print(f"Impossible de se connecter au serveur : {e}")
