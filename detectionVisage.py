import cv2
import mediapipe as mp
import time
from collections import deque

from calculear import calculer_ear,calculer_distance
from decision import determiner_etat

SEUIL_EAR = 0.20
SEUIL_MAR = 0.60

DUREE_FERMETURE = 1.5
DUREE_BAILLEMENT = 1.5
FENETRE_PERCLOS = 60.0

oeil_droit = [33, 160, 158, 133, 153, 144]
oeil_gauche = [362, 385, 387, 263, 373, 380]

points_bouche = [61, 291, 13, 14]

fermeture_en_cours = False
debut_fermeture = None
duree_actuelle = 0.0

baillement_en_cours = False
debut_baillement = None
duree_bouche_ouverte = 0.0

historique_yeux = deque()
perclos = 0.0

mp_vision = mp.tasks.vision

options = mp_vision.FaceLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(
        model_asset_path="face_landmarker.task"
    ),
    running_mode=mp_vision.RunningMode.VIDEO,
    num_faces=1
)

landmarker = mp_vision.FaceLandmarker.create_from_options(options)

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("impossible d'ouvrir la camera")
    exit()

print("demarrage de la detection")

temps_precedent = time.time()
temps_video = 0

while True:
    succes, image = camera.read()

    if not succes:
        print("erreur de lecture de la camera")
        break

    hauteur, largeur, _ = image.shape
    maintenant = time.time()

    temps_video += 1
    temps_video_ms = int(temps_video * 33.33)

    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=image_rgb
    )

    resultat = landmarker.detect_for_video(
        mp_image,
        temps_video_ms
    )

    visage_detecte = False

    ear_moyen = 0.0
    mar = 0.0
    duree_actuelle = 0.0
    duree_bouche_ouverte = 0.0

    if resultat.face_landmarks:
        visage_detecte = True

        points = resultat.face_landmarks[0]

        points_pixels = [
            (int(point.x * largeur), int(point.y * hauteur))
            for point in points
        ]

        for x, y in points_pixels:
            cv2.circle(image, (x, y), 1, (0, 255, 0), -1)

        points_oeil_droit = [
            points_pixels[i] for i in oeil_droit
        ]

        points_oeil_gauche = [
            points_pixels[i] for i in oeil_gauche
        ]

        ear_droit = calculer_ear(points_oeil_droit)
        ear_gauche = calculer_ear(points_oeil_gauche)

        ear_moyen = (ear_droit + ear_gauche) / 2.0

        for i in oeil_droit + oeil_gauche:
            x, y = points_pixels[i]
            cv2.circle(image, (x, y), 3, (255, 0, 0), -1)

        if ear_moyen < SEUIL_EAR:
            if not fermeture_en_cours:
                fermeture_en_cours = True
                debut_fermeture = maintenant

            duree_actuelle = maintenant - debut_fermeture
        else:
            fermeture_en_cours = False
            debut_fermeture = None
            duree_actuelle = 0.0

        points_bouche_pixels = [
            points_pixels[i] for i in points_bouche
        ]

        for x, y in points_bouche_pixels:
            cv2.circle(image, (x, y), 3, (0, 0, 255), -1)

        distance_verticale = calculer_distance(
            points_bouche_pixels[2],
            points_bouche_pixels[3]
        )

        distance_horizontale = calculer_distance(
            points_bouche_pixels[0],
            points_bouche_pixels[1]
        )

        if distance_horizontale > 0:
            mar = distance_verticale / distance_horizontale

        if mar > SEUIL_MAR:
            if not baillement_en_cours:
                baillement_en_cours = True
                debut_baillement = maintenant

            duree_bouche_ouverte = maintenant - debut_baillement
        else:
            baillement_en_cours = False
            debut_baillement = None
            duree_bouche_ouverte = 0.0

        cv2.putText(
            image,
            f"ear : {ear_moyen:.3f}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            image,
            f"mar : {mar:.3f}",
            (20, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            image,
            f"fermeture : {duree_actuelle:.1f} s",
            (20, 100),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            image,
            f"baillement : {duree_bouche_ouverte:.1f} s",
            (20, 130),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

    historique_yeux.append((maintenant, ear_moyen < SEUIL_EAR if visage_detecte else False))

    while historique_yeux and maintenant - historique_yeux[0][0] > FENETRE_PERCLOS:
        historique_yeux.popleft()

    if historique_yeux:
        temps_fermes = sum(
            1 for _, ferme in historique_yeux if ferme
        )

        perclos = (
            temps_fermes / len(historique_yeux)
        ) * 100.0

    if visage_detecte:
        etat_global = determiner_etat(
            ear_moyen,
            perclos,
            mar,
            duree_actuelle,
            duree_bouche_ouverte
        )
    else:
        etat_global = "visage non detecte"

    couleurs = {
        "normal": (0, 255, 0),
        "vigilance reduite": (0, 165, 255),
        "fatigue suspectee": (0, 0, 255),
        "visage non detecte": (255, 255, 255)
    }

    couleur_etat = couleurs.get(
        etat_global,
        (255, 255, 255)
    )

    cv2.putText(
        image,
        f"perclos : {perclos:.1f} %",
        (20, 160),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    cv2.putText(
        image,
        f"etat : {etat_global}",
        (20, 205),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        couleur_etat,
        2
    )

    cv2.imshow("detection de fatigue", image)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
landmarker.close()
cv2.destroyAllWindows()