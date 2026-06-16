from pyniryo import *
import cv2
import numpy as np
import math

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

while True:
    # Obtenir l'image
    img_compressed = robot.get_img_compressed()

    # Décompresser l'image
    img_raw = uncompress_image(img_compressed)

    # Vérifier si la fenêtre existe encore
    if cv2.getWindowProperty("Rectangles Orange", cv2.WND_PROP_VISIBLE) < 1:
        break

    # Convertir l'image en espace de couleur HSV
    hsv = cv2.cvtColor(img_raw, cv2.COLOR_BGR2HSV)

    # Définir la plage de couleur orange
    lower_orange = np.array([34, 54, 108])
    upper_orange = np.array([67, 118, 190])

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
    img_orange_rectangles = img_raw.copy()
    for contour in orange_rectangles:
        # Calculer le rectangle encadrant la pièce
        rect = cv2.minAreaRect(contour)
        box = cv2.boxPoints(rect)
        box = np.int0(box)

        # Dessiner l'encadrement de la pièce avec un rectangle orange
        cv2.drawContours(img_orange_rectangles, [box], 0, (0, 165, 255), 4)

        # Calculer les coordonnées du centre du rectangle
        cX = int(rect[0][0])
        cY = int(rect[0][1])

        # Dessiner le repère par rapport à l'origine de la caméra
        cv2.arrowedLine(img_orange_rectangles, (cX, cY), (int(cX + 50), cY), (0, 0, 255), 2)  # Axe X (rouge)
        cv2.arrowedLine(img_orange_rectangles, (cX, cY), (cX, int(cY + 50)), (0, 255, 0), 2)  # Axe Y (vert)

        # Calculer l'angle par rapport à l'encadrement de la pièce
        angle = rect[2]
        if angle > 90:
            angle -= 180

        # Afficher l'angle à côté du rectangle encadrant la pièce
        cv2.putText(img_orange_rectangles, f"Angle: {angle:.2f} deg", (cX + 20, cY), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

    # Afficher l'image avec les rectangles orange et le repère d'origine
    cv2.imshow("Rectangles Orange", img_orange_rectangles)

    # Attendre une pression de touche pour quitter la boucle
    key = cv2.waitKey(1)
    if key == 27:  # Quitter la boucle sur Escape
        break

# Fermer la fenêtre OpenCV et déconnecter le robot
cv2.destroyAllWindows()
robot.close_connection()
