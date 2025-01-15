class JoueurCEB:
    def __init__(self, nom, score, solutions):
        self.nom = nom
        self.score = 0
    
    def ajout_score(self, points):
        self.score += points
    
    def reset(self):
        self.score = 0
