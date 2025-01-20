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

            # initialiser une pile pour suivre les resultats intermediaires
            pile_resultats = [perm[0]]

            for ops in product(operations, repeat=len(perm) - 1):  # generer toutes les combinaisons d'operations
                try:
                    # reinitialiser la pile avec le premier element de la permutation
                    pile_resultats = [perm[0]]
                    expression = str(perm[0])
                    
                    for i, op in enumerate(ops):
                        gauche = pile_resultats.pop()  # recuperer le dernier resultat stocker
                        droite = perm[i + 1]  # le prochain nombre de la permutation

                        if op == '+':
                            res = gauche + droite
                        elif op == '-':
                            res = gauche - droite
                        elif op == '*':
                            res = gauche * droite
                        elif op == '//' and droite != 0:
                            res = gauche // droite
                        else:
                            raise ZeroDivisionError("Division par zero detectee")

                        # stocker le resultat intermediaire dans la pile
                        pile_resultats.append(res)
                        expression += f" {op} {droite}"

                    # verifier si le resultat final correspond au nombre a trouver
                    if pile_resultats[-1] == self.nombre:
                        print(f"operations: {ops}")  # affiche uniquement les operations correctes
                        print(f"pile initiale: {[perm[0]]}")  # affiche la pile initiale
                        for i, op in enumerate(ops):
                            print(f"operation appliquer: {expression.split()[i * 2]} {op} {perm[i + 1]}")
                            operation = str(expression.split()[i * 2]) + str(op) + str(perm[i + 1])
                            print("resultat de l'operation :","(",eval(operation),")")

                        print(f"resultats finale : {pile_resultats}")  
                        print(f"solution trouvee: {expression} = {pile_resultats[-1]}")
                        return True
                    
                except ZeroDivisionError:
                    continue
        # si aucune solution n'est trouvee
        print("Aucune solution trouvee")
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
        self.solutions = {joueur: [] for joueur in self.joueurs}
    
    def reinitialiser_jeu(self):
        self.nouvelle_manche()
        for joueur in self.joueurs:
            joueur.reset()
    
    def scores(self):
        scores_finaux = {}
        for joueur in self.joueurs:
            scores_finaux[joueur.nom_joueur()] = joueur.score_joueur()
        return scores_finaux