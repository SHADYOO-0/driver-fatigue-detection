
import numpy as np


def calculer_distance(point_a, point_b):
    """
    Calculer la distance euclidienne entre deux points.
    """
    return np.linalg.norm(
        np.array(point_a) - np.array(point_b)
    )


def calculer_ear(points_oeil):
    """
    Calculer le rapport d'ouverture de l'œil (EAR).

    Les six points doivent être ordonnés ainsi :
    p1, p2, p3, p4, p5, p6.
    """

    p1, p2, p3, p4, p5, p6 = points_oeil

    distance_verticale_1 = calculer_distance(p2, p6)
    distance_verticale_2 = calculer_distance(p3, p5)

    distance_horizontale = calculer_distance(p1, p4)

    if distance_horizontale == 0:
        return 0.0

    ear = (
        distance_verticale_1 + distance_verticale_2
    ) / (2.0 * distance_horizontale)

    return ear
