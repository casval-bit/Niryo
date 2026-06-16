import cv2
import numpy as np
from pyniryo import *
import time
import math


# Configuration initiale et connexion au robot
robot = NiryoRobot("169.254.200.200")
robot.calibrate_auto()
observation_pose = PoseObject(x=0.25, y=0.0, z=0.25, roll=0.0, pitch=1.57, yaw=-0.2)
robot.move_pose(observation_pose)

# Paramètres de la caméra et du traitement d'image
taille_reelle_objet = 0.1  # Taille réelle de l'objet en mètres
focale_camera = 1000.0  # Focale de la caméra en pixels

def calculer_distance(taille_objet_pixels):
    distance = (taille_reelle_objet * focale_camera) / taille_objet_pixels
    return distance

def detect_piece_position():
    x = 0.25
    y = 0.0
    z = 0.40
    while True:
        
        #lower_x = cv2.getTrackbarPos("Lowerx", "réglage x et y")
        #upper_x = cv2.getTrackbarPos("upperx", "réglage x et y")
        
        #lower_y = cv2.getTrackbarPos("Lowery", "réglage x et y")
        #upper_y = cv2.getTrackbarPos("uppery", "réglage x et y")
        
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
                    z=0.40
                    print(cx,cy)
                    zx = 0
                    zy = 0  
                    dx = 0
                    dy = 0   
                    x_pos = 0
                    y_pos = 0
                    
                    y_ob =420
                    if (-100 < cy < (y_ob-10)):
                        dx = (y_ob-cy)/10000
                    elif ((y_ob+10) < cy < 950):
                        dx = -(y_ob-cy)/10000
                    else:
                        pass
                        y_pos = 1
                        
                    x_ob =300             
                    if (-10 < cx < (x_ob-10)):
                        dy = (x_ob-cx)/10000
                    elif ((x_ob+10) < cx < 700):
                        dy = -(x_ob-cx)/10000
                    else:
                        pass
                        x_pos = 1
                        
                    if (y_pos+x_pos >= 2): 
                        z = 0.03
                    
                    
                    
                    x += dx
                    y += dy 
                    robot.move_pose(x,y,z, 0.0, 1.57, -0.2)
                    #z = 0
                    
                    #robot.move_linear_relative([x, y, z, 0, 0, 0])    

        cv2.imshow("Grid and Piece Detection", img_raw)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cv2.destroyAllWindows()

# Démarrer la détection en direct
detect_piece_position()

if __name__ == "__main__":
    observation_pose = PoseObject(
        x=0.25, y=0.0, z=0.25,
        roll=0.0, pitch=1.57, yaw=-0.2,
    )

    rouge()
    #bleu()
    #vert()
    #jaune()
    # Fermer la fenêtre OpenCV et déconnecter le robot
    cv2.destroyAllWindows()
    robot.close_connection()
