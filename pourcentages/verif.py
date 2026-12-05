"""Vérification des 15 exercices de la vidéo « Pourcentages sans calculatrice ».

Exercices originaux, écrits pour la chaîne Matheux Malin : pourcentages, coefficient multiplicateur,
évolutions successives et évolution réciproque (de la troisième à la première). Aucun énoncé d'examen.

Pour chaque exercice, le programme calcule :
  - la réponse exacte (module fractions, jamais de nombre à virgule flottante : 0,1 n'est pas exact en binaire) ;
  - chaque étape intermédiaire dite dans la voix off ;
  - les erreurs fréquentes, avec le résultat faux qu'elles donnent (le « piège » expliqué dans la vidéo).

Les données de chaque énoncé sont saisies une seule fois : l'énoncé, les libellés d'étapes (« 10 % de 70 »,
« 54 ÷ 12 ») et les textes de pièges sont construits à partir de ces données, jamais retapés.

Usage : python verif.py  ->  preuves/exercices.json
"""
import json
import math
import os
import sys
from fractions import Fraction as F

# Le vrai signe moins (U+2212), comme au tableau, et non le tiret « - » du clavier.
MOINS = "−"


# --------------------------------------------------------------------------------------------------------------
# Mise en forme à la française, exacte
# --------------------------------------------------------------------------------------------------------------

def decimal_fini(f):
    """Vrai si la fraction a une écriture décimale finie (dénominateur irréductible fait de 2 et de 5 seulement)."""
    d = F(f).denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1


def nombre(f):
    """Fraction -> texte : écriture décimale exacte si elle existe (virgule française), sinon a/b.

    Calcul en entiers : on cherche k tel que f × 10^k soit entier, puis on place la virgule.
    """
    f = F(f)
    signe = MOINS if f < 0 else ""
    f = abs(f)
    if not decimal_fini(f):
        return f"{signe}{f.numerator}/{f.denominator}"
    k = 0
    while (f * 10**k).denominator != 1:
        k += 1
    chiffres = str(int(f * 10**k)).rjust(k + 1, "0")
    if k == 0:
        return signe + chiffres
    return f"{signe}{chiffres[:-k]},{chiffres[-k:]}"


def fraction(f):
    """Fraction -> 'a/b' même quand l'écriture décimale existe (« trois quarts » se dit 3/4, pas 0,75)."""
    f = F(f)
    if f.denominator == 1:
        return nombre(f)
    signe = MOINS if f < 0 else ""
    return f"{signe}{abs(f.numerator)}/{f.denominator}"


def arrondi(f, k):
    """Arrondi « comme à l'école » à k décimales (la moitié monte), contrairement à round() de Python."""
    f = F(f)
    signe = -1 if f < 0 else 1
    return signe * F(math.floor(abs(f) * 10**k + F(1, 2)), 10**k)


def environ(f, k):
    """Valeur non décimale -> 'environ 2,3' (arrondi à k décimales) ; valeur décimale -> écriture exacte."""
    if decimal_fini(f):
        return nombre(f)
    return f"environ {nombre(arrondi(f, k))}"


def pct(f, decimales=None, signe_plus=True):
    """Fraction (0,2 pour 20 %) -> '+20 %', '−44 %', 'environ +133,3 %'.

    Un pourcentage non décimal exige un arrondi explicite : le texte commence alors par « environ ».
    """
    v = F(f) * 100
    debut = ""
    if not decimal_fini(v):
        if decimales is None:
            raise ValueError(f"{v} % n'est pas décimal : préciser l'arrondi")
        v, debut = arrondi(v, decimales), "environ "
    plus = "+" if (signe_plus and v > 0) else ""
    return f"{debut}{plus}{nombre(v)} %"


def euros(f, approche=False):
    """Montant -> '45 €', '43,20 €', '43,75 €' (centimes sur deux chiffres, comme une étiquette).

    Un montant exact s'écrit exactement. S'il lui faut plus de deux décimales (33,333… €), on refuse, sauf
    approche=True : il est alors arrondi au centime et annoncé par « environ », comme dans pct().
    """
    f = F(f)
    exact = (f * 100).denominator == 1
    if not exact and not approche:
        raise ValueError(f"{f} € n'est pas un montant au centime : préciser approche=True")
    v = f if exact else arrondi(f, 2)
    texte = nombre(v)
    if "," in texte:
        entier, _, dec = texte.partition(",")
        texte = f"{entier},{dec.ljust(2, '0')}"
    return f"{'' if exact else 'environ '}{texte} €"


def evolution(t):
    """Taux -> texte d'une opération : '+ 20 %' ou '− 40 %' (pour écrire « +50 % − 40 % »)."""
    return f"{'+' if t > 0 else MOINS} {pct(abs(F(t)), signe_plus=False)}"


def ex(n, bloc, enonce, reponse, valeur, etapes, pieges):
    """Un exercice tel que la vidéo l'affiche et le dit.

    reponse : texte affiché ; valeur : résultat calculé ; etapes : {étape dite dans la voix off : valeur exacte
    ou texte} ; pieges : [(erreur fréquente, résultat faux)].
    """
    return {"n": n, "bloc": bloc, "enonce": enonce, "reponse": reponse, "valeur": valeur, "etapes": etapes,
            "pieges": [{"erreur": e, "resultat": r} for e, r in pieges]}


def coef(t):
    """Taux d'évolution (−0,35 pour une baisse de 35 %) -> coefficient multiplicateur 1 + t."""
    return 1 + F(t)


def p_(t):
    """Taux positif -> '30 %' (sans signe), pour les énoncés."""
    return pct(t, signe_plus=False)


# --------------------------------------------------------------------------------------------------------------
# Bloc 1 — Prendre un pourcentage (troisième)
# Principe : t % de A, c'est t/100 × A. Sans calculatrice, on part de 10 % (diviser par 10) et de 1 %.
# --------------------------------------------------------------------------------------------------------------

def bloc_pourcentage():
    """Exercices 1 à 4."""
    B = "Prendre un pourcentage"
    out = []

    # 1. 30 % de 70 : 10 % = 7, puis × 3.
    a, t = F(70), F(30, 100)
    dix = a / 10
    k = t * 10  # 30 % = 3 fois 10 %
    assert k.denominator == 1
    res = k * dix
    assert res == a * t
    n_piege = t * 100  # l'élève divise par 30
    out.append(ex(1, B, f"Calculer {p_(t)} de {nombre(a)}.", nombre(res), res,
                  {f"10 % de {nombre(a)}": dix, f"{nombre(k)} × {nombre(dix)}": res,
                   f"piège {nombre(a)} ÷ {nombre(n_piege)}": a / n_piege},
                  [(f"croire que {p_(t)} revient à diviser par {nombre(n_piege)} : {nombre(a)} ÷ {nombre(n_piege)}",
                    environ(a / n_piege, 1))]))

    # 2. 12 % de 250 : 10 % + 2 %, avec 1 % = diviser par 100.
    a, t = F(250), F(12, 100)
    dix, un = a / 10, a / 100
    reste = t * 100 - 10  # 12 % = 10 % + 2 %
    res = dix + reste * un
    assert res == a * t
    faux_un = a / 10  # erreur : prendre 1 % = diviser par 10
    faux = dix + reste * faux_un
    out.append(ex(2, B, f"Calculer {p_(t)} de {nombre(a)}.", nombre(res), res,
                  {f"10 % de {nombre(a)}": dix, f"1 % de {nombre(a)}": un,
                   f"{nombre(reste)} % de {nombre(a)}": reste * un, f"{nombre(dix)} + {nombre(reste * un)}": res,
                   f"le quart de {nombre(a)}": a / 4, f"piège 1 % = {nombre(faux_un)}": faux},
                  [(f"prendre 1 % = {nombre(faux_un)} (diviser par 10 au lieu de 100)", nombre(faux))]))

    # 3. 16 % de 25 = 25 % de 16 : t % de A = A % de t, car t × A / 100 = A × t / 100.
    t, a = F(16), F(25)
    res = t * a / 100
    assert a / 100 == F(1, 4)  # c'est ce qui rend le retournement utile : 25 % = le quart
    assert res == t / 4
    out.append(ex(3, B, f"Calculer {nombre(t)} % de {nombre(a)}.", nombre(res), res,
                  {f"{nombre(a)} % de {nombre(t)} = le quart de {nombre(t)}": t / 4,
                   f"piège {nombre(t)} × {nombre(a)}": t * a},
                  [(f"calculer {nombre(t)} × {nombre(a)} et oublier de diviser par 100", nombre(t * a))]))

    # 4. Proportion : part ÷ total, puis en pourcentage.
    part, total = F(18), F(24)
    p = part / total
    g = math.gcd(int(part), int(total))
    faux = total / part
    out.append(ex(4, B, f"Dans une classe de {nombre(total)} élèves, {nombre(part)} font du sport en club. Quel "
                  "pourcentage de la classe cela représente-t-il ?", p_(p), p,
                  {f"{nombre(part)} ÷ {nombre(total)}": p, "simplifier par": F(g), "fraction simplifiée": fraction(p),
                   "en pourcentage": p * 100,
                   f"piège {nombre(total)} ÷ {nombre(part)} en %": pct(faux, decimales=1, signe_plus=False)},
                  [(f"diviser dans le mauvais sens : {nombre(total)} ÷ {nombre(part)}",
                    pct(faux, decimales=1, signe_plus=False))]))
    return out


# --------------------------------------------------------------------------------------------------------------
# Bloc 2 — Coefficient multiplicateur (seconde)
# Principe : évoluer de t %, c'est multiplier par 1 + t/100 ; une baisse donne un coefficient plus petit que 1.
# --------------------------------------------------------------------------------------------------------------

def bloc_coefficient():
    """Exercices 5 à 8."""
    B = "Coefficient multiplicateur"
    out = []

    # 5. Dans les deux sens : taux -> coefficient, coefficient -> taux.
    baisse, hausse = F(-35, 100), F(4, 100)
    c1, c2 = F(13, 10), F(92, 100)
    rep = [coef(baisse), coef(hausse), c1 - 1, c2 - 1]
    faux_hausse = 1 + hausse * 10  # écrire 1,4 pour +4 %
    out.append(ex(5, B, f"a) Coefficient d'une baisse de {p_(-baisse)} ? b) D'une hausse de {p_(hausse)} ? "
                  f"c) Multiplier par {nombre(c1)} : quelle évolution ? d) Multiplier par {nombre(c2)} ?",
                  f"a) {nombre(rep[0])} ; b) {nombre(rep[1])} ; c) {pct(rep[2])} ; d) {pct(rep[3])}", rep,
                  {f"1 {MOINS} {nombre(-baisse)}": rep[0], f"1 + {nombre(hausse)}": rep[1],
                   f"{nombre(c1)} {MOINS} 1": rep[2], f"{nombre(c2)} {MOINS} 1": rep[3],
                   f"piège {nombre(faux_hausse)} : évolution": pct(faux_hausse - 1)},
                  [(f"baisse de {p_(-baisse)} : prendre {nombre(-baisse)}", nombre(-baisse)),
                   (f"hausse de {p_(hausse)} : prendre {nombre(faux_hausse)}", nombre(faux_hausse))]))

    # 6. Prix soldé : 60 × 0,75 ; à la main, on enlève le quart.
    prix, t = F(60), F(-25, 100)
    assert -t == F(1, 4)
    remise = prix * -t
    fin = prix * coef(t)
    assert fin == prix - remise
    out.append(ex(6, B, f"Un jean à {euros(prix)} est soldé à {pct(t)}. Quel est son prix soldé ?", euros(fin), fin,
                  {"coefficient": coef(t), f"le quart de {nombre(prix)}": remise,
                   f"{nombre(prix)} {MOINS} {nombre(remise)}": fin, f"{nombre(prix)} × {nombre(coef(t))}": fin},
                  [(f"donner la remise au lieu du prix : {nombre(prix)} × {nombre(-t)}", euros(remise))]))

    # 7. Taux d'évolution = (arrivée − départ) ÷ départ.
    dep, arr = F(50), F(40)
    var = arr - dep
    taux = var / dep
    out.append(ex(7, B, f"Un abonnement passe de {euros(dep)} à {euros(arr)} par mois. Quel est le taux "
                  "d'évolution ?", pct(taux), taux,
                  {f"{nombre(arr)} {MOINS} {nombre(dep)}": var, f"{nombre(var)} ÷ {nombre(dep)}": taux,
                   f"vérif {nombre(dep)} × {nombre(coef(taux))}": dep * coef(taux),
                   f"piège {nombre(var)} ÷ {nombre(arr)}": var / arr},
                  [(f"diviser par la valeur d'arrivée : {nombre(var)} ÷ {nombre(arr)}", pct(var / arr))]))

    # 8. Valeur de départ : on DIVISE par le coefficient 1,2 (et on ne baisse pas de 20 %).
    apres, t = F(54), F(20, 100)
    c = coef(t)
    d10 = c * 10  # diviser par 1,2 = diviser par 12 puis multiplier par 10
    assert d10.denominator == 1
    debut = apres / c
    assert apres / d10 * 10 == debut
    faux = apres * (1 - t)
    out.append(ex(8, B, f"Après une hausse de {p_(t)}, un livre coûte {euros(apres)}. Quel était son prix avant "
                  "la hausse ?", euros(debut), debut,
                  {"coefficient": c, f"{nombre(apres)} ÷ {nombre(d10)}": apres / d10, "× 10": debut,
                   f"{p_(t)} de {nombre(debut)}": debut * t, f"{nombre(debut)} + {nombre(debut * t)}": debut * c,
                   f"piège {nombre(apres)} × {nombre(1 - t)}": faux},
                  [(f"redescendre de {p_(t)} : {nombre(apres)} × {nombre(1 - t)}", euros(faux))]))
    return out


# --------------------------------------------------------------------------------------------------------------
# Bloc 3 — Évolutions successives (seconde, première)
# Principe : les coefficients se multiplient ; taux global = coefficient global − 1. Les taux ne s'additionnent pas.
# --------------------------------------------------------------------------------------------------------------

def successives(n, B, enonce, taux):
    """Exercice d'évolutions successives : coefficient global, taux global, exemple sur 100 €, piège des taux
    additionnés. enonce est un gabarit qui reçoit les taux ({0}, {1}) : les nombres ne sont saisis qu'une fois."""
    taux = [F(t) for t in taux]
    cs = [coef(t) for t in taux]
    glob = math.prod(cs, start=F(1))
    etapes = {" × ".join(nombre(c) for c in cs): glob}
    # Calcul de tête « sans virgule » (7 × 8 = 56 pour 0,7 × 0,8), quand chaque coefficient × 10 est entier.
    dixiemes = [c * 10 for c in cs]
    if all(d.denominator == 1 for d in dixiemes):
        etapes[" × ".join(nombre(d) for d in dixiemes)] = math.prod(dixiemes, start=F(1))
    # Coefficients en fractions (1,25 = 5/4 ; 0,8 = 4/5).
    for i, c in enumerate(cs, 1):
        etapes[f"coefficient {i} en fraction"] = fraction(c)
    # Exemple sur 100 € : montant ajouté ou retiré, puis prix, à chaque étape (« on enlève 14 €, il reste 56 »).
    prix = F(100)
    for i, (t, c) in enumerate(zip(taux, cs), 1):
        etapes[f"montant de l'évolution {i} sur 100 €"] = prix * t
        prix *= c
        etapes[f"prix sur 100 € après l'évolution {i}"] = prix
    somme = sum(taux, F(0))
    etapes["piège somme des taux"] = somme
    piege = "additionner les taux : " + pct(taux[0]) + "".join(f" {evolution(t)}" for t in taux[1:])
    textes = [p_(abs(t)) for t in taux]
    return ex(n, B, enonce.format(*textes), pct(glob - 1), glob - 1, etapes,
              [(piege, pct(somme) if somme else "0 %")])


def bloc_successives():
    """Exercices 9 à 12."""
    B = "Évolutions successives"
    return [
        # 9. L'accroche : soldes −30 % puis le prix soldé baisse encore de 20 %.
        successives(9, B, "Un article est soldé à −{0}, puis le prix soldé baisse encore de {1} en caisse. "
                    "Quelle est la baisse totale ?", [F(-30, 100), F(-20, 100)]),
        # 10. Deux hausses de 10 % : l'intérêt composé en miniature.
        successives(10, B, "Un loyer augmente de {0} deux années de suite. Quelle est la hausse totale ?",
                    [F(10, 100), F(10, 100)]),
        # 11. Une hausse plus forte qu'une baisse, et pourtant le prix baisse.
        successives(11, B, "Une action monte de {0}, puis baisse de {1}. Quelle est l'évolution globale ?",
                    [F(50, 100), F(-40, 100)]),
        # 12. +25 % puis −20 % : on revient au départ (annonce du bloc 4, les coefficients 1,25 et 0,8 sont inverses).
        successives(12, B, "Un prix augmente de {0}, puis baisse de {1}. Quelle est l'évolution globale ?",
                    [F(25, 100), F(-20, 100)]),
    ]


# --------------------------------------------------------------------------------------------------------------
# Bloc 4 — Évolution réciproque (seconde, première)
# Principe : pour annuler une évolution de coefficient c, on multiplie par 1/c.
# --------------------------------------------------------------------------------------------------------------

def reciproque(n, B, enonce, t, decimales=None):
    """Taux qui annule l'évolution t : 1/(1 + t) − 1 ; piège : le même taux dans l'autre sens.

    enonce reçoit le taux ({0}). decimales : arrondi du taux réciproque s'il n'est pas décimal (+20 % -> −16,7 %).
    """
    t = F(t)
    if t <= -1:
        raise ValueError("une baisse de 100 % ou plus ne se compense pas : on ne peut pas revenir de zéro")
    c = coef(t)
    inv = 1 / c
    taux = inv - 1
    faux = c * (1 - t)  # appliquer le même taux dans l'autre sens : on ne revient pas à 1
    apres = 100 * c
    ecart = 100 - apres  # ce qu'il faut regagner (ou reperdre) en euros, sur 100 €
    etapes = {"coefficient": c, "1 ÷ coefficient": inv,
              f"prix sur 100 € après {pct(t)}": apres,
              "écart à combler sur 100 €": ecart,
              f"{nombre(ecart)} ÷ {nombre(apres)}": ecart / apres,
              f"{nombre(apres)} × {nombre(inv)}": apres * inv}
    if (c * 10).denominator == 1:  # 1 ÷ 1,6 = 10/16 = 5/8 : la fraction avant et après simplification
        etapes[f"10/{nombre(c * 10)} simplifié"] = fraction(inv)
    etapes[f"piège {pct(-t)} sur {nombre(apres)}"] = apres * -t
    etapes["piège : prix sur 100 € après l'aller-retour au même taux"] = 100 * faux
    assert apres * inv == 100 and ecart / apres == taux
    return ex(n, B, enonce.format(p_(abs(t))), pct(taux, decimales=decimales), taux, etapes,
              [(f"prendre le même taux dans l'autre sens : {pct(-t)}", f"{euros(100 * faux)} au lieu de 100 €")])


def bloc_reciproque():
    """Exercices 13 à 15."""
    B = "Évolution réciproque"
    return [
        # 13. 1 ÷ 1,6 = 10/16 = 5/8 = 0,625 : calcul faisable de tête.
        reciproque(13, B, "Un prix augmente de {0}. Quelle baisse faut-il appliquer pour revenir au prix de départ ?",
                   F(60, 100)),
        # 14. Moitié -> il faut doubler.
        reciproque(14, B, "Un prix baisse de {0}. Quelle hausse faut-il pour revenir au prix de départ ?",
                   F(-50, 100)),
        # 15. Le piège final : −75 % -> il faut quadrupler, soit +300 %.
        reciproque(15, B, "Une action perd {0} de sa valeur. De combien doit-elle monter pour revenir à sa valeur "
                   "de départ ?", F(-75, 100)),
    ]


def tous():
    """Les 15 exercices, dans l'ordre de la vidéo."""
    return bloc_pourcentage() + bloc_coefficient() + bloc_successives() + bloc_reciproque()


# --------------------------------------------------------------------------------------------------------------
# Écriture des preuves
# --------------------------------------------------------------------------------------------------------------

def serialiser(v):
    """Valeur calculée -> forme lisible dans le JSON (et par les cartes) : nombres à la française."""
    if isinstance(v, bool):
        return v
    if isinstance(v, (F, int)):
        return nombre(v)
    if isinstance(v, (list, tuple)):
        return [serialiser(e) for e in v]
    if isinstance(v, dict):
        return {k: serialiser(e) for k, e in v.items()}
    return v


def ecrire_preuves():
    """Écrit preuves/exercices.json, puis affiche les 15 réponses.

    Le fichier est écrit AVANT tout réglage de la console : si l'affichage échoue (console sans UTF-8, sortie
    capturée par un outil), les preuves sont quand même à jour.
    """
    exos = tous()
    assert [e["n"] for e in exos] == list(range(1, 16))
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "preuves")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "exercices.json"), "w", encoding="utf-8") as fh:
        json.dump([serialiser(e) for e in exos], fh, ensure_ascii=False, indent=2)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for e in exos:
        print(f"{e['n']:>2}. {e['reponse']}   | piège : {e['pieges'][0]['resultat']}")


if __name__ == "__main__":
    ecrire_preuves()
