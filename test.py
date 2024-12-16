from Partie import Partie
from Tableau import Tableau
from Joueur import Joueur


def test_tableau():
    print("\n=== Test de la classe Tableau ===")
    tableau = Tableau()

    # Test 1 : Initialisation
    print("\nTest 1 : Initialisation")
    tableau.AfficherTableau()
    print(f"Nombre de lettres dans la pioche : {len(tableau.pioche)}")

    # Test 2 : AjouterLettre
    print("\nTest 2 : AjouterLettre")
    tableau.AjouterLettre('A', 0)
    tableau.AjouterLettre('B', 1)
    tableau.AfficherTableau()

    # Test 3 : RecouvrirLettre
    print("\nTest 3 : RecouvrirLettre")
    tableau.RecouvrirLettre(0, 0, 'C')
    tableau.AfficherTableau()

    # Test 4 : PiocherLettre
    print("\nTest 4 : PiocherLettre")
    lettre = tableau.PiocherLettre()
    print(f"Lettre piochée : {lettre}")
    print(f"Nombre de lettres restantes dans la pioche : {len(tableau.pioche)}")

    # Test 5 : SupprimerLettre
    print("\nTest 5 : SupprimerLettre")
    tableau.AjouterLettre('D', 2)
    tableau.SupprimerLettre(2, 0)
    tableau.AfficherTableau()

    # Test 6 : ValiderMotDansColonne
    print("\nTest 6 : ValiderMotDansColonne")
    tableau.AjouterLettre('H', 3)
    tableau.AjouterLettre('E', 3)
    tableau.AjouterLettre('L', 3)
    tableau.AjouterLettre('L', 3)
    tableau.AjouterLettre('O', 3)
    tableau.AfficherTableau()
    print(f"Mot dans la colonne 3 valide : {tableau.ValiderMotDansColonne(3)}")

    # Test 7 : ReinitialiserTableau
    print("\nTest 7 : ReinitialiserTableau")
    tableau.ReinitialiserTableau()
    tableau.AfficherTableau()


def test_joueur():
    print("\n=== Test de la classe Joueur ===")
    joueur = Joueur("Alice")

    # Test 1 : Initialisation
    print("\nTest 1 : Initialisation")
    print(f"Nom : {joueur.nom}, Score : {joueur.score}, Main : {joueur.main}")

    # Test 2 : AjouterLettre
    print("\nTest 2 : AjouterLettre")
    joueur.AjouterLettre(['A', 'B', 'C'])
    joueur.AfficherMain()

    # Test 3 : RetirerLettres
    print("\nTest 3 : RetirerLettres")
    joueur.RetirerLettres(['A', 'B'])
    joueur.AfficherMain()

    # Test 4 : AjoutPoints
    print("\nTest 4 : AjoutPoints")
    joueur.AjouterLettre(['A', 'E', 'F', 'G'])
    joueur.AjoutPoints()
    print(f"Score après ajout des points : {joueur.score}")

    # Test 5 : PeutJouerMot
    print("\nTest 5 : PeutJouerMot")
    print(f"Peut jouer 'AFG' : {joueur.PeutJouerMot('AFG')}")
    print(f"Peut jouer 'XYZ' : {joueur.PeutJouerMot('XYZ')}")

    # Test 6 : JouerMot
    print("\nTest 6 : JouerMot")
    joueur.JouerMot("AFG")
    joueur.AfficherMain()


def test_partie():
    print("\n=== Test de la classe Partie ===")
    partie = Partie(["Alice", "Bob", "Charlie"])

    # Test 1 : Initialisation
    print("\nTest 1 : Initialisation")
    print(f"Joueurs : {[joueur.nom for joueur in partie.joueurs]}")
    print(f"Tour actuel : {partie.tour_actuel}")

    # Test 2 : DemarrerJeu
    print("\nTest 2 : DemarrerJeu")
    partie.DemarrerJeu()
    for joueur in partie.joueurs:
        print(f"{joueur.nom} : {joueur.main}")

    # Test 3 : JoueurActuel
    print("\nTest 3 : JoueurActuel")
    print(f"Joueur actuel : {partie.JoueurActuel().nom}")

    # Test 4 : PasserTour
    print("\nTest 4 : PasserTour")
    partie.PasserTour()
    print(f"Joueur actuel après passage : {partie.JoueurActuel().nom}")

    # Test 5 : ValiderManche
    print("\nTest 5 : ValiderManche")
    manche_terminee = partie.ValiderManche()
    print(f"Fin de la manche : {manche_terminee}")

    # Test 6 : FinPartie
    print("\nTest 6 : FinPartie")
    partie.joueurs[0].score = 50  # Simuler qu'un joueur atteint le score limite
    gagnants = []
    partie_terminee = partie.FinPartie(gagnants)
    print(f"Partie terminée : {partie_terminee}")
    if partie_terminee:
        print(f"Gagnant(s) : {[gagnant.nom for gagnant in gagnants]}")


if __name__ == "__main__":
    test_tableau()
    test_joueur()
    test_partie()
