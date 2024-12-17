import random


class Tableau:
    def __init__(self):
        self.colonnes = [[] for _ in range(5)]  # Initialiser 5 colonnes vides
        self.pioche = self.GenererPioche()    # Générer les lettres de la pioche  
    
    def AjouterLettre(self, lettre, colonne, index):
        if (colonne >= 0 and colonne < len(self.colonnes)) and (index >= 0 and index < len(self.colonnes[colonne])):
            self.colonnes[colonne].insert(index,[lettre])
        else:
            raise ValueError("Colonne invalide. Doit être entre 0 et 4.")
    
    def initColonne(self):
        for i in  range (5):
            lettre=self.pioche.pop()
            self.colonnes[i].append(lettre)
        return self.colonnes
    
    def GenererPioche(self):
        valeurLettre = [5, 6, 8, 10, 19, 21, 22, 23, 28, 29, 30, 33, 36, 39, 42, 44, 45, 48, 52, 55, 58, 60, 61, 62, 63, 64]
        alphabet = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
        
        pioche = []
        for _ in range(64):
            nombreAleatoire = random.randint(1, valeurLettre[-1])
            for i in range(len(valeurLettre)):
                if nombreAleatoire <= valeurLettre[i]:
                    pioche.append(alphabet[i])
                    break
        return pioche
    
    def RecouvrirLettre(self, colonne, index, nouvelle_lettre):
        if colonne >= 0 and colonne < len(self.colonnes):
            if index >= 0 and index < len(self.colonnes[colonne]):
                ancienne_lettre = self.colonnes[colonne][index]
                if ancienne_lettre != nouvelle_lettre:
                    self.colonnes[colonne][index] = nouvelle_lettre
                else:
                    raise ValueError("Impossible de recouvrir une lettre identique.")
            else:
                raise ValueError("Index invalide dans la colonne.")
        else:
            raise ValueError("Colonne invalide. Doit être entre 0 et 4.")
    
    def AfficherTableau(self):
        i = 1
        for colonne in (self.colonnes):
            print(f"Colonne {i} : {colonne}")
            i += 1
    
    def ValiderMot(self, mot):
        from serveur import dansDictionnaire
        return dansDictionnaire(mot)
    
    def PiocherLettre(self):
        if self.pioche:  # Vérifie que la pioche n'est pas vide
            return self.pioche.pop()
        else:
            raise ValueError("La pioche est vide.")
    
    def SupprimerLettre(self, colonne, index):
        if colonne >= 0 and colonne < len(self.colonnes):
            if index >= 0 and index < len(self.colonnes[colonne]): 
                return self.colonnes[colonne].pop(index)  # Supprime et retourne la lettre
            else:
                raise ValueError("Index invalide dans la colonne.")
        else:
            raise ValueError("Colonne invalide. Doit être entre 0 et 4.")

    def ValiderMotDansColonne(self, colonne):
        if colonne >= 0 and colonne < len(self.colonnes):
            # Convertir les lettres de la ligne en une chaîne
            mot = "".join(self.colonnes[colonne])
            # Vérifier si le mot est dans le dictionnaire
            from serveur import dansDictionnaire
            return dansDictionnaire(mot)
            
        else:
            raise ValueError("Colonne invalide. Doit être entre 0 et 4.")
    
    def ReinitialiserTableau(self):
        # Vider les colonnes du tableau
        self.colonnes = [[] for _ in range(5)]
        # Générer une nouvelle pioche
        self.pioche = self.GenererPioche()
        print("Le tableau a été réinitialisé : colonnes vidées et nouvelle pioche générée.")

    def AjouterColone(self):
        self.colonnes.append([])


# # Créer une instance de Tableau
# tableau = Tableau()

# print("\nTest 1 : Mot valide")
# mot_valide = "POMME"
# print(f"Mot '{mot_valide}' valide : {tableau.ValiderMot(mot_valide)}")  # Résultat attendu : True


# # 1. Test d'initialisation
# print("Test 1: Initialisation")
# print("Colonnes (devraient être vides) :")
# tableau.AfficherTableau()  # Toutes les colonnes doivent être vides
# print(f"Nombre de lettres dans la pioche : {len(tableau.pioche)}")  # Doit afficher 100

# # 2. Test de AjouterLettre
# print("\nTest 2: AjouterLettre")
# tableau.AjouterLettre('A', 0)  # Ajoute 'A' à la colonne 0
# tableau.AjouterLettre('B', 1)  # Ajoute 'B' à la colonne 1
# tableau.AfficherTableau()  # Vérifie que les lettres ont été ajoutées

# # 3. Test de RecouvrirLettre
# print("\nTest 3: RecouvrirLettre")
# tableau.RecouvrirLettre(0, 0, 'C')  # Remplace 'A' par 'C' dans la colonne 0
# tableau.AfficherTableau()  # Vérifie que 'C' remplace 'A'

# try:
#     tableau.RecouvrirLettre(0, 0, 'C')  # Essaye de recouvrir par la même lettre
# except ValueError as e:
#     print(f"Erreur attendue : {e}")

# # 4. Test de PiocherLettre
# print("\nTest 4: PiocherLettre")
# lettre_piochée = tableau.PiocherLettre()  # Pioche une lettre
# print(f"Lettre piochée : {lettre_piochée}")
# print(f"Nombre de lettres restantes dans la pioche : {len(tableau.pioche)}")  # Doit être 99

# try:
#     tableau.pioche = []  # Vide la pioche
#     tableau.PiocherLettre()  # Devrait lever une erreur
# except ValueError as e:
#     print(f"Erreur attendue : {e}")

# # 5. Test de SupprimerLettre
# print("\nTest 5: SupprimerLettre")
# tableau.AjouterLettre('D', 2)  # Ajoute 'D' dans la colonne 2
# lettre_supprimee = tableau.SupprimerLettre(2, 0)  # Supprime 'D' de la colonne 2
# print(f"Lettre supprimée : {lettre_supprimee}")
# tableau.AfficherTableau()  # Vérifie que la colonne 2 est vide

# try:
#     tableau.SupprimerLettre(2, 0)  # Essaye de supprimer une lettre inexistante
# except ValueError as e:
#     print(f"Erreur attendue : {e}")

# # 6. Test de ValiderMotDansColonne
# print("\nTest 6: ValiderMotDansColonne")
# # Ajoute des lettres pour former un mot dans la colonne 3
# tableau.AjouterLettre('H', 3)
# tableau.AjouterLettre('E', 3)
# tableau.AjouterLettre('L', 3)
# tableau.AjouterLettre('L', 3)
# tableau.AjouterLettre('O', 3)
# tableau.AfficherTableau()

# # Valide un mot formé dans la colonne 3
# if tableau.ValiderMotDansColonne(3):
#     print("Le mot dans la colonne 3 est valide.")
# else:
#     print("Le mot dans la colonne 3 est invalide.")

