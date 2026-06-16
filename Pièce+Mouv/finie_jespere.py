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

def rouge():
    x = 0.25
    y = 0.0
    z = 0.40
    while True:
    
    # Obtenir l'image
        img_compressed = robot.get_img_compressed()

        # Décompresser l'image
        img_raw = uncompress_image(img_compressed)



        # Convertir l'image en espace de couleur HSV
        image_hsv = cv2.cvtColor(img_raw, cv2.COLOR_BGR2HSV)

        # Définition des plages de couleur rouge dans l'espace HSV
        lower1 = np.array([0, 100, 20])
        upper1 = np.array([15, 255, 255])
        lower2 = np.array([150, 100, 20])
        upper2 = np.array([255, 255, 255])

        # Création des masques pour les deux plages de couleur rouge
        lower_mask = cv2.inRange(image_hsv, lower1, upper1)
        upper_mask = cv2.inRange(image_hsv, lower2, upper2)

        # Combinaison des masques pour obtenir un masque complet
        full_mask = cv2.bitwise_or(lower_mask, upper_mask)

        # Trouver les contours des pièces
        contours, _ = cv2.findContours(full_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE) #créer une liste de contours à  déssiner sans les déssiner
        #arguments contours = liste des contours détecté par l'image
        #arguments " _ " = variable de substitution de hiérarchies des contours (non uilisé ici)

        # Dessiner les contours autour des pièces en bleu sur l'image filtrée
        img_with_contours = cv2.drawContours(img_raw.copy(), contours, -1, (255, 0, 0), 2) 
        # img_raw.copy() = indique sur quelle flux vidéo ajouté les contours
        # liste de contours à déssiner
        # -1 = indices pour savoir quoi déssiné (-1 pour déssiner tout)
        # (255,0,0) = couleur du contours, bleu dans ce cas (B,G,R)
        # 2 = épaisseur en pixel des contours à déssiner
        
        # Calculer les coordonnées du centre de l'image
        height, width, _ = img_with_contours.shape
        center_x = width // 2 # // pour divisé et avoir seulement des valeurs entières
        center_y = height // 2
        height_vector = np.array([0, height])
        width_vector = np.array([width, 0])

    # Calculer le point médian entre les deux vecteurs
        median = (height_vector + width_vector) / 2

    # Calculer la bissectrice
        bisector_camera = median / np.linalg.norm(median)

    # Longueur des axes du repère
        axis_length = min(width, height) // 4
        
        """
    # Coordonnées des extrémités des axes x et y par rapport au centre de l'image
        x_axis_start = (center_x - axis_length, center_y)
        x_axis_end = (center_x + axis_length, center_y)
        y_axis_start = (center_x, center_y - axis_length)
        y_axis_end = (center_x, center_y + axis_length)
        
        # Dessiner les axes x et y sur l'image
        cv2.line(img_with_contours, x_axis_start, x_axis_end, (0, 0, 255), 2)  # Rouge pour l'axe x
        cv2.line(img_with_contours, y_axis_start, y_axis_end, (0, 255, 0), 2)  # Vert pour l'axe y
        """
        # Liste pour stocker les angles calculés pour les contours actuels
        angles_camera_to_angles = [] #créer une liste vide
        
        
        
        
        
        
        
        
        
        
        
        
        
        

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
        for i in range(0, img_with_contours.shape[1], grid_size):
            cv2.line(img_raw, (i, 0), (i, img_raw.shape[0]), (0, 255, 0), 1)
        for j in range(0, img_with_contours.shape[0], grid_size):
            cv2.line(img_raw, (0, j), (img_raw.shape[1], j), (0, 255, 0), 1)

        for contour in contours:
        
        # Approximer le contour
            epsilon = 0.02 * cv2.arcLength(contour, True) 
            #permet d'avoir la longeur du contour donné avec TRUE pour indiqué que le contour doit être fermé
            #0.02 permet d'avoir une fraction de la longueur du contour
            approx = cv2.approxPolyDP(contour, epsilon, True)
            #permet d'approximé la forme du contour en une seconde forme avec moins de sommet mais en gardant la forme générale de la pièces

            # Identifier les angles droits dans l'approximation du contour
            for i in range(len(approx)):
                p1 = approx[i][0]
                #récupère le permier point du contour
                p2 = approx[(i + 1) % len(approx)][0]
                #récupère le second point du contour et vérifie si on atteint la fin de la fin du contour pour rebouclé au début du contour (avec modulo pour avoir les reste de la division)
                p3 = approx[(i + 2) % len(approx)][0]
                #récupère le troisième point du contour et vérifie si on atteint la fin de la fin du contour pour rebouclé au début du contour (avec modulo pour avoir les reste de la division)
                
                # Calcul des vecteurs entre les points
                v1 = np.array([p1[0] - p2[0], p1[1] - p2[1]])
                v2 = np.array([p3[0] - p2[0], p3[1] - p2[1]])

                # Calcul de l'angle entre les vecteurs
                cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
                angle = np.arccos(np.clip(cos_angle, -1.0, 1.0))

                # Conversion de l'angle en degrés
                angle_deg = np.degrees(angle)

                # Identifier les angles droits (90 degrés)
                if abs(angle_deg - 90) < 10:  
                    # Calculer la bissectrice de l'angle
                    bisector_vector = (v1 / np.linalg.norm(v1)) + (v2 / np.linalg.norm(v2))
                    bisector_vector /= np.linalg.norm(bisector_vector)
                    
                    # Créer une ligne de la bissectrice de l'angle
                    p4 = (p2 + (bisector_vector * 25)).astype(int)
                    
                    # Vérifier si le point p4 est à l'intérieur des dimensions de full_mask
                    if 0 <= p4[1] < full_mask.shape[0] and 0 <= p4[0] < full_mask.shape[1]:
                        # Vérifier si le point p4 est dans une zone rouge du masque
                        if full_mask[p4[1], p4[0]] != 255:
                            # Afficher l'angle et tracer la ligne uniquement si le point p4 n'est pas dans une zone rouge
                            cv2.line(img_with_contours, (p2[0], p2[1]), (p4[0], p4[1]), (0, 255, 0), 2)
                            angles_camera_to_angles.append((angle_deg, (p2[0], p2[1])))

        # Ajouter les angles des bissectrices restantes à l'image
            for angle, point in angles_camera_to_angles:
                # Calculer la bissectrice de l'angle
                bisector_piece = (v1 + v2) / 2
            
                # Normaliser le vecteur de bissectrice
                bisector_piece /= np.linalg.norm(bisector_piece)
                
                dot_product = np.dot(bisector_camera, bisector_piece)
                
                norm_camera = np.linalg.norm(bisector_camera)
                norm_piece = np.linalg.norm(bisector_piece)
                angle = np.arccos(dot_product / (norm_camera * norm_piece))

        # Convertir l'angle en degrés
                angle_deg = np.degrees(angle) 
                angle_diff = 0
                print(angle)
                offset = 0
                while True:
                    # Vérifier si la position est déjà occupée
                    occupied = False
                    for _, other_point in angles_camera_to_angles:
                        if abs(other_point[0] - point[0]) < 20 and abs(other_point[1] - (point[1] + offset)) < 20:
                            occupied = True
                            break
                    if occupied:
                        offset += 20
                    else:
                        break
                cv2.putText(img_with_contours, f"{angle_deg:.2f} deg", (point[0], point[1] + offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
                
                
            
        
            area = cv2.contourArea(contour)
            if area > 400:
                M = cv2.moments(contour)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])

                    cv2.drawContours(img_with_contours, [contour], -1, (0, 0, 255), 2)
                    cv2.putText(img_with_contours, f'({cx}, {cy})', (cx - 20, cy - 20),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

                    taille_objet_pixels = max(cv2.arcLength(contour, True), 1)
                    distance = calculer_distance(taille_objet_pixels)
                    cv2.putText(img_with_contours, f'Distance: {distance:.2f} m', (cx - 20, cy + 20),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
                    z=0.40
                    print(cx,cy)
                    zx = 0
                    zy = 0  
                    dx = 0
                    dy = 0   
                    x_pos = 0
                    y_pos = 0
                    
                    y_ob =410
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
                    robot.push_air_vacuum_pump()
                    if (z == 0.03):
                        
                        robot.pull_air_vacuum_pump() 
                        
                        z = 0.25
                        robot.move_pose(x,y,z, 0.0, 1.57, (angle_deg/10))
                        red_pose = PoseObject(x=0.296, y=0.131, z=0.025, roll=0.0, pitch=1.57, yaw=(angle_deg/10))
                        robot.move_pose(red_pose)
                        
                        

                        
                    
                    #z = 0
                    
                    #robot.move_linear_relative([x, y, z, 0, 0, 0])    

        
        cv2.imshow("Grid and Piece Detection", img_with_contours)   
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cv2.destroyAllWindows()

# Démarrer la détection en direct

if __name__ == "__main__":
    observation_pose = PoseObject(
        x=0.25, y=0.0, z=0.40,
        roll=0.0, pitch=1.57, yaw=-0.2,
    )

    rouge()
    #bleu()
    #vert()
    #jaune()
    # Fermer la fenêtre OpenCV et déconnecter le robot
    cv2.destroyAllWindows()
    robot.close_connection()
