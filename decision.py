SEUIL_EAR = 0.20
SEUIL_PERCLOS = 20.0
SEUIL_MAR = 0.60

DUREE_FERMETURE = 1.5
DUREE_BAILLEMENT = 1.5


def determiner_etat(
    ear,
    perclos,
    mar,
    duree_fermeture,
    duree_bouche_ouverte
):

    fermeture_prolongee = (
        ear < SEUIL_EAR
        and duree_fermeture >= DUREE_FERMETURE
    )

    perclos_eleve = perclos >= SEUIL_PERCLOS

    baillement = (
        mar > SEUIL_MAR
        and duree_bouche_ouverte >= DUREE_BAILLEMENT
    )

    if perclos_eleve and baillement:
        return "fatigue suspectee"

    if fermeture_prolongee and (
        perclos_eleve or baillement
    ):
        return "fatigue suspectee"

    if fermeture_prolongee or perclos_eleve or baillement:
        return "vigilance reduite"

    return "normal"