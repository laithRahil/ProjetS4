#!/usr/bin/env python3

'''Solveur de Bananagrams.'''
import os
import argparse
import logging
import random
from collections import Counter
from itertools import chain
from string import ascii_uppercase


BAS, DROITE = 'bas', 'droite'
CARACTERE_VIDE = '.'


class GrilleDeMots:
    '''Représente une grille de lettres et de cases vides.'''

    def __init__(self, mots_grille=()):
        self._mots_grille = list(mots_grille)

    @property
    def est_vide(self):
        '''Indique si la grille contient des lettres.'''
        return not self._mots_grille

    @property
    def mots(self):
        '''Liste des mots disposés sur cette grille.'''
        return [mot for mot, _, _, _ in self._mots_grille]

    def inserer_mot(self, mot, x, y, direction):
        '''Insère un mot à la position donnée en vérifiant les conflits.'''
        for i, caractere in enumerate(mot):
            existant = self.lettre(x + i if direction == DROITE else x,
                                y + i if direction == BAS else y)
            if existant and existant != caractere:
                raise ValueError(f'Conflit avec le mot {mot} au caractère {i} : {existant}')
        self._mots_grille.append((mot, x, y, direction))

    def retirer_mot(self, x, y, direction, mot):
        '''Retire un mot de la grille.'''
        self._mots_grille.remove((mot, x, y, direction))

    def copier(self):
        '''Retourne une copie profonde de la grille.'''
        return GrilleDeMots(self._mots_grille)

    def lettre(self, x, y):
        '''Récupère la lettre à la position donnée sur la grille.'''
        for mot, mot_x, mot_y, direction in self._mots_grille:
            if x == mot_x and direction == BAS:
                coord_mot = y - mot_y
            elif y == mot_y and direction == DROITE:
                coord_mot = x - mot_x
            else:
                continue
            if 0 <= coord_mot < len(mot):
                return mot[coord_mot]
        return None

    def lettres(self, x, y, longueur, direction):
        '''Obtient toutes les lettres (et espaces vides) sur le segment de ligne donné.'''
        if direction == DROITE:
            for i in range(longueur):
                yield self.lettre(x + i, y)
        elif direction == BAS:
            for i in range(longueur):
                yield self.lettre(x, y + i)
        else:
            raise ValueError(direction)

    def boite_englobante(self):
        '''Calcule la boîte englobante de la grille.'''
        min_x = min((x for _, x, _, _ in self._mots_grille), default=0)
        min_y = min((y for _, _, y, _ in self._mots_grille), default=0)
        max_x = max((x + len(mot) if direction == DROITE else x + 1
                    for mot, x, _, direction in self._mots_grille), default=0)
        max_y = max((y + len(mot) if direction == BAS else y + 1
                    for mot, _, y, direction in self._mots_grille), default=0)
        return min_x, min_y, max_x - min_x, max_y - min_y

    def __str__(self):
        '''Retourne une représentation imprimable de la grille.'''
        min_x, min_y, largeur, hauteur = self.boite_englobante()
        grille = [[CARACTERE_VIDE] * largeur for _ in range(hauteur)]

        for mot, x, y, direction in self._mots_grille:
            if direction == DROITE:
                grille[y-min_y][x-min_x:x-min_x+len(mot)] = list(mot)
            elif direction == BAS:
                for i, caractere in enumerate(mot):
                    grille[y-min_y+i][x-min_x] = caractere
            else:
                raise ValueError(direction)

        return '\n'.join(map(''.join, grille))

    def lettres_accessibles(self):
        '''Génère des lettres non complètement entourées par d'autres.'''
        min_x, min_y, largeur, hauteur = self.boite_englobante()
        for x in range(min_x, min_x + largeur):
            for y in range(min_y, min_y + hauteur):
                lettre_ici = self.lettre(x, y)
                if not lettre_ici:
                    continue
                if not self.lettre(x - 1, y) or not self.lettre(x + 1, y):
                    yield lettre_ici, x, y, DROITE
                if not self.lettre(x, y - 1) or not self.lettre(x, y + 1):
                    yield lettre_ici, x, y, BAS

    def tous_mots(self):
        '''Tous les mots disposés sur la grille, y compris ceux formés accidentellement.'''
        def colonnes(grille):
            for i in range(min(map(len, grille))):
                yield ''.join(ligne[i] for ligne in grille)
        def mots(ligne_ou_colonne):
            return filter(lambda w: len(w) > 1, ligne_ou_colonne.split(CARACTERE_VIDE))

        grille = str(self).split('\n')
        return chain(*map(mots, chain(grille, colonnes(grille))))

    def tous_mots_valides(self, liste_mots):
        '''Vérifie que tous les mots disposés sur la grille sont dans la liste de mots.'''
        return all(map(lambda w: w in liste_mots, self.tous_mots()))


def mots_les_plus_long_possibles(posseder_lettres, liste_mots):
    '''Renvoie la liste des mots qu'il est possible de former avec les lettres données.

    Cette fonction retourne ces mots triés par longueur en ordre décroissant (le plus long en premier).
    '''
    def est_formable(mot):
        return all(n <= posseder_lettres[l] for l, n in Counter(mot).items())
    return sorted(filter(est_formable, liste_mots), key=len, reverse=True)


def resoudre_grille(lettres):
    '''Génère des grilles en utilisant toutes les lettres données.

    Cette fonction renvoie toutes les grilles possibles en utilisant toutes les lettres données, en ne générant que des mots de la liste de mots fournie.
    '''
    from serveur import dicoListe
    liste_mots=dicoListe
    lettres = Counter(lettres)
    # Éliminer les mots impossibles dès le début, pour ne pas les vérifier à chaque itération.
    liste_mots2 = mots_les_plus_long_possibles(lettres, liste_mots)
    logging.info('la liste de mots contient %s mots', len(liste_mots2))

    def etape_resoudre_grille(grille, lettres_restantes):
        '''Résout une grille partiellement complétée.

        C'est une fonction récursive qui prend une grille partiellement complétée et un compteur de lettres restantes à utiliser, et essaie de compléter la grille.

        Cela fait quelque chose comme une recherche en profondeur sur les dispositions possibles des mots.
        '''
        if not lettres_restantes:
            # Nous avons fini ! Aucune lettre restante, retourne cette grille si elle est valide.
            logging.debug('plus de lettres restantes, grille terminée !')
            # Vérifier que la grille contient uniquement des mots valides.
            if grille.tous_mots_valides(liste_mots2):
                return  grille
            else:
                    return None
            return

        if grille.est_vide:
            # Cas initial dégénéré.
            # Commencez la grille en disposant le premier mot.
            #lettre restantes est un counter
            for mot in mots_les_plus_long_possibles(lettres_restantes, liste_mots2):
                cette_grille = grille.copier()
                cette_grille.inserer_mot(mot, 0, 0, DROITE)
                logging.debug('commence avec le mot restant le plus long %s', mot)
                resultat= etape_resoudre_grille(cette_grille, lettres_restantes - Counter(mot))
                if resultat is not None :
                    return resultat
            return None

        # Parcourir les lettres que nous pouvons utiliser pour former plus de mots, et essayer d'étendre
        # la grille en utilisant les lettres restantes.
        for lettre, x, y, direction_accessible in grille.lettres_accessibles():
            logging.debug('peut atteindre %s (%s), essayant de trouver des mots utiles',
                          lettre, direction_accessible)
            lettres_utilisables = lettres_restantes + Counter(lettre)
            for mot in mots_les_plus_long_possibles(lettres_utilisables, liste_mots2):
                logging.debug('peut former "%s"', mot)
                if lettre not in mot:
                    # Besoin de le connecter à la grille existante quelque part -- si
                    # nous n'utilisons pas la lettre de connexion, nous ne pouvons pas le connecter
                    # à la grille existante.
                    logging.debug("ignore %s car il ne contient pas %s",
                                  mot, lettre)
                    continue

                cette_grille = grille.copier()
                #.index retourn la premiere occurence de letre dans mot
                indices_dans_mot = [mot.index(lettre)]
                for _ in range(mot.count(lettre) - 1):
                    prochain_index = mot.index(lettre, indices_dans_mot[-1] + 1)
                    indices_dans_mot.append(prochain_index)

                # Si la lettre de connexion se produit plusieurs fois dans le mot
                # choisi, il y a plusieurs façons de le connecter à la grille existante. Essayons toutes.
                if direction_accessible == BAS:
                    coordonnees_possibles = [(x, y - i) for i in indices_dans_mot]
                elif direction_accessible == DROITE:
                    coordonnees_possibles = [(x - i, y) for i in indices_dans_mot]
                else:
                    raise ValueError(direction_accessible)

                for new_x, new_y in coordonnees_possibles:
                    # Découvrir quelles lettres existent déjà à la bonne place,
                    # et s'assurer que nous ne les retirons pas du tas de
                    # lettres à utiliser.
                    lettres_existantes = cette_grille.lettres(
                        new_x, new_y, len(mot), direction_accessible)
                    recouvrement = [car for i, car in enumerate(lettres_existantes)
                                    if car and car == mot[i]]
                    logging.debug('%s existe dans la grille, suppression',
                                  ' '.join(recouvrement))
                    lettres_utilisees = Counter(mot) - Counter(recouvrement)
                    logging.debug('lettres réellement utilisées : %s', lettres_utilisees)
                    if not lettres_utilisees:
                        logging.debug("%s existe déjà ici sur la grille")
                        continue
                    try:
                        # Cela lancera une ValueError si nous passons un direction_accessible invalide, mais nous avons vérifié juste au-dessus de cette boucle.
                        cette_grille.inserer_mot(mot, new_x, new_y, direction_accessible)
                    except ValueError:
                        logging.debug("%s est en conflit avec la grille existante", mot)
                        continue

                    if not lettres_utilisees:
                        # Si nous plaçons (une partie d') un mot existant au même
                        # endroit sur la grille, cela ne causerait pas d'erreur ci-dessus
                        # mais nous appellerions etape_resoudre_grille à nouveau avec
                        # exactement les mêmes arguments, provoquant une boucle infinie.
                        logging.debug('%s existe déjà ici', mot)
                        continue

                    logging.debug('peut insérer "%s"', mot)
                    resultat= etape_resoudre_grille(cette_grille, lettres_restantes - lettres_utilisees)
                    if resultat is not  None :
                            return resultat
                    continue
        
        return None               

    return etape_resoudre_grille(GrilleDeMots(), lettres)



def analyser_arguments():
    '''Analyse les arguments de la ligne de commande.'''
    analyseur = argparse.ArgumentParser(description=__doc__)
    analyseur.add_argument('liste_mots',
                        type=argparse.FileType('r'),
                        )
    analyseur.add_argument('lettres',  nargs='?',
                        default=''.join(random.choices(ascii_uppercase, k=11)),
                        help='lettres à placer (par défaut : 11 lettres aléatoires)')
    return analyseur.parse_args()


def main(args):
    '''Point d'entrée principal.'''
    logging.basicConfig(level=logging.INFO)
    liste_mots = list(map(str.strip, args.liste_mots))
    logging.info('utilisation des lettres : %s', args.lettres)

    grille = resoudre_grille(args.lettres, liste_mots)
    if grille is not None:
        mots = ', '.join(grille.tous_mots())
        print(f'grille trouvée : ({mots})', grille, '-' * 80, sep='\n')
    else:
        print("Aucune grille valide trouvée.")


if __name__ == '__main__':
    main(analyser_arguments())


