from dis import disco
from doctest import debug
from flask import Flask, render_template,request
from flask_socketio import SocketIO, emit
import random
import os
from threading import Timer
game_active = False
game_timer = None

# Détermine le chemin absolu du répertoire où se trouve le script
script_dir = os.path.dirname(os.path.abspath(__file__))

# Construit le chemin absolu du fichier dictionnaire
FichierDictionnaire = os.path.join(script_dir, "dictionnaire.txt")

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app)

# Changer à 2 ou plus si vous souhaitez tester avec plusieurs joueurs
MAX_PLAYERS = 2
players_connected =0
ListPlayer=[]
players_sid = {}
players_mots={}


@app.route('/')
def index():
    return render_template('index.html')  # Sert un fichier HTML séparé

@socketio.on('connect')
def handle_connection():
    print("Un joueur s'est connecté")

@socketio.on('NouveauJoueur')
def handle_New_Player(data):
    global ListPlayer, players_connected,l ,game_active
    nom_joueur = data
    sid = request.sid
    print(nom_joueur)
    if sid in players_sid:
        # Le joueur est déjà dans la liste, ne l'ajoutez pas à nouveau
        print(f"Le joueur {nom_joueur} est déjà dans la partie.")
        return

    if players_connected < MAX_PLAYERS:
        ListPlayer.append(nom_joueur)
        players_connected += 1
        players_sid[sid] = nom_joueur
        print(f"Joueur {nom_joueur} a rejoint. Nombre total de joueurs : {players_connected}")
        emit('majListeJoueurs', {'liste': ListPlayer}, broadcast=True)
        emit('attenteJoueur', {'message': 'En attente de joueurs...'}, broadcast=True)
    if players_connected == MAX_PLAYERS and not game_active:
            emit('rediriger', {'url': '/index'}, broadcast=True)
            game_active=True

            def endGame():
                global game_active
                game_active=False
                trouvez_result()
            # Rediriger tous les joueurs vers `index.html`
            game_timer=Timer(20,endGame)
            game_timer.start()
            
            l = ListeLettre(7)
            print(l)
            emit('Debutjeu', {'message': 'La partie commence, voici ta liste des lettres :', 'lettres': l}, broadcast=True)
            



@socketio.on('disconnect')
def handle_disconnect():  
    global players_connected
    players_connected -= 1
    print(f"Un joueur déconnecté, nombre de joueurs est {players_connected}")


# Écoute l'événement 'new_message' envoyé par le client
@socketio.on('new_message')
def handleMessage(msg):
    print('Message: ' + msg)
    emit('message', msg, broadcast=True)  # Envoie le message à tous les clients


socketio.on('motDuJoueur')
def handle_mot(mot):
    
    sid =request.sid
    
    global players_mots
    global l

    #si le joueur saisi un mot en utilisant une ou plusieurs lettre qui ne sont pas dans celles proposées
    for i in range (len(mot)):
        if mot[i] not in l:
            emit('motInterdit',{'message':'Le mot saisi doit contenir les lettres proposées'}, broadcast=True)
            return


    tailleMot = len(mot)
    tailleMaxMot=len(listPlusLongMot[0])
    if (not dansDictionnaire(mot)):
        emit('motInterdit',{'message':'mots Introuve'}, broadcast=True)
        return 
    else:
        if sid not in  players_mots:
            players_mots[sid]=[]
        players_mots[sid].append(mot)
        if len(players_mots) == MAX_PLAYERS :

            def trouvez_result():
                mots_tous_joueurs = [mot for mots in players_mots.values() for mot in mots]
                mot_le_plus_long = max(mots_tous_joueurs, key=len) if mots_tous_joueurs else ""
                gagnants=[sid for sid , mots in players_mots.items() if mot_le_plus_long in mots]
                for gagnant in gagnants :
                    if players_mots[gagnant] in listPlusLongMot  :
                        emit('messageMax',{'message':'bravo vous avez trouvez le plus long mot'}, to =gagnant)
                    else:
                        emit('messageCorrect', {'message':'bravoo vous avez gagner sans trouvez le plus long mot  ','pluslongMOT':listPlusLongMot},to=gagnant)
                    if sid not  in gagnants:
                        emit('messagePerdant', {'message':'vous avez perdue '})
                emit('finJeu', {'message': 'La partie est terminée. Merci d\'avoir joué !'}, broadcast=True)
            
        else :
            emit('enAttente', {'MESSAGE' :'En Attente que les autres jouers passe un mot Merci davoir jouer'} )
probabilteLettre = list(range(101)) # 0 a 100
random.shuffle(probabilteLettre)  


def LettreAleatoire():
    nombreAleatoire = random.choice(probabilteLettre)
    valeurLettre = [9, 11, 13, 16, 31, 33, 35, 37, 45, 46, 47, 52, 55, 61, 67, 69, 70, 76, 82, 88, 94, 96, 97, 98, 99, 101]
    alphabet = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
    # Boucle pour vérifier où le nombre aléatoire se situe dans les intervalles de valeurLettre
    for i in range(len(valeurLettre) - 1):
        if nombreAleatoire <= valeurLettre[0]:
            return alphabet[0]
        if nombreAleatoire >= valeurLettre[i] and nombreAleatoire < valeurLettre[i + 1]:
            return alphabet[i]
    if nombreAleatoire == valeurLettre[-1]: # si nombreAleatoire = 101 lettre Z est renvoyer car probabilteLettre vas de 0 a 100
        return alphabet[-1]

# Fonction pour générer une liste de lettres aléatoires
def ListeLettre(nbLettre):
    listeFinale = []
    voyelle = ['A', 'E', 'I', 'O', 'U', 'Y']
    
    while True:
        lettre = LettreAleatoire()
        if lettre in voyelle:
            listeFinale.append(lettre)
            break
    while len(listeFinale) < nbLettre:
        lettre = LettreAleatoire()
        if lettre:
            listeFinale.append(lettre)  
    return listeFinale


def charger_donnees(fichier):
    liste_donnees = []
    with open(fichier, 'r') as file:
        for line in file:
            liste_donnees.append(line.strip())
    return liste_donnees

dicoListe = charger_donnees(FichierDictionnaire)


def recherche_dichotomique(liste, valeur):
    debut = 0
    fin = len(liste) - 1
    while debut <= fin:
        milieu = (debut + fin) // 2
        if liste[milieu][0] < valeur:
            debut = milieu + 1
        elif liste[milieu][0] > valeur:
            fin = milieu - 1
        else:
            return milieu


def dansDictionnaire(mot):
    index = recherche_dichotomique(dicoListe,mot[0])
    milieu = index
    while index < len(dicoListe) and dicoListe[index][0] == mot[0]:
        if dicoListe[index] == mot:
            return True
        index += 1
    index = milieu - 1
    while index >= 0 and dicoListe[index][0] == mot[0]:
        if dicoListe[index] == mot:
            return True
        index -= 1
    return False




def genererMots(l, taille_max):
    print(f"Génération de mots jusqu'à la taille {taille_max}...")
    mots_actuels = l[:]  # Commence avec les lettres individuelles
    tous_les_mots = list(set(mots_actuels)) # Copie initiale pour stocker tous les mots générés sans doublons
    
    for taille in range(2, taille_max + 1):
        nouveaux_mots = []
        for mot in mots_actuels:
            for lettre in l:
                nouveauMot = mot + lettre
                if dansDictionnaire(nouveauMot):
                    nouveaux_mots.append(nouveauMot)
                    print(f"Mot {nouveauMot} ajouté.")      
        tous_les_mots.extend(nouveaux_mots)  # Ajoute les nouveaux mots à la liste de tous les mots
        mots_actuels = nouveaux_mots  # Met à jour la liste des mots actuels pour la prochaine taille
    return list(set(tous_les_mots))   #renvoi la liste sans doublons

def plusLongMots(lettres, taille_max):
    print("Recherche des mots les plus longs jusqu'à la taille maximale spécifiée...")
    tous_les_mots = genererMots(lettres, taille_max)
    max_taille = max(len(mot) for mot in tous_les_mots) if tous_les_mots else 0
    listeMotsPlusLong = [mot for mot in tous_les_mots if len(mot) == max_taille]
    print(f"Mots les plus longs de taille {max_taille}: {listeMotsPlusLong}")
    return listeMotsPlusLong


@socketio.on('ListeDeLettre')
def initialiseLettre(lettres):
    global listPlusLongMot
    listPlusLongMot=plusLongMots(lettres,len(lettres))

@socketio.on('motDuJoueur')
def handle_mot(mot):
    sid = request.sid  # Identifiant du joueur
    global players_mots, l

    # Vérifier si le mot utilise uniquement les lettres proposées
    if any(letter not in l for letter in mot):
        emit('motInterdit', {'message': 'Le mot saisi doit contenir les lettres proposées'}, to=sid)
        return

    # Vérifier si le mot est dans le dictionnaire
    if not dansDictionnaire(mot):
        emit('motInterdit', {'message': 'Mot introuvable dans le dictionnaire.'}, to=sid)
        return

    # Ajouter le mot au dictionnaire des mots du joueur
    if sid not in players_mots:
        players_mots[sid] = []
    players_mots[sid].append(mot)

    # Vérifier si tous les joueurs ont soumis leurs mots
    if len(players_mots) == MAX_PLAYERS:
        emit('messageAttente', {'message': 'Tous les joueurs ont soumis leurs mots, calcul des résultats...'}, broadcast=True)
        trouvez_result()  # Appeler la fonction pour analyser les résultats
    else:
        emit('enAttente', {'message': 'En attente que les autres joueurs passent un mot.'}, to=sid)


def trouvez_result():
    """
    Traite les résultats en trouvant le mot le plus long soumis par les joueurs
    et annonce les gagnants.
    """
    global players_mots, listPlusLongMot

    mots_tous_joueurs = [mot for mots in players_mots.values() for mot in mots]
    mot_le_plus_long = max(mots_tous_joueurs, key=len) if mots_tous_joueurs else ""
    gagnants = [sid for sid, mots in players_mots.items() if mot_le_plus_long in mots]

    # Envoyer les résultats aux gagnants et perdants
    for gagnant in gagnants:
        emit('messageMax', {'message': 'Bravo, vous avez trouvé le plus long mot!'}, to=gagnant)

    for sid in players_mots.keys():
        if sid not in gagnants:
            emit('messagePerdant', {'message': 'Vous avez perdu. Meilleur mot : ' + mot_le_plus_long}, to=sid)

    # Annoncer la fin du jeu
    emit('finJeu', {'message': 'La partie est terminée. Merci d\'avoir joué!'}, broadcast=True)

    # Réinitialiser le jeu pour une nouvelle partie
    reset_game()


def reset_game():
    """
    Réinitialise les variables pour permettre une nouvelle partie.
    """
    global players_mots, l
    players_mots.clear()
    l = ListeLettre(7)  # Générer une nouvelle liste de lettres

    def reset_game():
        global players_connected, ListPlayer, players_sid, players_mots, game_active, game_timer
        players_connected = 0
        ListPlayer.clear()
        players_sid.clear()
        players_mots.clear()
        game_active = False
        if game_timer:
            game_timer.cancel()

if __name__ == '__main__':
    socketio.run(app, debug=True)


