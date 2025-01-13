import os

def charger_donnees(fichier):
    """ Load data from a dictionary file into a list. """
    liste_donnees = []
    with open(fichier, 'r') as file:
        for line in file:
            liste_donnees.append(line.strip())
    return liste_donnees

dictionnaire_dir = os.path.dirname(os.path.abspath(__file__))
FichierDictionnaire = os.path.join(dictionnaire_dir, "dictionnaire.txt")
dicoListe = charger_donnees(FichierDictionnaire)

def recherche_dichotomique(liste, valeur):
    """ Perform a binary search to determine if a word is in the sorted list. """
    debut, fin = 0, len(liste) - 1
    while debut <= fin:
        milieu = (debut + fin) // 2
        if liste[milieu] < valeur:
            debut = milieu + 1
        elif liste[milieu] > valeur:
            fin = milieu - 1
        else:
            return True
    return False

def dansDictionnaire(mot):
    index = recherche_dichotomique(dicoListe,mot[0])
    # print(type(index))
    milieu = index
    while index < len(dicoListe) and dicoListe[index][0] == mot[0]:
        if dicoListe[index] == mot:
            return True
        index += 1
    index = milieu - 1
    while index >= 0 and dicoListe[index][0] == mot[0]:
        if dicoListe[index] == mot:
            return True
        index -= 1
    return False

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
                if dansDictionnaire(nouveauMot):
                    nouveaux_mots.append(nouveauMot)
                    print(f"Mot {nouveauMot} ajouté.")      
        tous_les_mots.extend(nouveaux_mots)  # Ajoute les nouveaux mots à la liste de tous les mots
        mots_actuels = nouveaux_mots  # Met à jour la liste des mots actuels pour la prochaine taille
    print(list(set(tous_les_mots)))
    return list(set(tous_les_mots))   #renvoi la liste sans doublons


def bananaSolver(tirage):
    """ Main function to solve the Banana Game by finding and placing the longest possible word in a matrix. """
    listeLettre = list(tirage)
    tailleMax = len(listeLettre)
    ListMot = genererMots(listeLettre, tailleMax)
    plusLongMot = max(ListMot, key=len, default="")
    print(plusLongMot)

    for lettre in plusLongMot:
        listeLettre.remove(lettre)
    
    tailleMatrice = max(25, len(plusLongMot) + 2)  # Ensure matrix can fit the word
    Matrice = [['.' for _ in range(tailleMatrice)] for _ in range(tailleMatrice)]

    if plusLongMot:
        start_index = (tailleMatrice - len(plusLongMot)) // 2
        mid_row = tailleMatrice // 2
        for i, lettre in enumerate(plusLongMot):
            Matrice[mid_row][start_index + i] = lettre

    return Matrice

def main():
    """ Main execution point of the script. """
    tirage = "lhdhakaiemaeale"
    matrice_resultante = bananaSolver(tirage)
    for ligne in matrice_resultante:
        print(' '.join(ligne))

if __name__ == "__main__":
    main()



