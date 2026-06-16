from pyniryo import *
import cv2
import numpy as np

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

# Créer la fenêtre pour l'affichage des carrés bleus
cv2.namedWindow("Carrés Bleus", cv2.WINDOW_NORMAL)

while True:
    # Obtenir l'image
    img_compressed = robot.get_img_compressed()

    # Décompresser l'image
    img_raw = uncompress_image(img_compressed)

    # Vérifier si la fenêtre existe encore
    if cv2.getWindowProperty("Carrés Bleus", cv2.WND_PROP_VISIBLE) < 1:
        break

    # Appliquer la détection de contours
    blurred = cv2.GaussianBlur(img_raw, (5, 5), 0)
    edges = cv2.Canny(blurred, 30, 100)
    contours, _ = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    # Filtrer les carrés bleus
    min_contour_area = 100
    blue_squares = []
    for contour in contours:
        epsilon = 0.04 * cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, epsilon, True)
        if len(approx) == 4 and cv2.contourArea(contour) > min_contour_area:
            x, y, w, h = cv2.boundingRect(contour)
            roi = img_raw[y:y+h, x:x+w]
            hsv_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

            lower_blue = np.array([110, 50, 50])
            upper_blue = np.array([130, 255, 255])

            mask_blue = cv2.inRange(hsv_roi, lower_blue, upper_blue)
            pixel_count_blue = cv2.countNonZero(mask_blue)

            if pixel_count_blue > 0:
                blue_squares.append(contour)

    # Dessiner les carrés bleus sur l'image
    img_blue_squares = img_raw.copy()
    cv2.drawContours(img_blue_squares, blue_squares, -1, (255, 0, 0), 2)

    # Afficher l'image avec les carrés bleus
    cv2.imshow("Carrés Bleus", img_blue_squares)

    # Attendre une pression de touche pour quitter la boucle
    key = cv2.waitKey(1)
    if key == 27:  # Quitter la boucle sur Escape
        break

# Fermer la fenêtre OpenCV et déconnecter le robot
cv2.destroyAllWindows()
robot.close_connection()
