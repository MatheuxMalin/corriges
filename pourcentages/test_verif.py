"""Tests GIVEN / WHEN / THEN de verif.py.

Principe : chaque test recalcule la réponse, le piège et les étapes clés PAR UNE AUTRE MÉTHODE que verif.py
(évolutions appliquées une à une en euros, opération inverse, aller-retour sur 100 €…), puis les compare à ce
que la vidéo affiche. Si verif.py affichait un résultat faux, le test échouerait.

Lancer : python -m unittest -v
"""
import io
import re
import unittest
from contextlib import redirect_stdout
from fractions import Fraction as F

import verif

EXOS = {e["n"]: e for e in verif.tous()}


def appliquer(valeur, *taux_en_pourcent):
    """Applique des évolutions en euros, comme un élève : on calcule le pourcentage puis on ajoute ou retire."""
    for t in taux_en_pourcent:
        valeur = valeur + valeur * F(t) / 100
    return valeur


def piege(n, i=0):
    """Résultat faux affiché pour le i-ème piège de l'exercice n."""
    return EXOS[n]["pieges"][i]["resultat"]


class MiseEnForme(unittest.TestCase):
    def test_nombres_et_pourcentages(self):
        # GIVEN des fractions décimales ou non  WHEN on les écrit  THEN virgule française, vrai signe moins, « environ »
        self.assertEqual(verif.nombre(F(-5)), "−5")
        self.assertEqual(verif.nombre(F(5, 8)), "0,625")
        self.assertEqual(verif.fraction(F(3, 4)), "3/4")
        self.assertEqual(verif.environ(F(7, 3), 1), "environ 2,3")
        with self.assertRaises(ValueError):
            verif.pct(F(4, 3))
        self.assertEqual(verif.pct(F(4, 3), decimales=1, signe_plus=False), "environ 133,3 %")

    def test_euros(self):
        # GIVEN des montants  WHEN on les écrit  THEN centimes sur deux chiffres ; un montant non exact est refusé,
        # ou annoncé par « environ » si on le demande
        self.assertEqual(verif.euros(F(4320, 100)), "43,20 €")
        self.assertEqual(verif.euros(F(45)), "45 €")
        self.assertEqual(verif.euros(F(4375, 100)), "43,75 €")
        with self.assertRaises(ValueError):
            verif.euros(F(100, 3))
        self.assertEqual(verif.euros(F(100, 3), approche=True), "environ 33,33 €")

    def test_reciproque_garde_fous(self):
        # GIVEN un taux réciproque non décimal (+20 % -> −16,66… %) ou une baisse de 100 %
        # WHEN on construit l'exercice  THEN arrondi annoncé si demandé ; erreur claire pour −100 %
        e = verif.reciproque(99, "test", "Hausse de {0}", F(20, 100), decimales=1)
        self.assertEqual(e["reponse"], "environ −16,7 %")
        with self.assertRaises(ValueError):
            verif.reciproque(99, "test", "Baisse de {0}", F(-1))

    def test_preuves_ecrites_meme_sans_reconfigure(self):
        # GIVEN une sortie standard sans reconfigure (StringIO, comme dans certains outils)
        # WHEN on écrit les preuves  THEN pas d'erreur, et les 15 réponses sont affichées
        tampon = io.StringIO()
        with redirect_stdout(tampon):
            verif.ecrire_preuves()
        self.assertEqual(len(tampon.getvalue().strip().splitlines()), 15)


class Pourcentage(unittest.TestCase):
    def test_01(self):
        # GIVEN 30 % de 70  WHEN on calcule 70 × 30 ÷ 100 en entiers  THEN 21 ; piège 70 ÷ 30 = 2,33…
        self.assertEqual(F(70 * 30, 100), EXOS[1]["valeur"])
        self.assertEqual(EXOS[1]["reponse"], "21")
        self.assertEqual(piege(1), "environ 2,3")
        self.assertEqual(EXOS[1]["etapes"]["10 % de 70"], 7)

    def test_02(self):
        # GIVEN 12 % de 250  WHEN on vérifie réponse × 100 ÷ 12 = 250  THEN 30 ;
        # piège : 1 % pris pour 25 donne 25 + 2 × 25 = 75, plus que le quart de 250
        self.assertEqual(EXOS[2]["valeur"] * 100 / 12, 250)
        self.assertEqual(EXOS[2]["reponse"], "30")
        self.assertEqual(piege(2), "75")
        self.assertGreater(F(75), F(250, 4))
        self.assertEqual(EXOS[2]["etapes"]["1 % de 250"], F(5, 2))

    def test_03(self):
        # GIVEN 16 % de 25  WHEN on calcule l'autre sens, 25 % de 16  THEN 4 ; piège 16 × 25 = 400
        self.assertEqual(F(25, 100) * 16, EXOS[3]["valeur"])
        self.assertEqual(EXOS[3]["reponse"], "4")
        self.assertEqual(piege(3), str(16 * 25))

    def test_04(self):
        # GIVEN 18 élèves sur 24  WHEN on prend 75 % de 24  THEN 18 ; 18/24 = 3/4 ; piège au-dessus de 100 %
        self.assertEqual(F(24) * EXOS[4]["valeur"], 18)
        self.assertEqual(EXOS[4]["reponse"], "75 %")
        self.assertEqual(EXOS[4]["etapes"]["fraction simplifiée"], "3/4")
        self.assertEqual(EXOS[4]["etapes"]["simplifier par"], 6)
        self.assertEqual(piege(4), "environ 133,3 %")
        self.assertEqual(EXOS[4]["etapes"]["piège 24 ÷ 18 en %"], "environ 133,3 %")


class Coefficient(unittest.TestCase):
    def test_05(self):
        # GIVEN 100 €  WHEN on applique −35 % et +4 % en euros, puis les coefficients 1,3 et 0,92
        # THEN les coefficients et taux affichés redonnent les mêmes prix ; le piège 1,4 vaut +40 %
        a, b, c, d = EXOS[5]["valeur"]
        self.assertEqual(100 * a, appliquer(F(100), -35))
        self.assertEqual(100 * b, appliquer(F(100), 4))
        self.assertEqual(appliquer(F(100), c * 100), F(130))
        self.assertEqual(appliquer(F(100), d * 100), F(92))
        self.assertEqual(EXOS[5]["reponse"], "a) 0,65 ; b) 1,04 ; c) +30 % ; d) −8 %")
        self.assertEqual([piege(5, 0), piege(5, 1)], ["0,35", "1,4"])
        self.assertEqual(appliquer(F(100), 40), 140)
        self.assertEqual(EXOS[5]["etapes"]["piège 1,4 : évolution"], "+40 %")

    def test_06(self):
        # GIVEN 60 € et −25 %  WHEN on retire 25 € pour 100 €  THEN 45 € ; le piège est la remise, 15 €
        self.assertEqual(appliquer(F(60), -25), EXOS[6]["valeur"])
        self.assertEqual(EXOS[6]["reponse"], "45 €")
        self.assertEqual(piege(6), verif.euros(60 - appliquer(F(60), -25)))

    def test_07(self):
        # GIVEN 50 € -> 40 €  WHEN on applique le taux affiché à 50  THEN 40 ;
        # le piège −25 % appliqué à 50 ne redonne pas 40
        self.assertEqual(appliquer(F(50), EXOS[7]["valeur"] * 100), 40)
        self.assertEqual(EXOS[7]["reponse"], "−20 %")
        self.assertEqual(piege(7), "−25 %")
        self.assertNotEqual(appliquer(F(50), -25), 40)

    def test_08(self):
        # GIVEN 54 € après +20 %  WHEN on remonte la réponse de 20 %  THEN 54 € ;
        # le piège (54 baissé de 20 %), remonté de 20 %, ne redonne pas 54
        self.assertEqual(appliquer(EXOS[8]["valeur"], 20), 54)
        self.assertEqual(EXOS[8]["reponse"], "45 €")
        faux = appliquer(F(54), -20)
        self.assertEqual(piege(8), verif.euros(faux))
        self.assertNotEqual(appliquer(faux, 20), 54)


class Successives(unittest.TestCase):
    CAS = {9: (-30, -20), 10: (10, 10), 11: (50, -40), 12: (25, -20)}
    ATTENDU = {9: ("−44 %", "−50 %"), 10: ("+21 %", "+20 %"), 11: ("−10 %", "+10 %"), 12: ("0 %", "+5 %")}

    def test_09_a_12(self):
        # GIVEN 100 € et les évolutions de l'énoncé
        # WHEN on les applique une à une en euros
        # THEN le taux global affiché est l'écart avec 100 € ; le piège est la somme des taux ; les prix
        # intermédiaires et les montants dits (« on enlève 14 € ») sont ceux du calcul en euros
        for n, taux in self.CAS.items():
            with self.subTest(exercice=n):
                fin = appliquer(F(100), *taux)
                self.assertEqual((fin - 100) / 100, EXOS[n]["valeur"])
                self.assertEqual((EXOS[n]["reponse"], piege(n)), self.ATTENDU[n])
                prix = F(100)
                for i, t in enumerate(taux, 1):
                    nouveau = appliquer(prix, t)
                    self.assertEqual(EXOS[n]["etapes"][f"montant de l'évolution {i} sur 100 €"], nouveau - prix)
                    self.assertEqual(EXOS[n]["etapes"][f"prix sur 100 € après l'évolution {i}"], nouveau)
                    prix = nouveau

    def test_calculs_de_tete(self):
        # GIVEN les calculs « sans virgule » et les fractions dits dans la voix off
        # WHEN on les refait en entiers  THEN 7 × 8 = 56, 15 × 6 = 90, 5/4 × 4/5 = 1
        self.assertEqual(EXOS[9]["etapes"]["7 × 8"], 56)
        self.assertEqual(EXOS[11]["etapes"]["15 × 6"], 90)
        e12 = EXOS[12]["etapes"]
        self.assertEqual((e12["coefficient 1 en fraction"], e12["coefficient 2 en fraction"]), ("5/4", "4/5"))
        self.assertEqual(F(5, 4) * F(4, 5), 1)


class Reciproque(unittest.TestCase):
    CAS = {13: (60, "−37,5 %", "64 €"), 14: (-50, "+100 %", "75 €"), 15: (-75, "+300 %", "43,75 €")}

    def test_13_a_15(self):
        # GIVEN 100 € et l'évolution de l'énoncé
        # WHEN on applique ensuite le taux réciproque affiché
        # THEN on revient exactement à 100 € ; avec le même taux dans l'autre sens, on tombe sur le piège affiché
        for n, (t, attendu, faux) in self.CAS.items():
            with self.subTest(exercice=n):
                self.assertEqual(appliquer(F(100), t, EXOS[n]["valeur"] * 100), 100)
                self.assertEqual(EXOS[n]["reponse"], attendu)
                self.assertEqual(verif.euros(appliquer(F(100), t, -t)), faux)
                self.assertTrue(piege(n).startswith(faux))
                apres = appliquer(F(100), t)
                self.assertEqual(EXOS[n]["etapes"][f"prix sur 100 € après {verif.pct(F(t, 100))}"], apres)
                self.assertEqual(EXOS[n]["etapes"]["écart à combler sur 100 €"], 100 - apres)

    def test_13_fractions(self):
        # GIVEN 1 ÷ 1,6  WHEN on calcule 10/16 en entiers  THEN 5/8 = 0,625
        self.assertEqual(EXOS[13]["etapes"]["10/16 simplifié"], "5/8")
        self.assertEqual(F(10, 16), EXOS[13]["etapes"]["1 ÷ coefficient"])

    def test_15_trois_fois(self):
        # GIVEN 25 € après −75 %  WHEN on compte ce qui manque (75 €) en multiples de 25  THEN 3 fois, soit +300 %
        self.assertEqual(EXOS[15]["etapes"]["75 ÷ 25"], 3)


class Structure(unittest.TestCase):
    def test_structure(self):
        # GIVEN la liste  WHEN on compte  THEN 15 exercices en 4 blocs (4, 4, 4, 3), chacun avec piège et étapes
        self.assertEqual(sorted(EXOS), list(range(1, 16)))
        blocs = [e["bloc"] for e in EXOS.values()]
        self.assertEqual([blocs.count(b) for b in dict.fromkeys(blocs)], [4, 4, 4, 3])
        self.assertTrue(all(e["pieges"] and e["etapes"] for e in EXOS.values()))

    def test_aucun_tiret_comme_signe_moins(self):
        # GIVEN tout le texte sérialisé  WHEN on cherche un tiret du clavier devant un nombre, collé ou séparé
        # par une espace (« -20 », « - 20 »)  THEN aucun : seul le vrai signe moins « − » est utilisé
        texte = str([verif.serialiser(e) for e in EXOS.values()])
        self.assertIsNone(re.search(r"(?<![\w])-[\s  ]?\d", texte))


if __name__ == "__main__":
    unittest.main()
