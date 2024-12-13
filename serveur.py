from ast import Index
from dis import disco
from doctest import debug
import socket
from flask import Flask, render_template,request
from flask_socketio import SocketIO, emit
import random
import os
import copy

# Détermine le chemin absolu du répertoire où se trouve le script
dictionnaire_dir = os.path.dirname(os.path.abspath(__file__))

# Construit le chemin absolu du fichier dictionnaire
FichierDictionnaire = os.path.join(dictionnaire_dir, "dictionnaire.txt")

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app)

# Changer à 2 ou plus si vous souhaitez tester avec plusieurs joueurs
MAX_PLAYERS = 1
players_connected_PLM =0
players_connected_OPM =0

ListPlayer_PLM=[]
ListPlayer_OPM=[]

players_sid = {}
players_mots={}

lettres_choisie = []

TAILLE_MAX_LETTRES=random.randint(5,10)

@app.route('/')
def index():
    return render_template('index.html')  # Sert un fichier HTML séparé

@socketio.on('connect')
def handle_connection():
    print("Un joueur s'est connecté")

@socketio.on('NouveauJoueur')
def handle_New_Player(data):
    global ListPlayer_PLM
    global players_connected_PLM
    global TAILLE_MAX_LETTRES
    nom_joueur = data
    sid = request.sid
    
    if sid in players_sid:
        # Le joueur est déjà dans la liste, ne l'ajoutez pas à nouveau
        print(f"Le joueur {nom_joueur} est déjà dans la partie.")
        return

    if players_connected_PLM < MAX_PLAYERS:
        ListPlayer_PLM.append(nom_joueur)
        players_connected_PLM += 1
        players_sid[sid] = nom_joueur
        print(f"Joueur {nom_joueur} a rejoint. Nombre total de joueurs : {players_connected_PLM}")
        emit('attenteJoueur', {'message': 'En attente de joueurs...'}, broadcast=True)
    if players_connected_PLM == MAX_PLAYERS:
            # Rediriger tous les joueurs vers `index.html`
            emit('rediriger', {'url': '/index'}, broadcast=True)
            emit('Debutjeu', {'message': 'La partie commence, demande les lettres que tu veux',"tailleLettres":TAILLE_MAX_LETTRES}, broadcast=True)


@socketio.on('NouveauJoueurOpti')
def handle_New_Player(data):
    global ListPlayer_OPM
    global players_connected_OPM
    nom_joueur = data
    sid = request.sid

    if sid in players_sid:
        # Le joueur est déjà dans la liste, ne l'ajoutez pas à nouveau
        print(f"Le joueur {nom_joueur} est déjà dans la partie.")
        return

    if players_connected_OPM < MAX_PLAYERS:
        ListPlayer_OPM.append(nom_joueur)
        players_connected_OPM += 1
        players_sid[sid] = nom_joueur
        print(f"Joueur {nom_joueur} a rejoint. Nombre total de joueurs : {players_connected_OPM}")
        emit('attenteJoueur', {'message': 'En attente de joueurs...'}, broadcast=True)
    if players_connected_OPM == MAX_PLAYERS:
            # Rediriger tous les joueurs vers `index.html`
            emit('redirigerOpti', {'url': '/index'}, broadcast=True)


@socketio.on('disconnect')
def handle_disconnect():  
    global players_connected_PLM
    global players_connected_OPM
    players_connected_PLM -= 1
    print(f"Un joueur déconnecté, nombre de joueurs est {players_connected_PLM}")


# Écoute l'événement 'new_message' envoyé par le client
@socketio.on('new_message')
def handleMessage(msg):
    print('Message: ' + msg)
    emit('message', msg, broadcast=True)  # Envoie le message à tous les clients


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
# def ListeLettre(nbLettre):
#     listeFinale = []
#     voyelle = ['A', 'E', 'I', 'O', 'U', 'Y']
    
#     while True:
#         lettre = LettreAleatoire()
#         if lettre in voyelle:
#             listeFinale.append(lettre)
#             break
#     while len(listeFinale) < nbLettre:
#         lettre = LettreAleatoire()
#         if lettre:
#             listeFinale.append(lettre)  
#     return listeFinale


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
    # print(type(index))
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
    mots_actuels = l.copy()  # Commence avec les lettres individuelles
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

# def genererMotParChoix():
@socketio.on('demandeDeVoyelle')
def randomVoyelle(sid):
    global lettres_choisie
    voyelles = ['A', 'E', 'I', 'O', 'U', 'Y']
    lettres_choisie.append(random.choice(voyelles))
    emit('receptionVoyelle',{'Voyelle' : lettres_choisie}, broadcast=True)
    # print(lettres_choisie)

@socketio.on('demandeDeConsonnes')
def randomConsonnes(sid):
    global lettres_choisie
    consonnes = ['B', 'C', 'D', 'F', 'G', 'H', 'J', 'K', 'L', 'M', 'N', 'P', 'Q', 'R', 'S', 'T', 'V', 'W', 'X', 'Z']
    lettres_choisie.append(random.choice(consonnes))
    emit("receptionConsonne",{"Consonne":lettres_choisie},broadcast=True)




def plusLongMots(lettres, taille_max):
    print("Recherche des mots les plus longs jusqu'à la taille maximale spécifiée...")
    tous_les_mots = genererMots(lettres, taille_max)
    # if not tous_les_mots:  # Vérifier si tous_les_mots est vide
    #     return []
    max_taille = max(len(mot) for mot in tous_les_mots) if tous_les_mots else 0
    listeMotsPlusLong = [mot for mot in tous_les_mots if len(mot) == max_taille]
    print(f"Mots les plus longs de taille {max_taille}: {listeMotsPlusLong}")
    return listeMotsPlusLong


@socketio.on('ListeDeLettre')
def initialiseLettre(lettres):
    global listPlusLongMot
    listPlusLongMot=plusLongMots(lettres,len(lettres))
    # socketio.emit('ListeDeLettre',listPlusLongMot)
    print(f"Lettres initialisées : {lettres}")
    print(f"Mots les plus longs trouvés : {listPlusLongMot}")

    @socketio.on('motDuJoueur')
    def handle_mot(mot):
        
        sid =request.sid
        
        global players_mots
        global l

        #si le joueur saisi un mot en utilisant une ou plusieurs lettre qui ne sont pas dans celles proposées
        for i in range (len(mot)):
            if mot[i] not in l:
                emit('motInterdit',{'message':'Le mot saisi doit contenir les lettres proposées'}, to=sid)
                return


        tailleMot = len(mot)
        tailleMaxMot=len(listPlusLongMot[0])
        if (not dansDictionnaire(mot)):
            emit('motInterdit',{'message':'mots Introuve'}, to=sid)
            return 
        else:
            if sid not in  players_mots:
                players_mots[sid]=[]
            players_mots[sid].append(mot)
            if len(players_mots) == MAX_PLAYERS and all(players_mots.values()):

                
                mots_tous_joueurs = [mot for mots in players_mots.values() for mot in mots]
                print(mots_tous_joueurs)
                mot_le_plus_long =  max(mots_tous_joueurs, key=len) if mots_tous_joueurs else ""
                print(mot_le_plus_long)
                gagnants=[sid for sid , mots in players_mots.items() if mot_le_plus_long in mots]
                print(gagnants)
                for gagnant in gagnants :
                    mots_du_gagnant = players_mots[gagnant]
                    print(mots_du_gagnant)
                    a_trouve_long_mot = any(mot in listPlusLongMot for mot in mots_du_gagnant)
                    print(a_trouve_long_mot)
                    mot_a_la_bonne_longueur = any(
                        len(mot) == len(listPlusLongMot[0]) and all(mot.count(lettre) <= l.count(lettre) for lettre in set(mot))
                            for mot in mots_du_gagnant
                        )
                    print(mot_a_la_bonne_longueur)
                    if a_trouve_long_mot  :
                        emit('messageMax',{'message':'bravo vous avez trouvez un des mots le plus long '}, to =gagnant)
                    elif mot_a_la_bonne_longueur:
                        emit('messageMax',{'message':'bravo vous avez trouvez un des mots le plus long '}, to =gagnant)
                    else:
                        emit('messageCorrect', {'message':'bravo vous avez gagner sans trouvez le plus long mot  ','pluslongMOT':listPlusLongMot},to=gagnant)
                    if sid not  in gagnants:
                        emit('messagePerdant', {'message':'vous avez perdue '}, to=sid)
                emit('finJeu', {'message': 'La partie est terminée. Merci d\'avoir joué !'}, broadcast=True)
                
            else :
                emit('enAttente', {'message' :'veuillez patienter, les autres joueurs saisissent leurs mots '},to=sid )

if __name__ == '__main__':  
    socketio.run(app, debug=True)


