from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit
import random

# Flask et SocketIO Setup
app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app)

# Constantes
ALPHABET = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
POINTS_VICTOIRE = 50

# Classe Lettre
class Lettre:
    def __init__(self, valeur):
        self.valeur = valeur

    def __repr__(self):
        return self.valeur

# Classe Plateau
class Plateau:
    def __init__(self):
        self.colonnes = [[] for _ in range(5)]  # 5 colonnes vides

    def ajouter_lettre(self, colonne, lettre):
        """Ajoute une lettre ou un mot dans une colonne spécifique."""
        self.colonnes[colonne].append(lettre)

    def __repr__(self):
        return str(self.colonnes)

# Classe Joueur
class Joueur:
    def __init__(self, sid, nom):
        self.sid = sid
        self.nom = nom
        self.cartes = []
        self.points = 0

    def ajouter_points(self, points):
        """Ajoute des points au joueur."""
        self.points += points

    def retirer_cartes(self, lettres):
        """Retire les lettres jouées des cartes du joueur."""
        for lettre in lettres:
            self.cartes.remove(lettre)

    def __repr__(self):
        return f"{self.nom} ({self.points} points)"

# Classe Jeu
class Jeu:
    def __init__(self):
        self.plateau = Plateau()
        self.pioche = self.generer_pioche()
        self.joueurs = {}
        self.ordre_tour = []
        self.joueur_actuel_index = 0

    def generer_pioche(self):
        """Génère une pioche aléatoire de lettres."""
        return [Lettre(random.choice(ALPHABET)) for _ in range(100)]

    def distribuer_cartes(self, joueur):
        """Distribue 10 cartes au joueur."""
        joueur.cartes = [self.pioche.pop() for _ in range(10)]

    def ajouter_joueur(self, sid, nom):
        """Ajoute un nouveau joueur."""
        joueur = Joueur(sid, nom)
        self.joueurs[sid] = joueur
        self.ordre_tour.append(joueur)
        self.distribuer_cartes(joueur)
        return joueur

    def joueur_suivant(self):
        """Passe au joueur suivant."""
        self.joueur_actuel_index = (self.joueur_actuel_index + 1) % len(self.ordre_tour)
        return self.ordre_tour[self.joueur_actuel_index]

    def joueur_actuel(self):
        """Retourne le joueur actuel."""
        return self.ordre_tour[self.joueur_actuel_index]

    def verifier_victoire(self):
        """Vérifie si un joueur a atteint le score de victoire."""
        for joueur in self.joueurs.values():
            if joueur.points >= POINTS_VICTOIRE:
                return joueur
        return None

# Initialiser le jeu
jeu = Jeu()

# Routes Flask
@app.route('/')
def index():
    return render_template('index.html')

# SocketIO Handlers
@socketio.on('nouveau_joueur')
def nouveau_joueur(data):
    """Gère l'ajout d'un nouveau joueur."""
    nom = data['nom']
    sid = request.sid

    if sid in jeu.joueurs:
        emit('message', {'message': 'Vous êtes déjà dans la partie.'}, to=sid)
        return

    joueur = jeu.ajouter_joueur(sid, nom)
    emit('message', {'message': f"{nom} a rejoint la partie !"}, broadcast=True)

    # Si c'est le premier joueur, initialiser le plateau
    if len(jeu.joueurs) == 1:
        for colonne in jeu.plateau.colonnes:
            colonne.append(jeu.pioche.pop())

    # Mise à jour de l'état du jeu
    mise_a_jour_etat()

@socketio.on('jouer')
def jouer(data):
    """Gère le tour d'un joueur."""
    joueur = jeu.joueur_actuel()

    if request.sid != joueur.sid:
        emit('message', {'message': "Ce n'est pas votre tour !"}, to=request.sid)
        return
    


    

    lettres = [Lettre(l) for l in data['lettres']]
    colonne = data['colonne']

    # Validation des lettres jouées
    if not set(lettres).issubset(set(joueur.cartes)):
        emit('message', {'message': 'Vous ne pouvez jouer que les lettres que vous possédez.'}, to=request.sid)
        return

    # Ajouter les lettres sur le plateau
    for lettre in lettres:
        jeu.plateau.ajouter_lettre(colonne, lettre)
    joueur.retirer_cartes(lettres)
    joueur.ajouter_points(len(lettres))

    # Vérification de la victoire
    gagnant = jeu.verifier_victoire()
    if gagnant:
        emit('message', {'message': f"{gagnant.nom} a atteint {POINTS_VICTOIRE} points et gagne la partie !"}, broadcast=True)
        emit('fin_partie', broadcast=True)
        return

    # Passe au joueur suivant
    prochain_joueur = jeu.joueur_suivant()
    emit('message', {'message': f"C'est au tour de {prochain_joueur.nom}."}, broadcast=True)
    mise_a_jour_etat()

def mise_a_jour_etat():
    """Envoie l'état actuel du jeu à tous les joueurs."""
    etat = {
        'plateau': [[str(lettre) for lettre in colonne] for colonne in jeu.plateau.colonnes],
        'pioche': len(jeu.pioche),
        'scores': {j.nom: j.points for j in jeu.joueurs.values()},
        'cartes': [str(c) for c in jeu.joueurs[request.sid].cartes] if request.sid in jeu.joueurs else []
    }
    emit('etat_jeu', etat, broadcast=True)

@socketio.on('pioche')
def piocher():
    """Permet à un joueur de piocher une carte."""
    joueur = jeu.joueurs[request.sid]

    if len(joueur.cartes) >= 10:
        emit('message', {'message': 'Vous avez déjà 10 cartes.'}, to=request.sid)
        return

    if not jeu.pioche:
        emit('message', {'message': 'La pioche est vide.'}, to=request.sid)
        return

    carte = jeu.pioche.pop()
    joueur.cartes.append(carte)
    emit('message', {'message': f"Vous avez pioché la lettre {carte}."}, to=request.sid)
    mise_a_jour_etat()

if __name__ == '__main__':
    socketio.run(app, debug=True)



socket.on('etat_jeu', (etat) => {
    // Mise à jour du plateau
    const plateauDiv = document.getElementById('plateau');
    plateauDiv.innerHTML = etat.plateau.map(col => col.join(" ")).join("<br>");

    // Mise à jour de la pioche
    const piocheDiv = document.getElementById('pioche');
    piocheDiv.textContent = `Pioche restante : ${etat.pioche}`;

    // Mise à jour des scores
    const scoresDiv = document.getElementById('scores');
    scoresDiv.innerHTML = Object.entries(etat.scores)
        .map(([nom, points]) => `${nom} : ${points} points`)
        .join("<br>");

    // Mise à jour des cartes du joueur
    const cartesDiv = document.getElementById('cartes');
    cartesDiv.textContent = `Vos cartes : ${etat.cartes.join(", ")}`;
});


etat = {
    'plateau': [["A", "P"], ["E"], ["C"], [], []],
    'pioche': 5,  # Nombre de lettres restantes
    'scores': {"Alice": 10, "Bob": 20},
    'cartes': ["A", "B", "C"]  # Les cartes du joueur actuel (Alice)
}
