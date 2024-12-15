class Joueur:
    def __init__(self, nom):
        self.nom = nom
        self.main = [] 
        self.score = 0
    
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
        else:
            raise ValueError("L'entrée doit être une liste de lettres ou chaine de caractère.")

    def AfficherMain(self):
        print("Votre main est : ",self.main)
        return self.main
    
    