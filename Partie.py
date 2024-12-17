from Joueur import Joueur
from Tableau import Tableau



class Partie:
    def __init__(self,ListPlayer_OPM):
        self.joueurs = [Joueur(nom,sid) for sid , nom  in ListPlayer_OPM.items()] # liste des joueurs
        self.tableau = Tableau() 
        self.tour_actuel = 0   # index du joueur actuel
    
    
    def AjouterJoueur(self, nom, sid):
        joueur = Joueur(nom,sid)
        self.joueurs[sid] = joueur
        return joueur
    
    def DemarrerJeu(self):
        self.tableau.ReinitialiserTableau()
        # distribuer des lettres a chaque joueur
        for joueur in self.joueurs:
            while len(joueur.main) < 10:  # chaque joueur doit avoir 10 lettres
                lettre = self.tableau.PiocherLettre()  # pioche une lettre du tableau
                joueur.AjouterLettre([lettre])  # ajoute la lettre a la main du joueur
        
        index_plus_long = -1
        longueur_max = 0
        index = 0
        
        for joueur in self.joueurs: #boucle pour trouver le joueur avec le plus long nom
            if len(joueur.nom) > longueur_max:
                longueur_max = len(joueur.nom)
                index_plus_long = index
            index += 1
        self.tour_actuel = index_plus_long
        print("Nouvelle manche démarrée. Les joueurs ont reçu leurs lettres.")
    
    def JoueurActuel(self):
        # retourne le joueur dont c'est le tour
        return self.joueurs[self.tour_actuel]
    
    def PasserTour(self):
        # mettre a jour le joueur actuel
        self.tour_actuel = (self.tour_actuel + 1) % len(self.joueurs)
        print(f"C'est maintenant au tour de {self.JoueurActuel().nom}.")
    
    # def ValiderJeu(self, joueur, mot):
    #     valide = False
    #     if not isinstance(list, mot):
    #         mot = list(mot)
    #     for i in range(len(self.tableau.colonnes)):
    #         if self.tableau.ValiderMotDansColonne(i):
    #             valide = True
    #             joueur.RetirerLettres(mot)
    #             joueur.AjoutPoints()  # ajoute des points selon la longueur du mot
    #             print(f"Mot '{mot}' validé. {joueur.nom} gagne {len(mot)} points.")
    #             break
    #     if not valide:
    #         print(f"Mot '{mot}' invalide ou non jouable. Aucun point n'est ajouté.")
    #     return valide
    
    def ValiderManche(self):
        fin_de_manche = False
        
        for i in range (len(self.joueurs)):
            if len(self.joueurs[i].main) <= 0:
                fin_de_manche = True
                break
        if fin_de_manche:
            for i in range(len(self.joueurs)):
                self.joueurs[i].AjoutPoints()
                self.joueurs[i].main = []
            self.tableau.ReinitialiserTableau()
        
        return fin_de_manche

    def FinPartie(self, gagnant):
        # Vérifier si un joueur a atteint ou dépassé le score limite
        score_limite = 50
        partie_terminee = False
        
        for joueur in self.joueurs:
            if joueur.score >= score_limite:
                partie_terminee = True
                break
        
        if partie_terminee:
            # Identifier le(s) gagnant(s) avec le score minimum
            score_min = min(joueur.score for joueur in self.joueurs)
            gagnants = [joueur for joueur in self.joueurs if joueur.score == score_min]
            # Mettre à jour le paramètre d'entrée/sortie `gagnant`
            gagnant.clear()
            gagnant.extend(gagnants)
            return True
        gagnant.clear()
        return False
    


