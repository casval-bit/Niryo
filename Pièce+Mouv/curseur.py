import cv2
import numpy as np
import math
from pyniryo import *

# Fonction de rappel pour les changements de valeur des curseurs
def update_value(_):
    pass

observation_pose = PoseObject(
    x=0.25, y=0.0, z=0.25,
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

# Valeurs initiales pour les curseurs
initial_lower_orange = [0, 100, 100]
initial_upper_orange = [255, 255, 255]

# Créer les curseurs pour choisir les valeurs de lower_orange et upper_orange
cv2.createTrackbar("Lower Hue", "Rectangles Orange", initial_lower_orange[0], 255, update_value)
cv2.createTrackbar("Lower Saturation", "Rectangles Orange", initial_lower_orange[1], 255, update_value)
cv2.createTrackbar("Lower Value", "Rectangles Orange", initial_lower_orange[2], 255, update_value)
cv2.createTrackbar("Upper Hue", "Rectangles Orange", initial_upper_orange[0], 255, update_value)
cv2.createTrackbar("Upper Saturation", "Rectangles Orange", initial_upper_orange[1], 255, update_value)
cv2.createTrackbar("Upper Value", "Rectangles Orange", initial_upper_orange[2], 255, update_value)

while True:
    # Obtenir les valeurs des curseurs
    lower_hue = cv2.getTrackbarPos("Lower Hue", "Rectangles Orange")
    lower_saturation = cv2.getTrackbarPos("Lower Saturation", "Rectangles Orange")
    lower_value = cv2.getTrackbarPos("Lower Value", "Rectangles Orange")
    upper_hue = cv2.getTrackbarPos("Upper Hue", "Rectangles Orange")
    upper_saturation = cv2.getTrackbarPos("Upper Saturation", "Rectangles Orange")
    upper_value = cv2.getTrackbarPos("Upper Value", "Rectangles Orange")

    # Définir les valeurs de lower_orange et upper_orange en fonction des curseurs
    lower_orange = np.array([lower_hue, lower_saturation, lower_value])
    upper_orange = np.array([upper_hue, upper_saturation, upper_value])

    # Obtenir l'image
    img_compressed = robot.get_img_compressed()

    # Décompresser l'image
    img_raw = uncompress_image(img_compressed)

    # Vérifier si la fenêtre existe encore
    if cv2.getWindowProperty("Rectangles Orange", cv2.WND_PROP_VISIBLE) < 1:
        break

    # Convertir l'image en espace de couleur HSV
    hsv = cv2.cvtColor(img_raw, cv2.COLOR_BGR2HSV)

    # Créer un masque pour isoler les pixels orange
    mask = cv2.inRange(hsv, lower_orange, upper_orange)

    # Appliquer le masque à l'image d'origine
    masked_img = cv2.bitwise_and(img_raw, img_raw, mask=mask)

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
    img_orange_rectangles = masked_img.copy()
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
