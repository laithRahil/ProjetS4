


import argparse
import logging
import random
from collections import Counter
from itertools import chain
from string import ascii_uppercase
from flask import Flask, render_template
from flask_socketio import SocketIO, emit
from collections import Counter



DOWN, ACROSS = 'down', 'across'
BLANK_CHAR = '.'


def extract_words_from_grid(grid):
    word_list = []

    # Extraire les mots horizontaux
    for y, row in enumerate(grid):
        current_word = []
        start_x = 0
        for x, char in enumerate(row):
            if char != BLANK_CHAR:
                if not current_word:
                    start_x = x  # Début d'un nouveau mot
                current_word.append(char)
            elif current_word:
                if len(current_word) > 1:  # S'assurer que le mot a au moins deux lettres
                    word_list.append((''.join(current_word), start_x, y, ACROSS))
                current_word = []  # Réinitialiser le mot actuel après l'avoir enregistré
        if current_word and len(current_word) > 1:  # Vérifier si un mot se termine à la fin de la ligne
            word_list.append((''.join(current_word), start_x, y, ACROSS))

    # Extraire les mots verticaux
    for x in range(len(grid[0])):  # Supposer que toutes les lignes ont la même longueur
        current_word = []
        start_y = 0
        for y in range(len(grid)):
            char = grid[y][x]
            if char != BLANK_CHAR:
                if not current_word:
                    start_y = y  # Début d'un nouveau mot
                current_word.append(char)
            elif current_word:
                if len(current_word) > 1:  # S'assurer que le mot a au moins deux lettres
                    word_list.append((''.join(current_word), x, start_y, DOWN))
                current_word = []
        if current_word and len(current_word) > 1:  # Vérifier si un mot se termine à la fin de la colonne
            word_list.append((''.join(current_word), x, start_y, DOWN))

    return word_list

# Exemple d'utilisation
grid = [
    ['.', '.', '.', '.', '.', '.', 'C', '.', '.', '.', '.', '.', '.', '.', '.'],
    ['.', '.', '.', '.', '.', '.', 'H', '.', '.', '.', '.', '.', '.', '.', '.'],
    ['A', 'L', 'A', 'N', 'G', 'U', 'I', 'S', 'S', 'E', 'M', 'E', 'N', 'T', 'S'],
    ['.', '.', '.', '.', '.', '.', 'M', '.', '.', '.', '.', '.', '.', '.', '.'],
    ['.', '.', '.', '.', '.', 'V', 'I', 'F', '.', '.', '.', '.', '.', '.', '.'],
    ['.', '.', '.', '.', '.', '.', 'Q', '.', '.', '.', '.', '.', '.', '.', '.'],
    ['.', '.', '.', '.', '.', 'V', 'U', '.', '.', '.', '.', '.', '.', '.', '.'],
    ['.', '.', '.', '.', '.', '.', 'E', '.', '.', '.', '.', '.', '.', '.', '.']
]

word_list = extract_words_from_grid(grid)
print(word_list)
