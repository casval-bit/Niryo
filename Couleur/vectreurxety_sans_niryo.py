import cv2
import numpy as np
import time
import math
from cv_bridge import CvBridge

# Paramètres de la caméra et du traitement d'image
taille_reelle_objet = 0.1  # Taille réelle de l'objet en mètres
focale_camera = 1000.0  # Focale de la caméra en pixels

def calculer_distance(taille_objet_pixels):
    distance = (taille_reelle_objet * focale_camera) / taille_objet_pixels
    return distance

def detect_piece_position():
    x = 0.25
    y = 0.0
    z = 0.25
    while True:
        # Capturer une image à partir de la caméra de l'ordinateur
        cap = cv2.VideoCapture(0)
        
        # Lecture d'une image
        ret, frame = cap.read()
        
        # Vérifier si la lecture de l'image est réussie
        if not ret:
            print("Erreur lors de la lecture de l'image")
            break
        
        # Convertir l'image en niveaux de gris
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Appliquer un flou gaussien pour réduire le bruit
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)

        # Appliquer la détection de contours avec Canny
        edges = cv2.Canny(blurred, 50, 150)

        # Trouver les contours dans l'image
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Dessiner le quadrillage
        grid_size = 25
        for i in range(0, frame.shape[1], grid_size):
            cv2.line(frame, (i, 0), (i, frame.shape[0]), (0, 255, 0), 1)
        for j in range(0, frame.shape[0], grid_size):
            cv2.line(frame, (0, j), (frame.shape[1], j), (0, 255, 0), 1)

        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 400:
                M = cv2.moments(contour)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])

                    cv2.drawContours(frame, [contour], -1, (0, 0, 255), 2)
                    cv2.putText(frame, f'({cx}, {cy})', (cx - 20, cy - 20),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

                    taille_objet_pixels = max(cv2.arcLength(contour, True), 1)
                    distance = calculer_distance(taille_objet_pixels)
                    cv2.putText(frame, f'Distance: {distance:.2f} m', (cx - 20, cy + 20),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

        cv2.imshow("Grid and Piece Detection", frame)
        
                # Libérer la capture
        cap.release()


        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cv2.destroyAllWindows()

# Démarrer la détection en direct
detect_piece_position()
