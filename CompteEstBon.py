import random
from JoueurCEB import JoueurCEB
from itertools import permutations, product

class CompteEstBon:
    def __init__(self, joueurs):
        self.joueurs = [JoueurCEB(nom) for nom in joueurs]
        nombres_disponibles = [i for i in range(1, 11)] * 2 + [25, 50, 75, 100]
        self.listeNombre = random.sample(nombres_disponibles, 6)
        self.nombre = random.randint(101, 999)
        self.solutions = {joueur: [] for joueur in self.joueurs}
    
    # def solution_est_valide(self, solution):
    #     split_solution = solution.split()
    #     for element in split_solution:
    #         if element not in ['+', '*', '-', '/']:
    #             if not element.isdigit() or int(element) not in self.listeNombre :
    #                 return False
    #     try:
    #         resultat = eval(solution)
    #     except (SyntaxError, ZeroDivisionError) as e:
    #         print(f"Erreur dans la solution de : {e}")
    #         return False
    #     return True

    #def solution_est_valide(self, solution, joueur):
      #  split_solution = solution.split()
        
      #  for element in split_solution:
      #      if element not in ['+', '*', '-', '/']:
      #          if not element.isdigit() or int(element) not in self.listeNombre or int(element) not in self.solutions[joueur] :
      #              return False
     #   try:
     #       resultat = eval(solution)
     #   except (SyntaxError, ZeroDivisionError) as e:
     #       print(f"Erreur dans la solution de : {e}")
    #        return False
    #    return True
    
    def calcul_solution(self, solution, joueur):
            #split_solution = solution.split()
            
            #if int(split_solution[0]) in self.solutions[joueur]:
                #self.solutions[joueur].remove(int(split_solution[0]))
           # elif int(split_solution[0]) in self.listeNombre:
                #self.listeNombre.remove(int(split_solution[0]))
            
            #if int(split_solution[2]) in self.solutions[joueur]:
                #self.solutions[joueur].remove(int(split_solution[2]))
           # elif int(split_solution[2]) in self.listeNombre:
                #self.listeNombre.remove(int(split_solution[2]))
            calcul = eval(solution)
            resultat = round(calcul)
            self.solutions[joueur].append(resultat)
    
    def est_trouvable(self):
        operations = ['+', '-', '*', '//']
        for perm in permutations(self.listeNombre):
            for ops in product(operations, repeat=len(perm) - 1): #perm contient 6 nombre il y aura 5 operations a appliquer entre ces nombres
                try:
                    resultat = perm[0] # initialisation du calcul avec le premier nombre de la permutation
                    for i, op in enumerate(ops): # applique les operations entre les nombres
                        if op == '+':
                            resultat += perm[i + 1]
                        elif op == '-':
                            resultat -= perm[i + 1]
                        elif op == '*':
                            resultat *= perm[i + 1]
                        elif op == '//' and perm[i + 1] != 0:
                            resultat //= perm[i + 1]
                    if resultat == self.nombre:
                        return True  # nombre atteignable
                except ZeroDivisionError:
                    continue
        return False 
    
    def calcule_point(self):
        meilleure_diff = 0
        meilleur_joueurs = []
        nombre_exact = False
        joueur_nb = 1
        if self.est_trouvable():
            for joueur, solutions in self.solutions.items():
                if solutions :
                    resultat = solutions[-1]
                    diff = abs(self.nombre - resultat)
                    if diff == 0:  
                        joueur.ajout_score(10)
                        nombre_exact = True
                        break
                    elif joueur_nb == 1:
                        meilleure_diff = diff
                        meilleur_joueurs.append(joueur)
                    elif diff < meilleure_diff:
                        meilleure_diff = diff
                        meilleur_joueurs=[]
                        meilleur_joueurs.append(joueur)
                    elif diff == meilleure_diff :
                        meilleur_joueurs.append(joueur)
                    joueur_nb += 1
            if not nombre_exact :
                for joueur in meilleur_joueurs :
                    joueur.ajout_score(7)
        else:
            for joueur, solutions in self.solutions.items():
                if solutions :
                    resultat = solutions[-1]
                    diff = abs(self.nombre - resultat)
                    if joueur_nb == 1:
                        meilleure_diff = diff
                        meilleur_joueurs.append(joueur)
                    elif diff < meilleure_diff:
                        meilleure_diff = diff
                        meilleur_joueurs=[]
                        meilleur_joueurs.append(joueur)
                    elif diff == meilleure_diff :
                        meilleur_joueurs.append(joueur)
                    joueur_nb += 1
            if not nombre_exact :
                for joueur in meilleur_joueurs :
                    joueur.ajout_score(7)
    
    def nouvelle_manche(self):
        nombres_disponibles = [i for i in range(1, 11)] * 2 + [25, 50, 75, 100]
        self.listeNombre = random.sample(nombres_disponibles, 6)
        self.nombre = random.randint(101, 999)
        self.solutions = {}
    
    def reinitialiser_jeu(self):
        self.nouvelle_manche()
        for joueur in self.joueurs:
            joueur.reset()
    
    def scores(self):
        scores_finaux = {}
        for joueur in self.joueurs:
            scores_finaux[joueur.nom_joueur()] = joueur.score_joueur()
        return scores_finaux