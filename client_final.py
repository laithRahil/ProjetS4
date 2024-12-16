import socketio
import threading


# Création du client Socket.IO
sio = socketio.Client()

# Variables globales
nom_joueur = None

# Connexion au serveur
@sio.event
def connect():
    print("\nConnecté au serveur !")
    global nom_joueur
    nom_joueur = input("Entrez votre nom : ")
    sio.emit("NouveauJoueur", nom_joueur)

@sio.on('attenteJoueur')
def attente_joueur(data):
    print(data['message'])
    print(f"Joueurs connectés : {data['joueursEnAttente']}")

@sio.on('rediriger')
def rediriger(data):
    print("La partie commence ! Préparez-vous.")

@sio.on('Debutjeu')
def debut_jeu(data):
    MaxLettres=data['tailleLettres']
    print(f'test max',MaxLettres)
    print(data['message'])
    print(f"Vous avez droit à {data['tailleLettres']} lettres maximum.")
    demander_lettre()

@sio.on('receptionVoyelle')
def reception_voyelle(data):
    print(f"Les voyelles sélectionnées sont : {data['Voyelle']}")
    demander_lettre()

@sio.on('receptionConsonne')
def reception_consonne(data):
    print(f"Les consonnes sélectionnées sont : {data['Consonne']}")
    demander_lettre()

@sio.on('tonTour')
def ton_tour(data):
    print(data['message'])
    demander_lettre()

@sio.on('pasTonTour')
def pas_ton_tour(data):
    print(data['message'])

lettresFinales=[]
@sio.on('tailleMaxAtteinte')
def taille_max_atteinte(data):
    global lettresFinales
    lettresFinales = data['lettresFinales'].copy()
    print(f"Lettres finales : {data['lettresFinales']}. La partie commence, proposez votre mot !")
    proposer_mot()



# Fonctions auxiliaires pour demander une lettre et soumettre un mot
def demander_lettre():
    choix = input("Voulez-vous une voyelle (V) ou une consonne (C) ? : ")
    if choix == 'V':
        sio.emit("demandeDeVoyelle", "le_client_demande_une_voyelle")
    elif choix == 'C':
        sio.emit("demandeDeConsonnes", "le_client_demande_une_consonne")
    else:
        print("Choix invalide. Essayez encore.")
        demander_lettre()
    

def proposer_mot():
    mot = input("Entrez votre mot : ")
    sio.emit("motDuJoueur", str(mot))


@sio.on('motInterdit')
def mot_interdit(data):
    print(data['message'])
    proposer_mot()

@sio.on('messageMax')
def message_max(data):
    print(data['message'])

@sio.on('messageCorrect')
def message_correct(data):
    print(data['message'])

@sio.on('messagePerdant')
def message_perdant(data):
    print(data['message'])

@sio.event
def disconnect():
    print("Déconnecté du serveur.")

# Connexion au serveur (modifiez l'URL si nécessaire)
if __name__ == "__main__":
    try:
        sio.connect('http://127.0.0.1:5000')
        sio.wait()
    except socketio.exceptions.ConnectionError:
        print("Erreur de connexion au serveur. Assurez-vous qu'il est en cours d'exécution.")
