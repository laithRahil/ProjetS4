class Joueur:
    def __init__(self, nom,sid ):
        self.nom = nom
        self.main = [] 
        self.score = 0
        self.sid =sid
    
    def AjouterLettre(self, liste_lettres):
        if isinstance(liste_lettres, str):  # Si c'est une chaîne, la convertir en liste
            self.main.extend(list(liste_lettres))
        elif isinstance(liste_lettres, list):  # vérifie que l'entrée est une liste
            self.main.extend(liste_lettres)  
        else:
            raise ValueError("L'entrée doit être une liste de lettres ou chaine de caractère.")

    def RetirerLettres(self, liste_lettres):
        main_joueur = self.main
        if isinstance(liste_lettres, list) or isinstance(liste_lettres, str):
            if isinstance(liste_lettres, str): # Si c'est une chaîne, la convertir en liste
                liste_lettres = list(liste_lettres)
            for lettre in liste_lettres:
                if lettre in main_joueur:
                    main_joueur.remove(lettre)
                    break
                    
        else:
            raise ValueError("L'entrée doit être une liste de lettres ou chaine de caractère.")

    def AfficherMain(self):
        print("Votre main est : ",self.main)
        return self.main
    
    def AjoutPoints(self):
        voyelles = ['A', 'E', 'I', 'O', 'U', 'Y']
        nbPoint = 0
        nbConsonnes = 0
        nbVoyelles = 0
        #nbCarteAction (ajouter phase 3)
        
        if len(self.main) == 0:
            return
        else:
            for lettres in self.main:
                if lettres in voyelles:
                    nbVoyelles += 1
                else:
                    nbConsonnes += 1
        nbPoint = (3 * nbConsonnes) + (5 * nbVoyelles)
        self.score += nbPoint

    def PeutJouerMot(self,mot):
        from serveur import dansDictionnaire
        return dansDictionnaire(mot)
        
        # for lettre in lettres_mot:
        #     if lettre not in self.main:
        #         pas_dans_main += 1
        # if pas_dans_main > 0:
        #     return False
        # else:
        #     return True
    
    def JouerMot(self,mot):
        if self.PeutJouerMot(mot):
            self.RetirerLettres(list(mot))
        else:
            print(f"Vous ne pouver pas jouer le mot '{mot}'.")
    
    def PiocherLettre(self,lettre):
        self.AjouterLettre(lettre)