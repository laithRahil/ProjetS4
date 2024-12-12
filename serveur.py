from dis import disco
from doctest import debug
from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import random
import os
import itertools

# Détermine le chemin absolu du répertoire où se trouve le script
script_dir = os.path.dirname(os.path.abspath(__file__))

# Construit le chemin absolu du fichier dictionnaire
FichierDictionnaire = os.path.join(script_dir, "dictionnaire.txt")

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app)

# Changer à 2 ou plus si vous souhaitez tester avec plusieurs joueurs
MAX_PLAYERS = 1  
players_connected = 0

@app.route('/')
def index():
    return render_template('index.html')  # Sert un fichier HTML séparé


@socketio.on('connect')
def handle_connection(sid):  
    global players_connected
    players_connected += 1
    print(f"Un nouveau joueur est connecté, nombre de joueurs est {players_connected}")
    
    if players_connected == MAX_PLAYERS:
        # Générer la liste des lettres
        l = ListeLettre(7)
        # Envoyer le message au client avec la bonne syntaxe de formatage
        emit('Debutjeu', {'message': f'La partie commence, voici ta liste des lettres :', 'lettres': l}, broadcast=True)
        print("La partie commence")


@socketio.on('disconnect')
def handle_disconnect(sid):  
    global players_connected
    players_connected -= 1  # Décrémente correctement le nombre de joueurs
    print(f"Un joueur déconnecté, nombre de joueurs est {players_connected}")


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
        if nombreAleatoire < valeurLettre[0]:
            return alphabet[0]
        if nombreAleatoire >= valeurLettre[i] and nombreAleatoire < valeurLettre[i + 1]:
            return alphabet[i]
    if nombreAleatoire == valeurLettre[-1]: # si nombreAleatoire = 101 lettre Z est renvoyer car probabilteLettre vas de 0 a 100
        return alphabet[-1]
    return None  # Retourne None si aucune lettre ne correspond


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
        if lettre is not None:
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


def generer_mots(alphabet, n):
    # Utiliser itertools.product pour créer toutes les combinaisons possibles de longueur n
    # avec répétition des caractères de l'alphabet
    combinaisons = itertools.product(alphabet, repeat=n)
    # Convertir les tuples en mots (strings)
    mots = [''.join(combinaison) for combinaison in combinaisons]
    return mots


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

def plusLongMots(l):
    listeMotsPlusLong=[]
    for  i  in range (1 , len(l)+1):
        list22=[]
        list22=generer_mots(l,i)
        print(f'printdelaliste',l)
        if l:
            listeMotsPlusLong=l
            print(f'printdelaliste2',listeMotsPlusLong)
    print(listPlusLongMot)
    return listeMotsPlusLong






@socketio.on('ListeDeLettre')
def initialiseLettre(lettres):
    global listPlusLongMot
    listPlusLongMot=plusLongMots(lettres,len(lettres))

    print(listPlusLongMot)

@socketio.on('motDuJoueur')
def handel_mot(mot):
    tailleMot = len(mot)
    tailleMaxMot=len(listPlusLongMot[0])
    if (not dansDictionnaire(mot)):
        emit('motInterdit',{'message':'mots Introuve'}, broadcast=True)
    else:
        if (mot in listPlusLongMot and tailleMot == tailleMaxMot):
            emit('messageMax',{'message':'bravo vous avez trouvez le plus long mot'}, broadcast=True)
        else:
            emit('messageCorrect', {'message':'bravoo vous avez trouvez un mot mias pas  le plus long ','pluslongMOT':listPlusLongMot})
            print(f"le plus long mot est {listPlusLongMot}")


if __name__ == '__main__':
    socketio.run(app, debug=True)


