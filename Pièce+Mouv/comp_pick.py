import time 
import cv2
import numpy as np
from pyniryo import *

# Configuration initiale et connexion au robot
simulation_mode = True
if simulation_mode:
    robot_ip_address, workspace_name = "10.10.101.36", "gazebo_1"
else:
    robot_ip_address, workspace_name = "10.10.101.36", "workspace_1"

# Connect to robot
robot = NiryoRobot(robot_ip_address)
# Changing tool
robot.update_tool()
# Calibrate robot if robot needs calibration
robot.calibrate_auto()

# Paramètres de la caméra et du traitement d'image
taille_reelle_objet = 0.1  # Taille réelle de l'objet en mètres
focale_camera = 1000.0  # Focale de la caméra en pixels

observation_pose = PoseObject(x=0.25, y=0.0, z=-0.0, roll=0.0, pitch=1.57, yaw=-0.2)

def calculer_distance(taille_objet_pixels):
    distance = (taille_reelle_objet * focale_camera) / taille_objet_pixels
    return distance

def detect_piece_position():
    x = 0.25
    y = 0.0
    z = 0.25
    yaw= -0.2
    while True:
        
        # Obtenir l'image compressée de la caméra du robot Niryo
        img_compressed = robot.get_img_compressed()

        # Décompresser l'image
        img_raw = uncompress_image(img_compressed)

        # Convertir l'image en niveaux de gris
        gray = cv2.cvtColor(img_raw, cv2.COLOR_BGR2GRAY)

        # Appliquer un flou gaussien pour réduire le bruit
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)

        # Appliquer la détection de contours avec Canny
        edges = cv2.Canny(blurred, 50, 150)

        # Trouver les contours dans l'image
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Dessiner le quadrillage
        grid_size = 25
        for i in range(0, img_raw.shape[1], grid_size):
            cv2.line(img_raw, (i, 0), (i, img_raw.shape[0]), (0, 255, 0), 1)
        for j in range(0, img_raw.shape[0], grid_size):
            cv2.line(img_raw, (0, j), (img_raw.shape[1], j), (0, 255, 0), 1)

        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 400:
                M = cv2.moments(contour)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])

                    cv2.drawContours(img_raw, [contour], -1, (0, 0, 255), 2)
                    cv2.putText(img_raw, f'({cx}, {cy})', (cx - 20, cy - 20),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

                    taille_objet_pixels = max(cv2.arcLength(contour, True), 1)
                    distance = calculer_distance(taille_objet_pixels)
                    cv2.putText(img_raw, f'Distance: {distance:.2f} m', (cx - 20, cy + 20),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
                    
                    # Calculer les déplacements en fonction de la position de la pièce
                    dx = 0
                    dy = 0

                    if (-250 < cy < 500):
                        dx = 0.005
                    elif (700 < cy < 900):
                        dx = -0.015
                                      
                    if (-10 < cx < 230):
                        dy = 0.01
                    elif (370 < cx < 550):
                        dy = -0.015

                    
                    # Mettre à jour la position du robot
                    x += dx
                    y += dy 
                    #robot.move_pose(x, y, z, 0.0, 1.57, -0.2)


        cv2.imshow("Grid and Piece Detection", img_raw)
    


        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    robot.move_pose(x, y,((0.36*30/0.13)/10), 0.0, 1.57, -0.2)

       
    robot.pull_air_vacuum_pump() 
   
    #robot.pull_air_vacuum_pump()
    #robot.push_air_vacuum_pump()

    robot.move_pose(x, y, 0.25, 0.0, 1.57, -0.2)

    robot.move_pose(0.25, 0, 0.25, 0.0, 1.57, -0.2)

    robot.move_pose(0.208, 0.011, 0.036,  3.068, 1.464, -3.006)

    



    robot.push_air_vacuum_pump()

    robot.move_pose(0.25, 0, 0.25, 0.0, 1.57, -0.2)





    cv2.destroyAllWindows()

# Démarrer la détection en direct
detect_piece_position()
