from calculear import calculer_ear

# Exemple de coordonnées d'un œil ouvert
points_oeil = [
    (0, 0),
    (2, -2),
    (4, -2),
    (6, 0),
    (4, 2),
    (2, 2)
]

valeur_ear = calculer_ear(points_oeil)

print("Valeur EAR :", valeur_ear)
