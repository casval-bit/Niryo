from pyniryo import *
import cv2
import numpy as np
import math

# Paramètres de la caméra et du traitement d'image
taille_reelle_objet = 0.1  # Taille réelle de l'objet en mètres
focale_camera = 1000.0  # Focale de la caméra en pixels

observation_pose = PoseObject(
    x=0.25, y=0.0, z=0.20,
    roll=0.0, pitch=1.57, yaw=-0.2,
)

# Se connecter au robot
robot = NiryoRobot("169.254.200.200")
robot.calibrate_auto()

# Obtenir les paramètres de calibration
mtx, dist = robot.get_camera_intrinsics()

# Déplacer le robot à la position d'observation
robot.move_pose(observation_pose)

# Créer la fenêtre pour l'affichage des rectangles orange
cv2.namedWindow("Rectangles Orange", cv2.WINDOW_NORMAL)


def calculer_distance(taille_objet_pixels):
    distance = (taille_reelle_objet * focale_camera) / taille_objet_pixels
    return distance

while True:

    # Obtenir l'image
    img_compressed = robot.get_img_compressed()

    # Décompresser l'image
    img_raw = uncompress_image(img_compressed)
    
    # Convertir l'image en espace de couleur HSV
    hsv = cv2.cvtColor(img_raw, cv2.COLOR_BGR2HSV)

    # Définir la plage de couleur orange
    lower_orange = np.array([0, 100, 100])
    upper_orange = np.array([255, 255, 255])

    # Créer un masque pour isoler les pixels orange
    mask = cv2.inRange(hsv, lower_orange, upper_orange)

    # Trouver les contours dans le masque
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Filtrer les contours pour trouver les rectangles
    min_contour_area = 500
    orange_rectangles = []
    for contour in contours:
        approx = cv2.approxPolyDP(contour, 0.02 * cv2.arcLength(contour, True), True)
        if len(approx) == 4 and cv2.contourArea(contour) > min_contour_area:
            orange_rectangles.append(contour)

    # Dessiner les rectangles orange sur l'image
    frame = img_raw.copy()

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
        # Calculer le rectangle encadrant la pièce
        rect = cv2.minAreaRect(contour)
        box = cv2.boxPoints(rect)
        box = np.int0(box)

        # Dessiner l'encadrement de la pièce avec un rectangle orange
        cv2.drawContours(frame, [box], 0, (0, 165, 255), 4)

        # Calculer les coordonnées du centre du rectangle
        cX = int(rect[0][0])
        cY = int(rect[0][1])

        # Dessiner le repère par rapport à l'origine de la caméra
        cv2.arrowedLine(frame, (cX, cY), (int(cX + 50), cY), (0, 0, 255), 2)  # Axe X (rouge)
        cv2.arrowedLine(frame, (cX, cY), (cX, int(cY + 50)), (0, 255, 0), 2)  # Axe Y (vert)

        # Calculer l'angle par rapport à l'encadrement de la pièce
        angle = rect[2]
        if angle > 90:
            angle -= 180

        # Afficher l'angle à côté du rectangle encadrant la pièce
        cv2.putText(frame, f"Angle: {angle:.2f} deg", (cX + 20, cY), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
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

    # Afficher l'image avec les rectangles orange et le repère d'origine
    cv2.imshow("Rectangles Orange", frame)

    # Attendre une pression de touche pour quitter la boucle
    key = cv2.waitKey(1)
    if key == 27:  # Quitter la boucle sur Escape
        break

# Fermer la fenêtre OpenCV
cv2.destroyAllWindows()
