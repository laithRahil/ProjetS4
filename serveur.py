from ast import Index
from dis import disco
from doctest import debug
import socket
from flask import Flask, render_template,request
from flask_socketio import SocketIO, emit
import random
import os
import copy
import threading
from threading import Thread
import time 
from threading import Timer
import sys
from Joueur import Joueur
from Tableau import Tableau
from Partie import Partie
from bs4 import BeautifulSoup
import requests
from CompteEstBon import CompteEstBon
from JoueurCEB import JoueurCEB 
#from BananaSolver.BananaSolver import GrilleDeMots, resoudre_grille



# Détermine le chemin absolu du répertoire où se trouve le script
dictionnaire_dir = os.path.dirname(os.path.abspath(__file__))

# Construit le chemin absolu du fichier dictionnaire
FichierDictionnaire = os.path.join(dictionnaire_dir, "dictionnaire.txt")

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app)

# Changer à 2 ou plus si vous souhaitez tester avec plusieurs joueurs
MAX_PLAYERS = 0
if len(sys.argv) !=2:
    print('Usage: python <filename> <nb_joueurs>')
    sys.exit(1)
else:
    try:
        MAX_PLAYERS=int(sys.argv[1])
        print(f"le nombre maximum de  joueurs est {MAX_PLAYERS}")
    except ValueError:
        print("le nombre de jouers doit etre un entier")
        exit(1)
players_connected_PLM =0
players_connected_OPM =0
players_connected_CB =0
players_connected_CEB = 0
players_connected_BC = 0

ListPlayer_PLM=[]
ListPlayer_OPM={}
ListPlayer_BANANE = []
ListPlayer_CEB = [] 
ListPlayer_CEB_REJOUER={}
ListPlayer_CHRONOB ={}
ListPlayer_CHRONOB_REJOUER={}
ListPlayer_BC_REJOUER={}
ListPlayer_BC = {}


players_sid = {}
players_mots={}

lettres_choisie = []

tour_Actuel = 0
tour_De_Role = []

timer_global = None  # Référence au timer global
timer_en_cours = False

TAILLE_MAX_LETTRES = random.randint(5,10)

REGIMEChrono = []
REGIMESolitaire =[]
REGIMECafe = []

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
    global tour_De_Role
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
        tour_De_Role.append(sid)
        print(f"Joueur {nom_joueur} a rejoint. Nombre total de joueurs : {players_connected_PLM}")
        emit('attenteJoueur', {'message': 'En attente de joueurs...','joueursEnAttente':ListPlayer_PLM}, to=sid)
    if players_connected_PLM == MAX_PLAYERS:
            
            # Rediriger tous les joueurs vers `index.html`
            emit('rediriger', {'url': '/index'}, broadcast=True)
            emit('Debutjeu', {'message': 'La partie commence, demandez les lettres que vous voulez ',"tailleLettres":TAILLE_MAX_LETTRES}, broadcast=True)

@socketio.on('demandeAuServeurDeLancerLaPartie_PLM')    #fonction pour commencer la partie sans attendre que tous les joueurs rejoignent
def handle_Start_Game(sid):
    global TAILLE_MAX_LETTRES
    global ListPlayer_PLM
    if (len(ListPlayer_PLM) >=1 ):
        emit('redirigerEnAvancePLM', {'url': '/index'}, broadcast=True)
        emit('Debutjeu', {'message': 'La partie commence, demandez les lettres que vous voulez ',"tailleLettres":TAILLE_MAX_LETTRES}, broadcast=True)
jeu =None
@socketio.on('NouveauJoueurOpti')
def handle_New_Player(data):
    global ListPlayer_OPM
    global players_connected_OPM
    nom_joueur = data
    sid = request.sid
    global jeu

    if sid in players_sid:
        # Le joueur est déjà dans la liste, ne l'ajoutez pas à nouveau
        print(f"Le joueur {nom_joueur} est déjà dans la partie.")
        return

    if players_connected_OPM < MAX_PLAYERS:
        ListPlayer_OPM[sid]=nom_joueur
        players_connected_OPM += 1
        players_sid[sid] = nom_joueur
        print(f"Joueur {nom_joueur} a rejoint. Nombre total de joueurs : {players_connected_OPM}")
        emit('attenteJoueur', {'message': 'En attente de joueurs...'}, to=sid)
    if players_connected_OPM== MAX_PLAYERS:
            emit('redirigerOpti', {'url': '/index'}, broadcast=True)
            jeu = Partie(ListPlayer_OPM)
            plateau=jeu.tableau
            jeu.DemarrerJeu()
            lettre=plateau.initColonne()
    
            plateau.AfficherTableau()
            emit('Initlettre',{'premier5Lettre' : lettre}, broadcast=True)  #initialise les 5 lettres à afficher dans la table

            joueurs=jeu.joueurs
            for joueur in joueurs:
                print(joueur.main)
                emit('MainJoueur',{'Main':joueur.main },to=joueur.sid)


@socketio.on('demandeAuServeurDeLancerLaPartie_OPM')    #fonction pour commencer la partie sans attendre que tous les joueurs rejoignent
def handle_Start_Game(sid):
    global TAILLE_MAX_LETTRES
    global ListPlayer_OPM
    global jeu
    if (len(ListPlayer_OPM) >=1 ):
            emit('redirigerEnAvanceOpti', {'url': '/index'}, broadcast=True)
            jeu = Partie(ListPlayer_OPM)
            plateau=jeu.tableau
            jeu.DemarrerJeu()
            lettre=plateau.initColonne()
    
            plateau.AfficherTableau()
            emit('Initlettre',{'premier5Lettre' : lettre}, broadcast=True)  #initialise les 5 lettres à afficher dans la table

            joueurs=jeu.joueurs
            for joueur in joueurs:
                print(joueur.main)
                emit('MainJoueur',{'Main':joueur.main },to=joueur.sid)
        
@socketio.on('NouveauJoueurBananeSolitaire')
def handle_start_game(sid):
    sid = request.sid
    emit('redirigerBananaSolitaire',{'url':'/index'},to=sid)
    


        
    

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



def LettreAleatoire():
    valeurLettre = [9, 11, 13, 16, 31, 33, 35, 37, 45, 46, 47, 52, 55, 61, 67, 69, 70, 76, 82, 88, 94, 96, 97, 98, 99, 101]
    alphabet = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']

    nombreAleatoire = random.randint(1, valeurLettre[-1])
    for i in range(len(valeurLettre)):
        if nombreAleatoire <= valeurLettre[i]:
            return alphabet[i]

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


def tous_mots_valides( liste_mots):
        return all(map(lambda w: w in dicoListe,liste_mots ))




def genererMots(l, taille_max):
    print(f"Génération de mots jusqu'à la taille {taille_max}...")
    print(l)
    mots_actuels = l.copy()  # Commence avec les lettres individuelles
    tous_les_mots = list(set(mots_actuels)) # Copie initiale pour stocker tous les mots générés sans doublons
    
    for taille in range(2, taille_max + 1):
        nouveaux_mots = []
        for mot in mots_actuels:
            for lettre in l:
                nouveauMot = mot + lettre
                if tous_mots_valides([nouveauMot]):
                    nouveaux_mots.append(nouveauMot)
                    print(f"Mot {nouveauMot} ajouté.")      
        tous_les_mots.extend(nouveaux_mots)  # Ajoute les nouveaux mots à la liste de tous les mots
        mots_actuels = nouveaux_mots  # Met à jour la liste des mots actuels pour la prochaine taille
    return list(set(tous_les_mots))   #renvoi la liste sans doublons

# def genererMotParChoix():
@socketio.on('demandeDeVoyelle')
def randomVoyelle(sid):
    global TAILLE_MAX_LETTRES
    global lettres_choisie
    global tour_Actuel  
    global tour_De_Role
    global MAX_PLAYERS
    sid = request.sid
    if MAX_PLAYERS > 1 :
        if sid != tour_De_Role[tour_Actuel] :
            emit('pasTonTour',{'message': "ce n'est pas votre tour"},to=sid)#si ce n'est pas le tour du joueur qui demande une voyelle
            return
        voyelles = ['A', 'E', 'I', 'O', 'U', 'Y']#si c'est son tour on génére une voyelle aléatoire et on l'envoie à tout le monde
        lettres_choisie.append(random.choice(voyelles))
        emit('receptionVoyelle',{'Voyelle' : lettres_choisie}, broadcast=True)
        tour_Actuel = (tour_Actuel + 1 ) % len(tour_De_Role) #on change le tour pour passer au prochain joueur et que celui la ne puisse plus demander
        if len(lettres_choisie) >=TAILLE_MAX_LETTRES :
            emit('tailleMaxAtteinte',{'lettresFinales': lettres_choisie},broadcast=True)#si le nombre de lettres demandé et égale au nombre imposé par le serveur alors on envoie cette liste finale à tous les joueurs
        else : 
            prochain_joueur = tour_De_Role[tour_Actuel] #notifier le joueur qu'il peut faire une demande de lettre
            emit('tonTour',{'message':"c'est votre tour"}, to=prochain_joueur)
    else :
        voyelles = ['A', 'E', 'I', 'O', 'U', 'Y']
        lettres_choisie.append(random.choice(voyelles))
        emit('receptionVoyelle',{'Voyelle' : lettres_choisie}, broadcast=True)
        if len(lettres_choisie) >=TAILLE_MAX_LETTRES :
            emit('tailleMaxAtteinte',{'lettresFinales': lettres_choisie},broadcast=True)
        

@socketio.on('demandeDeConsonnes')
def randomConsonnes(sid):
    global TAILLE_MAX_LETTRES
    global lettres_choisie
    global tour_Actuel
    global tour_De_Role
    global MAX_PLAYERS
    sid = request.sid
    if MAX_PLAYERS > 1 :
        if sid != tour_De_Role[tour_Actuel] :   #si ce n'est pas le tour du joueur qui demande une consonne 
            emit('pasTonTour',{'message': "ce n'est pas votre tour"},to=sid)
            return
        consonnes = ['B', 'C', 'D', 'F', 'G', 'H', 'J', 'K', 'L', 'M', 'N', 'P', 'Q', 'R', 'S', 'T', 'V', 'W', 'X', 'Z'] #si c'est son tour on génére une consonne aléatoire et on l'envoie à tout le monde
        lettres_choisie.append(random.choice(consonnes))
        emit("receptionConsonne",{"Consonne":lettres_choisie},broadcast=True)
        tour_Actuel = (tour_Actuel + 1 ) % len(tour_De_Role)  #on change le tour pour passer au prochain joueur et que celui la ne puisse plus demander
        if len(lettres_choisie) >=TAILLE_MAX_LETTRES :
            emit('tailleMaxAtteinte',{'lettresFinales': lettres_choisie},broadcast=True)
            #si le nombre de lettres demandé et égale au nombre imposé par le serveur alors on envoie cette liste finale à tous les joueurs
        else : 
            prochain_joueur = tour_De_Role[tour_Actuel] #notifier le joueur qu'il peut faire une demande de lettre
            emit('tonTour',{'message':"c'est votre tour"}, to=prochain_joueur)
    else :
        consonnes = ['B', 'C', 'D', 'F', 'G', 'H', 'J', 'K', 'L', 'M', 'N', 'P', 'Q', 'R', 'S', 'T', 'V', 'W', 'X', 'Z']
        lettres_choisie.append(random.choice(consonnes))
        emit("receptionConsonne",{"Consonne":lettres_choisie},broadcast=True)
        if len(lettres_choisie) >=TAILLE_MAX_LETTRES :
            emit('tailleMaxAtteinte',{'lettresFinales': lettres_choisie},broadcast=True)

listeMotsPlusLong=[]
def plusLongMots(lettres, taille_max):
    global listeMotsPlusLong
    print("Recherche des mots les plus longs jusqu'à la taille maximale spécifiée...")
    tous_les_mots = genererMots(lettres, taille_max)
    # if not tous_les_mots:  # Vérifier si tous_les_mots est vide
    #     return []
    max_taille = max(len(mot) for mot in tous_les_mots) if tous_les_mots else 0
    listeMotsPlusLong = [mot for mot in tous_les_mots if len(mot) == max_taille]
    print(f"Mots les plus longs de taille {max_taille}: {listeMotsPlusLong}")
    return listeMotsPlusLong





listPlusLongMot=[]
@socketio.on('ListeDeLettre')
def initialiseLettre(lettres):
    sid =request.sid 
    print(lettres)
    global listPlusLongMot
    global players_mots
    listPlusLongMot=plusLongMots(lettres,7)# 7 a la place de len(lettres)
    print("taille de listPlusLongMot = ",len(listPlusLongMot))
    # socketio.emit('ListeDeLettre',listPlusLongMot)
    print(f"Lettres initialisées : {lettres}")
    print(f"Mots les plus longs trouvés : {listPlusLongMot}")
    lancer_timer_global()
    players_mots[sid]=[]#initialise les identifiants dans le dictionnaire players_mot

    @socketio.on('motDuJoueur')
    def handle_mot(mot):
        
        global ListPlayer_PLM
        global timer_en_cours
        
        print("le mot que tu cherches : ", mot)
        if (not timer_en_cours):
            emit('pasDeSoummision', {'message': 'la periode de soumission est termine '}, broadcast=True)
            return 

        sid =request.sid    #demande l'identifiant de session du joueur qui actionne l'evenement
        for i in range (len(mot)): #si le joueur saisi un mot en utilisant une ou plusieurs lettre qui ne sont pas dans celles proposées
            if mot[i] not in lettres:
                emit('motInterdit',{'message':'Le mot saisi doit contenir les lettres proposées'}, to=sid)
                return
        
        if ( tous_mots_valides([mot])==False): #si le mot saisi contient les lettres données mais n'est pas dans le dictionnaire
            emit('motInterdit',{'message':'mots Introuve'}, to=sid)
            return 
        else:
            players_mots[sid].append(mot)

indiceParJoueur={}
@socketio.on('demandeIndice')
def ReqHint(data):
    global listPlusLongMot
    global indiceParJoueur
    sid = request.sid
    if sid in indiceParJoueur: #si le sid a déja demandé un indice, incrémenter, sinon initialisé son indice à 1
        indiceParJoueur[sid] += 1
    else:
        indiceParJoueur[sid] = 1
    if indiceParJoueur[sid] == 1 :
        emit('indiceNombreLettres',{'nbr': "l'un des mots le plus long a "+str(len(listPlusLongMot[0]))+" lettres"},to=sid)
        return
    if indiceParJoueur[sid] == 2 :
        urlpage='https://fr.wikwik.org/'+listPlusLongMot[0].lower()
        print(urlpage)
        page =requests.get(urlpage)
        text = page.content
        soup = BeautifulSoup(text, 'html.parser')# puis nous pouvons analyser le html avec BeautifulSoup, en stockant l’objet dans la variable « Soup ».
        nature = soup.li
        definition =nature.get_text()
        print(definition)
        listedef = definition.split()
        print(listedef)
        if listedef[1]=='v.' or listedef[1]=='part.' or listedef[1]=='adj.' :
            if listedef[-3]=='du'  and listedef[-2]=='verbe':
                emit('natureMotVerbe',{'defVerbe':' '.join(listedef[1:-3])},to=sid)
                
                return
            if listedef[-2]=='de' or listedef[-2]=='of':
                emit('natureMotVerbe',{'defVerbe':' '.join(listedef[1:-2])},to=sid)
                
                return
            else :
                emit('natureMotPasVerbe',{'defMot':' '.join(listedef[1:])},to=sid)
                
                return
                
        if listedef[1]=='n.' or listedef[1]=='n.m.'  :
            if listedef[2]=='Pluriel':
                emit('natureMotPasVerbe',{'defMot':' '.join(listedef[1:3])},to=sid)   
                return
            if listedef[-1] == listedef [0] or listedef[-1]=='qui':
                emit('natureMotPasVerbe',{'defMot':' '.join(listedef[1:-1])},to=sid)
                return
            if listedef[-2]=='de' and listedef[-3]=='Pluriel' :
                emit('natureMotPasVerbe',{'defMot':' '.join(listedef[1:-2])},to=sid)
                return
            emit('natureMotPasVerbe',{'defMot':' '.join(listedef[1:])},to=sid)
            return
        if listedef[1]=='n.f.' :
            if listedef[2]=='Pluriel':
                emit('natureMotPasVerbe',{'defMot':' '.join(listedef[1:3])},to=sid)  
                return
            if listedef[-2]=='de' or listedef[-2]=='qui' or listedef[-3]=='masculin':
                 emit('natureMotPasVerbe',{'defMot':' '.join(listedef[1:-1])},to=sid)
                 return
            emit('natureMotPasVerbe',{'defMot':' '.join(listedef[1:])},to=sid)
            return
        else :
            emit('natureMotPasVerbe',{'defMot':' '.join(listedef[1:])},to=sid)
            
            return
        
    
    if indiceParJoueur[sid] == 3:
        emit('indicePremiereLettre',{'PremiereLettre': " la premiere lettre d'un des mot les plus longs est : "+listPlusLongMot[0][0]},to=sid)
      
        return
        
liste_mot_plus_long_joueurs = {}

def fin_de_jeu(): 
        global players_mots
        global liste_mot_plus_long_joueurs 
        gagnants=[]                                       #convertir en liste l'itérateur pour éviter dictionary changed size during iteration
        for sid, mots in list(players_mots.items()):     #prend les mots  de chaque joueurs
            if mots:  # Vérifier si le joueur a saisi des mots
                max_length = max(len(mot) for mot in mots)  # Longueur maximale des mots du joueur
                mots_plus_longs = [mot for mot in mots if len(mot) == max_length]  # Mots les plus longs de meme taille du jouer
                liste_mot_plus_long_joueurs[sid] = mots_plus_longs
            else:
                liste_mot_plus_long_joueurs[sid] = None # Pas de mots saisis par le joueur
                players_mots.pop(sid)
                print(players_mots)
           
        if all(value is None for value in liste_mot_plus_long_joueurs.values()):# si aucun joueurs ne soumettent de mots
            socketio.emit('ReinitialiseIndice')
            for sid in liste_mot_plus_long_joueurs.keys():  # Envoyer le message aux joueurs concernés
                socketio.emit('messagePerdant', {'message': 'Vous avez perdu sans jouer.'}, to=sid)
            RejouerPLM()
            return
        
        for sid in list(liste_mot_plus_long_joueurs.keys()): #transformer en liste sinon dictionnary changed size during interation ERROR
            if liste_mot_plus_long_joueurs[sid] is None : #si le joueur ne soumet pas de mot
                socketio.emit('messagePerdant', {'message':'vous avez perdue sans jouer '}, to=sid)
                liste_mot_plus_long_joueurs.pop(sid)
        mots_plus_long_des_joueurs = [mot for mots in liste_mot_plus_long_joueurs.values()for mot in mots ] #liste qui contient tous les plus longs mots saisis par les joueurs
        if mots_plus_long_des_joueurs :
            mot_le_plus_long =  max(mots_plus_long_des_joueurs , key=len) #prend le mot LE plus long de la liste contenant tous les mots les plus longs saisis par les joueurs
            gagnants=[sid for sid , mots in liste_mot_plus_long_joueurs.items() if mot_le_plus_long in mots or len(max(mots,key=len)) >= len(mot_le_plus_long)] # initialise une liste contenants tous les gagnants qui ont saisis le mot le plus long ou bien un mot de meme longueur
        if gagnants :
            for gagnant in gagnants : #parcours les gagnants
                mots_du_gagnant = players_mots[gagnant] #liste contenant les mots du gagnant
                a_trouve_long_mot = any(mot in listeMotsPlusLong for mot in mots_du_gagnant  ) # renvoie true si le gagnant i a trouvé un mot de longueur max généré par la fonction qui renvoie la liste des mots les plus longs ( listPlusLongMot=plusLongMots(lettres,len(lettres))
                mot_a_la_bonne_longueur = any( len(mot)  >= len(listeMotsPlusLong[0])  for mot in mots_du_gagnant) #si la taille d'au moins un des mot saisi par le joueur est égale ou supérieur à la taille des mots générés par la fonction alors renvoie true
                if a_trouve_long_mot or  mot_a_la_bonne_longueur: #si le joueur a trouvé un des plus longs mots généré par la fonction listepluslongmot ou un mot plus long ou égale alors il gagne 
                    socketio.emit('messageMax',{'message':'bravo vous avez trouvez un des mots le plus long '}, to =gagnant)
                else:  #sinon il gagne parcequ'il a le mot le plus long parmis les joueurs
                    socketio.emit('messageCorrect', {'message':'bravo vous avez gagner sans trouvez le plus long mot  ','pluslongMOT':listPlusLongMot},to=gagnant)
            for cle in  players_mots.keys(): #parcours les clef pour prendre meme les joueurs ayant saisi aucun mot
                if cle not  in gagnants  : #affiche aux perdantx qu'il a perdu
                    socketio.emit('messagePerdant', {'message':'vous navez pas trouve le mot le plus long'}, to=cle)
        socketio.emit('ReinitialiseIndice')
        RejouerPLM()
        return
def RejouerPLM():
    global indiceParJoueur
    global players_mots
    global liste_mot_plus_long_joueurs
    global lettres_choisie
    global TAILLE_MAX_LETTRES 
    players_mots={}
    liste_mot_plus_long_joueurs = {}  
    lettres_choisie =[]
    TAILLE_MAX_LETTRES = random.randint(5,10)
    indiceParJoueur={}
    socketio.emit('rejouer')
    socketio.emit('Debutjeu', {'message': 'La partie commence, demandez les lettres que vous voulez ',"tailleLettres":TAILLE_MAX_LETTRES})
    return

def lancer_timer_global():
    global timer_en_cours
    timer_en_cours = True
    

    print("Le timer global de 40 secondes commence.")
    emit('timerCommence', {'message': '40 secondes pour soumettre vos mots !'}, broadcast=True)

    # Définir la fonction de fin du timer
    def fin_du_timer():
        global timer_en_cours
        timer_en_cours = False
        if not timer_en_cours :
            print("Temps écoulé ! Traitement des mots...")
            fin_de_jeu()
        

    # Démarrer le timer
    Timer(40, fin_du_timer).start()

#???????????????????????????????????????????????????????????/
#???????????????????????????????????????????????????????????/
#???????????????????????????????????????????????????????????/
#???????????????????????????????????????????????????????????/
#???????????????????????????????????????????????????????????/
#???????????????????????????????????????????????????????????/
#???????????????????????????????????????????????????????????/
#???????????????????????????????????????????????????????????/
#???????????????????????????????????????????????????????????/



@socketio.on('MotDeJoueurDansLigne')
def handel_mot_ligne(data):
    global players_connected_OPM
    global jeu
    sid =request.sid
    joueur=jeu.JoueurActuel()
    if (joueur.sid != sid):
        emit('message', {'message': "Ce n'est pas votre tour !"}, to=sid)
        return

    plateau=jeu.tableau
    gangant=[]
    Joueurs=jeu.joueurs
    print(data.get("MAJIndex"))
    listeAvant = jeu.tableau.colonnes[data.get("MAJIndex")]
    jeu.tableau.colonnes[data.get("MAJIndex")]=data.get("MAJligne")
    print( jeu.tableau.colonnes)
    

    MotValideDansColonne=plateau.ValiderMotDansColonne(data.get("MAJIndex"))
    print (MotValideDansColonne)
    if MotValideDansColonne:
        Joueur_Actuelle=jeu.JoueurActuel()
        if players_connected_OPM >1:
            emit('MotValide', {'message' : ' le mot est valide '}, broadcast=True)
            Joueur_Actuelle.RetirerLettres(data.get("MAJligne"))
            print(Joueur_Actuelle.main) # la main du joueurs
        
            jeu.PasserTour()
            
            emit('miseAJourTable', {
                'ligneIndex': data.get("MAJIndex"),
                'nouvelleLigne': data.get("MAJligne"),
                'table': jeu.tableau.colonnes}, broadcast=True)
        else : 
            emit('MotValide', {'message' : ' le mot est valide '}, broadcast=True)
        Manche_terminer=jeu.ValiderManche()
        if (Manche_terminer):
            if (jeu.FinPartie(gangant)):
                for g in  gangant:
                    emit('FinDeOptiMot',{'message' : 'bravoo vous avez gagner'} , to=g.sid)
            else:
                emit('PartieNonTerminer', {'message':'fin de manche sans Gagnant'}, broadcast=True)
    
    else :          
        
        lettre=plateau.PiocherLettre()
        jeu.JoueurActuel().main.append(lettre)
        jeu.tableau.SupprimerLettre(data.get("MAJIndex"),len(data.get("MAJligne"))-1) ## AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
        emit('MotInvalide', {'message' : 'Mot invalide'} , to=sid) 
        jeu.PasserTour()
        emit('miseAJourTable', {
                'ligneIndex': data.get("MAJIndex"),
                'nouvelleLigne': jeu.tableau.colonnes[data.get("MAJIndex")],
                'table': jeu.tableau.colonnes
            }, broadcast=True)
            
#data recois 3 choses 1 le index de tableau toucher et un dictionnaire qiui contient le letrte ajouter avec leur index dams la lign et le list de tout les lettres
        


#@socketio('Pioche')
#def piocher(): #buttom
    #lettre=jeu.tableau.PiocherLettre()
    #jeu.JoueurActuel().main.append(lettre)

##############################################################################################
############################################################################################


    

@socketio.on('NouveauJoueurChronoBanane')
def handle_start_game_CB(data):
    global players_connected_CB
    global ListPlayer_CHRONOB
    global REGIMEChrono
    nomJoueurChrono = data
    sid=request.sid
    if sid not in ListPlayer_CHRONOB :
        ListPlayer_CHRONOB[sid] = nomJoueurChrono
        players_connected_CB += 1
    if players_connected_CB < MAX_PLAYERS and players_connected_CB > 0:
        emit('attenteJoueur', {'message': 'En attente de joueurs...'}, to=sid)
        emit('attenteJoueurRejouer',{'message': 'En attente de joueurs...'}, to=sid)
    if players_connected_CB == MAX_PLAYERS :
        #envoie des joueurs dans la partie et envoie pour chaque joueur ses lettres
        emit('redirigerChronoBanane',{'url':'/index'},broadcast=True)
        if players_connected_CB >=2 and players_connected_CB <=4:
            nbTuilesParJoueur = 21
        elif players_connected_CB >=5 and players_connected_CB <=6:
            nbTuilesParJoueur = 15
        elif players_connected_CB >=7 and players_connected_CB <=8:
            nbTuilesParJoueur = 11
        for sid, nom_joueur in ListPlayer_CHRONOB.items():
            lettresJoueur = []
            for _ in range(nbTuilesParJoueur):
                lettresJoueur.append(REGIMEChrono.pop(0))
            print(f"Lettres pour {nom_joueur} ({sid}): {lettresJoueur}")
            emit('envoieLettresChronoBanane', {'lettresChrono': lettresJoueur}, to=sid)

def genererRegime():
    frequences = {
        'A': 14, 'B': 3, 'C': 4, 'D': 4, 'E': 21, 'F': 3,
        'G': 2, 'H': 2, 'I': 12, 'J': 1, 'K': 1, 'L': 7,
        'M': 4, 'N': 9, 'O': 9, 'P': 3, 'Q': 1, 'R': 9,
        'S': 9, 'T': 9, 'U': 9, 'V': 3, 'W': 1, 'X': 1,
        'Y': 1, 'Z': 2
    }
    regime = []
    for lettre, frequence in frequences.items():
        regime.extend([lettre] * frequence)

    random.shuffle(regime)

    return regime


REGIMESolitaire = genererRegime()
REGIMEChrono=genererRegime()
listeTuiles = []
@socketio.on('demandeLettresBananaSolitaire')
def genererCarteSolitaire(data):
    global REGIMESolitaire
    global listeTuiles
    
    for _ in range(int(data['nombreLettres'])):
        listeTuiles.extend(REGIMESolitaire.pop(0))  
    
    emit('envoieLettresBananaSolitaire',{'listeSolitaire':listeTuiles},broadcast=True)
@socketio.on('demandeLettresPioche')
def piocherCarte(data):
    global REGIMESolitaire
    lettre = REGIMESolitaire.pop(0)
    emit('envoieLettresPioche',{'PiocheSolitaire':lettre},broadcast=True)

@socketio.on('demandeLettresPiocheChrono')
def piocherCarte(data):
    global REGIMEChrono
    sid = request.sid
    lettre = REGIMEChrono.pop(0)
    emit('envoieLettresPiocheChrono',{'PiocheChrono':lettre},to=sid)
    

def handle_gille(grille):
    mot=''
    listeMotx =[]
    listeMoty=[]
    taille = len(grille)
    
    for i in range(21):
        mot=''
        for j in range(21):
            if grille[i][j] != '.':
                haut = i == 0 or grille[i - 1][j] == '.'
                bas = i == taille - 1 or grille[i + 1][j] == '.'
                gauche = j == 0 or grille[i][j - 1] == '.'
                droite = j == taille - 1 or grille[i][j + 1] == '.'

                if haut and bas and gauche and droite:
                    return False  # Une lettre est isolée
                if i == 0 : #premiere ligne on teste si celle d'apres n'a pas de lettres, dont le mot est pas connexe
                    if all(element =='.' for element in grille[i+1]):
                        return False
                    if grille[i][j+1] == '.':
                        if any(grille[i][k] != '.' and (i == 0 or grille[i-1][k] == '.') and (i == 20 or grille[i+1][k] == '.') for k in range(j+1, 21)):
                            return False
                if i > 0 and i<20: #les autres ligne on teste si celle d'apres n'a pas de lettres, dont le mot est pas connexe
                    if all(element =='.' for element in grille[i-1]) and all(element =='.' for element in grille[i+1]):
                        return False
                    if grille[i][j+1] == '.':
                        if any(grille[i][k] != '.' and (i == 0 or grille[i-1][k] == '.') and (i == 20 or grille[i+1][k] == '.') for k in range(j+1, 21)):
                            return False
                if i == 20 : #la derniere ligne
                    if all(element =='.' for element in grille[i-1]):
                        return False
                    if grille[i][j+1] == '.':
                        if any(grille[i][k] != '.' and (i == 0 or grille[i-1][k] == '.') and (i == 20 or grille[i+1][k] == '.') for k in range(j+1, 21)):
                            return False
            if grille[i][j] != '.' :
                if mot == '' or grille[i][j - 1] != '.':
                        mot+=grille[i][j]
            elif mot and len(mot)>1:  # Si on trouve un '.' et qu'un mot a été construit
                    listeMotx.append(mot)  # Ajouter le mot à la liste
                    mot = ''  # Réinitialiser le mot
            elif mot and len(mot)==1:
                mot=''
        if len(mot) > 1:  # Ajouter le dernier mot de la ligne s'il est valide
            listeMotx.append(mot)
            mot=''
        else :
            mot=''
    colonne1 = [[ligne[i] for ligne in grille] for i in range(len(grille[0]))]
    for i in range(21):
        mot=''
        for j in range(21):
            if grille[j][i] != '.' :
                if j == 0 : # premiere colonne, voir si celle d'apres n'a pas de lettre
                    if all(element == '.' for element in colonne1[i]) and (i < 20 and all(element == '.' for element in colonne1[i+1])):
                        return False
                if j > 0 and i <20 :
                    if all(element =='.' for element in colonne1[i-1]) and all(element =='.' for element in colonne1[i+1])if i < 20 else False:
                        return False
                if j == 20 :
                    if all(element =='.' for element in colonne1[i-1]):
                        return False
                if mot == '' or grille[j-1][i] != '.':
                        mot+=grille[j][i]
                else:  # Si ce n'est pas directement après, on considère que le mot est terminé
                    if len(mot) > 1:  # Ajouter le mot si sa longueur est valide
                        listeMoty.append(mot)
                        mot =''
            elif mot and len(mot)>1:  # Si on trouve un '.' et qu'un mot a été construit
                    listeMoty.append(mot)  # Ajouter le mot à la liste
                    mot = ''  # Réinitialiser le mot
            elif mot and len(mot)==1:
                mot=''
                    
        if len(mot) > 1:  # Ajouter le dernier mot de la colonne s'il est valide
            listeMoty.append(mot)
            mot=''
        else :
            mot=''
    print(listeMotx)
    print(listeMoty)
    
    ##for mot in listeMotx :
       # print(mot)
        #if dansDictionnaire(mot) == False :
               # return False
    #for mot in listeMoty :
       # print(mot)
       # if dansDictionnaire(mot) == False :
                #print(mot)
                #return False
    if tous_mots_valides(listeMotx)==False :
        return False
    if tous_mots_valides(listeMoty)==False :
        return False
    return True
    
                
#grid= WordGrid()

@socketio.on('GridDeJeu')
def handel_fin_jeu(data):
    sid = request.sid
    if handle_gille(data['grille']) == True :
       emit('finPartieSolitaire',{'message': 'vous avez gagner'},to=sid)
    else:
       emit('GridInvalid',{'message': 'vous avez perdu'},to=sid)



@socketio.on('GridDeJeuChrono')
def handle_fin_jeu(data):
    sid = request.sid
    global ListPlayer_CHRONOB
    global ListPlayer_CHRONOB_REJOUER
    global REGIMEChrono
    ListPlayer_CHRONOB_REJOUER = ListPlayer_CHRONOB.copy() #copier le dictionnaire des joueurs pour plus tard si ces joueurs veulent rejouer
    if handle_gille(data['grilleChrono']) == True :
        reinitialiserChrono(sid)
        emit('joueurGangantChrono',{'message': 'BRAVO vous avez gagner !'},to=sid)
        joueurs_perdants = [player_sid for player_sid in ListPlayer_CHRONOB.keys() if player_sid != sid]

        # Envoyer un message "perdu" à chaque joueur perdant
        for perdant_sid in joueurs_perdants:
            emit('joueurperdantdChrono', {'message': 'Vous avez perdu, Un joueur a soumit une grille valide avant vous :( '}, to=perdant_sid)
            reinitialiserChrono(perdant_sid)
        
        REGIMEChrono=genererRegime()
            
    else: #si le joueur soumet une grille invalide
        emit('GridInvalidChrono',{'message': 'Votre grille est invalide. '},to=sid)
    
def reinitialiserSolitaire():
    global REGIMESolitaire
    global listeTuiles
    REGIMESolitaire= genererRegime()
    listeTuiles=[]
    
def reinitialiserChrono(sid):
    
    global players_connected_CB
    global ListPlayer_CHRONOB
    players_connected_CB -=1
    del ListPlayer_CHRONOB[sid]

    
@socketio.on('choixFinPartie')
def handle_choix_fin(data):
    choix = data['choix']
    sid = request.sid
    if choix == "rejouer":
        reinitialiserSolitaire()
        emit('redirigerBananaSolitaire', {'url': '/index'}, to=sid)
    elif choix == "accueil":
        reinitialiserSolitaire()
        emit('redirigeracceuil', {'url': '/'}, to=sid)
    
@socketio.on('choixFinPartieChrono')
def handle_choix_fin(data):
    global ListPlayer_CHRONOB_REJOUER
    sid = request.sid
    choix = data['choix']
    nomjoueur=ListPlayer_CHRONOB_REJOUER[sid]
    if choix == "rejouer":
        handle_start_game_CB(nomjoueur)
    elif choix == "accueil":
        emit('redirigeracceuil', {'url': '/'}, to=sid)

compte_est_bon = None
@socketio.on('NouveauJoueurCompteEstBon')
def handle_start_game_CEB(data):
    global compte_est_bon
    global ListPlayer_CEB
    global players_connected_CEB
    sid=request.sid
    
    if sid in ListPlayer_CEB :
        return
    else :
        ListPlayer_CEB.append(sid)
        ListPlayer_CEB_REJOUER[sid]=data
        players_connected_CEB+=1
    if len(ListPlayer_CEB) < MAX_PLAYERS :
        emit('attenteJoueur', {'message': 'En attente de joueurs...'}, to=sid)
        emit('attenterejouerCEB',{'message': 'En attente de joueurs...'}, to=sid)
    if len(ListPlayer_CEB) == MAX_PLAYERS :
        compte_est_bon = CompteEstBon(ListPlayer_CEB)
        emit('redirigerCEB',{'url': '/index'}, broadcast=True)
        emit('nombre', compte_est_bon.nombre, broadcast=True)
        emit('listeNombre', compte_est_bon.listeNombre, broadcast=True)


if compte_est_bon:
    print(compte_est_bon.joueurs)


@socketio.on('valider_solution')
def valider_la_solution(data):
    sid = request.sid
    for j in compte_est_bon.joueurs:
        if j.nom == sid:
            joueur = j
            break
    
    solution = str(data['solutionJoueur'])
    compte_est_bon.calcul_solution(solution,joueur)
    print(compte_est_bon.solutions)
    emit('derniere_solution',{'last': compte_est_bon.solutions[joueur][-1]},to=sid)
    return
   


joueurs_qui_ont_finis = 0
@socketio.on('calculer_points')
def calculer_les_points():
    global ListPlayer_CEB
    global joueurs_qui_ont_finis
    global MAX_PLAYERS
    joueurs_qui_ont_finis +=1
    if joueurs_qui_ont_finis == MAX_PLAYERS :
        compte_est_bon.calcule_point()
        socketio.emit("ScoresPret")
        socketio.emit("finPartieCEB")
        print('calcul points...')
        ListPlayer_CEB =[]



@socketio.on('choixFinPartieCEB')
def handle_choix_fin(data):
    global ListPlayer_CEB_REJOUER
    global compte_est_bon
    sid = request.sid
    choix = data['choix']
    nomjoueur = ListPlayer_CEB_REJOUER[sid]
    if choix == "rejouer":
        if compte_est_bon:
            compte_est_bon = None
        reinitialiser_jeu(sid)
        handle_start_game_CEB(nomjoueur)
        
    elif choix == "accueil":
        emit('redirigeracceuil', {'url': '/'}, to=sid)
        reinitialiser_jeu(sid)
        del ListPlayer_CEB_REJOUER[sid]



def reinitialiser_jeu(sid):
    global  joueurs_qui_ont_finis,  players_connected_CEB
    players_connected_CEB -=1
    joueurs_qui_ont_finis -=1
 


@socketio.on('demande_score')
def demande_score():
    sid = request.sid
    # print(compte_est_bon.est_trouvable())
    scores = compte_est_bon.scores()
    emit('score_finaux', {'scores' : scores}, broadcast = True)
    emit('mon_score', {'score': scores[sid]}, to=sid)

@socketio.on('disconnectCEB')
def handle_disconnect():
    sid = request.sid
    for j in compte_est_bon.joueurs:
        if j.nom == sid:
            joueur = j
            break
    if joueur:
        print(f"Le joueur {joueur.nom} s'est déconnecté.")

REGIMECafe = genererRegime()

@socketio.on('NouveauJoueurBananeCafe')
def handle_start_game_BC(data):
    global players_connected_BC
    global ListPlayer_BC
    global REGIMECafe
    nomJoueurCafe = data
    sid=request.sid
    if sid not in ListPlayer_BC :
        ListPlayer_BC[sid] = nomJoueurCafe
        players_connected_BC += 1
    
    if players_connected_BC < MAX_PLAYERS and players_connected_BC > 0:
        emit('attenteJoueur', {'message': 'En attente de joueurs...'}, to=sid)
        emit('attenteJoueurRejouerCaf',{'message': 'En attente de joueurs...'}, to=sid)
    
    if players_connected_BC == MAX_PLAYERS :
        #envoie des joueurs dans la partie et envoie pour chaque joueur ses lettres
        emit('redirigerBananeCafe',{'url':'/index'},broadcast=True)
        if players_connected_BC >=2 and players_connected_BC <=4:
            nbTuilesParJoueur = 21
        elif players_connected_BC >=5 and players_connected_BC <=6:
            nbTuilesParJoueur = 15
        elif players_connected_BC >=7 and players_connected_BC <=8:
            nbTuilesParJoueur = 11
        for sid, nom_joueur in ListPlayer_BC.items():
            lettresJoueur = []
            for _ in range(nbTuilesParJoueur):
                lettresJoueur.append(REGIMECafe.pop(0))
            print(f"Lettres pour cafe {nom_joueur} ({sid}): {lettresJoueur}")
            emit('envoieLettresBananeCafe', {'lettresCafe': lettresJoueur}, to=sid)

@socketio.on('demande_3_tuiles_contre_cette_tuile')
def echagerCarteCafe(data):
    global REGIMECafe
    sid = request.sid
    lettre_a_echanger = data['tuile']
    lettres_renvoyees = []

    
    if len(REGIMECafe) < 3:
        emit('error', {'message': 'La pioche ne contient plus assez de tuiles pour un échange.'}, to=sid)
        return
    
    for _ in range(3):
        lettres_renvoyees.append(REGIMECafe.pop(0))
    
    emit('envoieLettresEchangeCafe',{'EchangeCafe':lettres_renvoyees},to=sid)
    REGIMECafe.append(lettre_a_echanger)

def reinitialiserCafe(sid):
    global players_connected_BC
    global ListPlayer_BC
    players_connected_BC -=1
    del ListPlayer_BC[sid]


@socketio.on('GridDeJeuCafe')
def handle_fin_jeu_cafe(data):
    sid = request.sid
    global ListPlayer_BC
    global ListPlayer_BC_REJOUER
    global REGIMECafe
    ListPlayer_BC_REJOUER = ListPlayer_BC.copy()
    if handle_gille(data['grilleCafe']) == True :
        reinitialiserCafe(sid)
        emit('joueurGangantCafe',{'message': 'BRAVO vous avez gagner !'},to=sid)
        joueurs_perdants = [player_sid for player_sid in ListPlayer_BC.keys() if player_sid != sid]
        # Envoyer un message "perdu" à chaque joueur perdant
        for perdant_sid in joueurs_perdants:
            emit('joueurperdantCafe', {'message': 'Vous avez perdu, Un joueur a soumit une grille valide avant vous :( '}, to=perdant_sid)
            reinitialiserCafe(perdant_sid)
        REGIMECafe = genererRegime()

    else: #si le joueur soumet une grille invalide
        emit('GridInvalidCafe',{'message': 'Votre grille est invalide. '},to=sid)



@socketio.on('disconnectBC')
def handle_disconnect():
    global players_connected_BC, ListPlayer_BC
    sid = request.sid
    if sid in ListPlayer_BC:
        players_connected_BC -= 1
        del ListPlayer_BC[sid]

@socketio.on('BANANAAAAAASPLIIIIIIIIIT')
def handle_Affiche():
    emit('BANANAAAAAASPLIIIIIIIIITTTTTTTT',broadcast=True)

@socketio.on('choixFinPartieCafe')
def handle_choix_fin(data):
    global ListPlayer_BC_REJOUER
    sid = request.sid
    choix = data['choix']
    nomjoueur=ListPlayer_BC_REJOUER[sid]
    if choix == "rejouer":
        handle_start_game_BC(nomjoueur)
    elif choix == "accueil":
        emit('redirigeracceuil', {'url': '/'}, to=sid)
        
#solution = resoudre_grille("STAVNEQSMGUSAHCIFLIUNVMEE",dicoListe)
#if solution is not None :
#    print(solution)
#else :
#    print('aucune solution trouvé')




if __name__ == '__main__':  
    socketio.run(app, debug=True, use_reloader=False)
