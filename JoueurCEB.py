class JoueurCEB:
    def __init__(self, nom):
        self.nom = nom
        self.score = 0
    
    def ajout_score(self, points):
        self.score += points
    
    def reset(self):
        self.score = 0
    
    def score_joueur(self):
        return self.score
    
    def nom_joueur(self):
        return self.nom
