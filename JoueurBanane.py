class JoueurBanane:
    def __init__(self, sid):
        self.sid = sid
        self.lettres = []

    def ajout_lettres(self, nouvelle_lettres):
        self.lettres.extend(nouvelle_lettres)

    def enlever_lettre(self, lettre):
        if lettre in self.lettres:
            self.lettres.remove(lettre)

    def plus_de_lettres(self):
        return len(self.lettres) == 0
