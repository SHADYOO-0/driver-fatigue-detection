import cv2

# Ouvrir la caméra par défaut
camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("Erreur : impossible d'accéder à la caméra.")
    exit()

print("Caméra connectée avec succès !")
print("Appuyez sur Q pour quitter.")

while True:
    succes, image = camera.read()

    if not succes:
        print("Erreur : impossible de lire l'image de la caméra.")
        break

    cv2.imshow("Detection de fatigue du conducteur", image)

    # Appuyer sur Q pour fermer la fenêtre
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Libérer la caméra et fermer les fenêtres
camera.release()
cv2.destroyAllWindows()

print("Caméra arrêtée.")
