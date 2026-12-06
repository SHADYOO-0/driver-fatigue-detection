import mediapipe as mp

print("MediaPipe fonctionne correctement !")
print("Version :", mp.__version__)

# Vérifier la disponibilité de Face Landmarker
try:
    options = mp.tasks.vision.FaceLandmarkerOptions
    detecteur = mp.tasks.vision.FaceLandmarker

    print("Face Landmarker est disponible !")

except AttributeError as erreur:
    print("Erreur : API Face Landmarker indisponible.")
    print(erreur)
