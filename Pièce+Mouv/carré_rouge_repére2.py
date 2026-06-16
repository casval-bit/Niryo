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
    lower_orange = np.array([0, 100, 100])
    upper_orange = np.array([20, 255, 255])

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
        # Calculer le centre du rectangle
        M = cv2.moments(contour)
        cX = int(M["m10"] / M["m00"])
        cY = int(M["m01"] / M["m00"])
        
        # Dessiner le repère par rapport au repère de la caméra
        cX_cam = (cX - mtx[0][2]) / mtx[0][0]
        cY_cam = (cY - mtx[1][2]) / mtx[1][1]
        cv2.drawMarker(img_orange_rectangles, (int(cX_cam), int(cY_cam)), (255, 0, 0), cv2.MARKER_CROSS, markerSize=10, thickness=2)

        # Encadrer la pièce avec un rectangle orange
        x, y, w, h = cv2.boundingRect(contour)
        cv2.rectangle(img_orange_rectangles, (x, y), (x + w, y + h), (0, 165, 255), 4)

        # Calculer l'angle par rapport à l'origine de la caméra
        angle_x = (cX - mtx[0][2]) / mtx[0][0]
        angle_y = (cY - mtx[1][2]) / mtx[1][1]
        angle = math.atan2(angle_y, angle_x) * (180 / math.pi)

        # Afficher l'angle à côté du rectangle
        cv2.putText(img_orange_rectangles, f"Angle: {angle:.2f} deg", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

    # Afficher l'image avec les rectangles orange et le repère d'origine
    cv2.imshow("Rectangles Orange", img_orange_rectangles)

    # Attendre une pression de touche pour quitter la boucle
    key = cv2.waitKey(1)
    if key == 27:  # Quitter la boucle sur Escape
        break

# Fermer la fenêtre OpenCV et déconnecter le robot
cv2.destroyAllWindows()
robot.close_connection()
