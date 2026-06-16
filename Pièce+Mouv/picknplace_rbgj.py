from pyniryo import *
import cv2
import numpy as np

green_pose = PoseObject(x=0.382, y=0.177, z=0.029, roll=1.601, pitch=1.542, yaw=1.853,)
yellow_pose = PoseObject(x=0.261, y=0.242, z=-0.024, roll=2.575, pitch=1.492, yaw=2.614,)
red_pose = PoseObject(x=0.296, y=0.131, z=0.025, roll=3.085, pitch=1.414, yaw=3.027,)
blue_pose = PoseObject(x=0.297, y=0.208, z=0.023, roll=1.666, pitch=1.497, yaw=1.721,)
                       
# Définir la taille réelle de l'objet en mètres
taille_reelle_objet = 0.1  # À remplacer par la taille réelle de votre objet

# Définir la focale de la caméra en pixels (à remplacer par la valeur appropriée)
focale_camera = 1000.0
# focale_camera = 5000.0

# Définir la position de la caméra dans le repère 3D
camera_position = np.array([0, 0, 0])

def calculer_distance(taille_objet_pixels):
    # Calculer la distance en utilisant la formule de la lentille
    distance = (taille_reelle_objet * focale_camera) / taille_objet_pixels
    return distance

def projeter_coord_3d_vers_2d(coord_3d, rotation_vector, translation_vector, camera_matrix):
    # Utiliser cv2.projectPoints pour projeter les coordonnées 3D dans l'image 2D
    coord_2d, _ = cv2.projectPoints(coord_3d, rotation_vector, translation_vector, camera_matrix, None)
    return tuple(coord_2d[0].astype(int).ravel())

observation_pose = PoseObject(
    x=0.25, y=0.0, z=0.25,
    roll=0.0, pitch=1.57, yaw=-0.2,
)

def rouge():










    x = 0.25
    y = 0.0
    z = 0.25
    yaw= -0.2
    x_pos = 0
    y_pos = 0


















    # Se connecter au robot
    robot = NiryoRobot("169.254.200.200")
    robot.calibrate_auto()

    # Déplacer le robot à la position d'observation
    robot.move_pose(observation_pose)

    # Créer la fenêtre pour l'affichage du flux vidéo
    cv2.namedWindow("Flux Vidéo Niryo", cv2.WINDOW_NORMAL)


















    i = 0
    while ((i == 0) or (1)):
        # Obtenir l'image
        img_compressed = robot.get_img_compressed()

        # Décompresser l'image
        img_raw = uncompress_image(img_compressed)

        # Vérifier si la fenêtre existe encore
        if cv2.getWindowProperty("Flux Vidéo Niryo", cv2.WND_PROP_VISIBLE) < 1:
            break

        # Convertir l'image en espace de couleur HSV
        image_hsv = cv2.cvtColor(img_raw, cv2.COLOR_BGR2HSV)

        # Définition des plages de couleur rouge dans l'espace HSV
        lower1 = np.array([0, 100, 20])
        upper1 = np.array([30, 255, 255])
        lower2 = np.array([215, 100, 20])
        upper2 = np.array([255, 255, 255])

        # Création des masques pour les deux plages de couleur rouge
        lower_mask = cv2.inRange(image_hsv, lower1, upper1)
        upper_mask = cv2.inRange(image_hsv, lower2, upper2)

        # Combinaison des masques pour obtenir un masque complet
        full_mask = cv2.bitwise_or(lower_mask, upper_mask)
        
        # Trouver les contours des pièces
        contours, _ = cv2.findContours(full_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        
        # Dessiner les contours autour des pièces en bleu sur l'image filtrée
        img_with_contours = cv2.drawContours(img_raw.copy(), contours, -1, (255, 0, 0), 2)
        
        
        gray = cv2.cvtColor(img_with_contours, cv2.COLOR_BGR2GRAY)

        # Appliquer un flou pour réduire le bruit
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)

        # Détecter les contours avec l'algorithme de Canny
        edges = cv2.Canny(blurred, 50, 150)

        # Trouver les contours dans l'image
        #contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
       






        """
        # Calculer les coordonnées du centre de l'image
        height, width, _ = img_with_contours.shape
        center_x = width // 2
        center_y = height // 2
        height_vector = np.array([0, height])
        width_vector = np.array([width, 0])

    # Calculer le point médian entre les deux vecteurs
        median_point = (height_vector + width_vector) / 2

    # Calculer la bissectrice
        bisector_camera = median_point / np.linalg.norm(median_point)

    # Longueur des axes du repère
        axis_length = min(width, height) // 4

    # Coordonnées des extrémités des axes x et y par rapport au centre de l'image
        x_axis_start = (center_x - axis_length, center_y)
        x_axis_end = (center_x + axis_length, center_y)
        y_axis_start = (center_x, center_y - axis_length)
        y_axis_end = (center_x, center_y + axis_length)

    # Dessiner les axes x et y sur l'image
        cv2.line(img_with_contours, x_axis_start, x_axis_end, (0, 0, 255), 2)  # Rouge pour l'axe x
        cv2.line(img_with_contours, y_axis_start, y_axis_end, (0, 255, 0), 2)  # Vert pour l'axe y

        # Liste pour stocker les angles calculés pour les contours actuels
        angles_camera_to_angles = []
        
        """
        
        
        
        
        
        
        
        
            # Dessiner le quadrillage
        grid_size = 25  # ajustez la taille du quadrillage selon vos besoins
        for i in range(0, img_with_contours.shape[1], grid_size):
            cv2.line(img_with_contours, (i, 0), (i, img_with_contours.shape[0]), (0, 255, 0), 1)
        for j in range(0, img_with_contours.shape[0], grid_size):
            cv2.line(img_with_contours, (0, j), (img_with_contours.shape[1], j), (0, 255, 0), 1)

    # Calculer la moitié de la largeur et de la hauteur du quadrillage
        half_grid_width = img_with_contours.shape[1] / 2
        half_grid_height = img_with_contours.shape[0] / 2

    # Définir la matrice de la caméra avec le centre ajusté
        camera_matrix = np.array([[focale_camera, 0, half_grid_width],
                                [0, focale_camera, half_grid_height],
                                [0, 0, 1]])
        
        
        
        
        
        
        
        
        
        
        

        # Boucle sur chaque contour
        for contour in contours:
        
            area = cv2.contourArea(contour)
            if area > 400:  # ajustez la taille minimale de la pièce selon vos besoins
                cv2.drawContours(img_with_contours, [contour], -1, (0, 0, 255), 2)

            # Trouver le centre de la pièce
                M = cv2.moments(contour)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])

                    # Afficher les coordonnées du centre de la pièce
                    cv2.putText(img_with_contours, f'({cx}, {cy})', (cx - 20, cy - 20),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
                    #print(cx,cy)

                    # Calculer la distance et l'afficher
                    taille_objet_pixels = max(cv2.arcLength(contour, True), 1)
                    distance = calculer_distance(taille_objet_pixels)
                    cv2.putText(img_with_contours, f'Distance: {distance:.2f} m', (cx - 20, cy + 20),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

                    # Coordonnées 3D par rapport à la caméra
                    coord_3d = np.array([[cx, cy, distance]])

                    # Projection des coordonnées 3D dans le repère 2D de l'image
                    rotation_vector = np.zeros((3, 1))
                    translation_vector = np.zeros((3, 1))

                    coord_2d = projeter_coord_3d_vers_2d(coord_3d, rotation_vector, translation_vector, camera_matrix)

                    # Afficher les coordonnées 3D sur l'image
                    cv2.putText(img_with_contours, f'({coord_3d[0, 0]:.2f}, {coord_3d[0, 1]:.2f}, {coord_3d[0, 2]:.2f})',
                                (coord_2d[0] - 20, coord_2d[1] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)


                    dx = 0
                    dy = 0
                    
                    

                    
                    
                    if (-100 < cy < (240-10)):
                        dx = (240-cy)/1000
                    elif ((240+10) < cy < 950):
                        dx = (240-cy)/1000
                    else:
                        pass
                        #y_pos = 1
                        
                                      
                    if (-10 < cx < (320-10)):
                        dy = (320-cx)/1000
                    elif ((320+10) < cx < 700):
                        dy = -(320-cx)/1000
                    else:
                        pass
                        #x_pos = 1
                                
                    

                    # Mettre à jour la position du robot
                    x += dx
                    y += dy 
                    """
                    x = (((640-cy)*0.3)/640) + 0.184 #((320*0.3)/640)
                    x = round(x, 2)
                    x = float(x)
                    
                    y = (((480-cx)*0.247)/480)- ((240*0.247)/480)+0.04#((0.247*cy)/480) - (0.247/(480*2))
                    y = round(y, 2)
                    y = float(y)
                    print(x,y)
                    """
                    #robot.move_pose(0.08, 0.06, 0.25, 0.0, 1.57, -0.2)

                    print(x,y)
                    robot.move_pose(x, y,0.40, 0.0, 1.57, -0.2)
                    #robot.move_pose(x, y,0.035, 0.0, 1.57, -0.2)
                    # Attendre une pression de touche pour quitter la boucle
                    
                    key = cv2.waitKey(1)
                    if key == ord('q'):  # Quitter la boucle sur 'q'
                        break
                    
                    
                    
                    
                    
                    
                    
                    
                    
                    
                    
            """
            # Approximer le contour
            epsilon = 0.02 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)

            # Identifier les angles droits dans l'approximation du contour
            for i in range(len(approx)):
                p1 = approx[i][0]
                p2 = approx[(i + 1) % len(approx)][0]
                p3 = approx[(i + 2) % len(approx)][0]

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

            



            
            gray = cv2.cvtColor(img_with_contours, cv2.COLOR_BGR2GRAY)

            # Appliquer un flou pour réduire le bruit
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)

            # Détecter les contours avec l'algorithme de Canny
            edges = cv2.Canny(blurred, 50, 150)

            # Trouver les contours dans l'image
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            











     










            """
            # Affichage de l'image avec les contours des pièces, les lignes de bissectrice et les angles
            cv2.imshow("Flux Vidéo Niryo", img_with_contours)





    
    pose_read = robot.get_pose()



    print(x,y)
    robot.move_pose(x, y, 0.03, 0.0, 1.57, -0.2)

       
    robot.pull_air_vacuum_pump() 
   
    #robot.pull_air_vacuum_pump()
    #robot.push_air_vacuum_pump()

    robot.move_pose(x, y, 0.25, 0.0, 1.57, -0.2)

    robot.move_pose(0.25, 0, 0.25, 0.0, 1.57, -0.2)

    robot.move_pose(red_pose)
    #robot.move_pose(0.208, 0.011, 0.036,  3.068, 1.464, -3.006)

    



    robot.push_air_vacuum_pump()

    robot.move_pose(0.25, 0, 0.25, 0.0, 1.57, -0.2)


def bleu():










    x = 0.25
    y = 0.0
    z = 0.25
    yaw= -0.2


















    # Se connecter au robot
    robot = NiryoRobot("169.254.200.200")
    robot.calibrate_auto()

    # Déplacer le robot à la position d'observation
    robot.move_pose(observation_pose)

    # Créer la fenêtre pour l'affichage du flux vidéo
    cv2.namedWindow("Flux Vidéo Niryo", cv2.WINDOW_NORMAL)








    # Dessiner le quadrillage
    grid_size = 25  # ajustez la taille du quadrillage selon vos besoins
    for i in range(0, img_with_contours.shape[1], grid_size):
        cv2.line(img_with_contours, (i, 0), (i, img_with_contours.shape[0]), (0, 255, 0), 1)
    for j in range(0, img_with_contours.shape[0], grid_size):
        cv2.line(img_with_contours, (0, j), (img_with_contours.shape[1], j), (0, 255, 0), 1)

    # Calculer la moitié de la largeur et de la hauteur du quadrillage
    half_grid_width = img_with_contours.shape[1] / 2
    half_grid_height = img_with_contours.shape[0] / 2

    # Définir la matrice de la caméra avec le centre ajusté
    camera_matrix = np.array([[focale_camera, 0, half_grid_width],
                                [0, focale_camera, half_grid_height],
                                [0, 0, 1]])










    while True:
        # Obtenir l'image
        img_compressed = robot.get_img_compressed()

        # Décompresser l'image
        img_raw = uncompress_image(img_compressed)

        # Vérifier si la fenêtre existe encore
        if cv2.getWindowProperty("Flux Vidéo Niryo", cv2.WND_PROP_VISIBLE) < 1:
            break

        # Convertir l'image en espace de couleur HSV
        image_hsv = cv2.cvtColor(img_raw, cv2.COLOR_BGR2HSV)

        lower1 = np.array([103, 140, 121])
        upper1 = np.array([124, 234, 191])


        # Création des masques pour les deux plages de couleur rouge
        mask = cv2.inRange(image_hsv, lower1, upper1)

        # Trouver les contours des pièces
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Dessiner les contours autour des pièces en bleu sur l'image filtrée
        img_with_contours = cv2.drawContours(img_raw.copy(), contours, -1, (255, 0, 0), 2)
        
        # Calculer les coordonnées du centre de l'image
        height, width, _ = img_with_contours.shape
        center_x = width // 2
        center_y = height // 2
        height_vector = np.array([0, height])
        width_vector = np.array([width, 0])

    # Calculer le point médian entre les deux vecteurs
        median_point = (height_vector + width_vector) / 2

    # Calculer la bissectrice
        bisector_camera = median_point / np.linalg.norm(median_point)

    # Longueur des axes du repère
        axis_length = min(width, height) // 4

    # Coordonnées des extrémités des axes x et y par rapport au centre de l'image
        x_axis_start = (center_x - axis_length, center_y)
        x_axis_end = (center_x + axis_length, center_y)
        y_axis_start = (center_x, center_y - axis_length)
        y_axis_end = (center_x, center_y + axis_length)

    # Dessiner les axes x et y sur l'image
        cv2.line(img_with_contours, x_axis_start, x_axis_end, (0, 0, 255), 2)  # Rouge pour l'axe x
        cv2.line(img_with_contours, y_axis_start, y_axis_end, (0, 255, 0), 2)  # Vert pour l'axe y

        # Liste pour stocker les angles calculés pour les contours actuels
        angles_camera_to_angles = []

        # Boucle sur chaque contour
        for contour in contours:
            # Approximer le contour
            epsilon = 0.02 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)

            # Identifier les angles droits dans l'approximation du contour
            for i in range(len(approx)):
                p1 = approx[i][0]
                p2 = approx[(i + 1) % len(approx)][0]
                p3 = approx[(i + 2) % len(approx)][0]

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
                    
                    # Vérifier si le point p4 est à l'intérieur des dimensions de mask
                    if 0 <= p4[1] < mask.shape[0] and 0 <= p4[0] < mask.shape[1]:
                        # Vérifier si le point p4 est dans une zone rouge du masque
                        if mask[p4[1], p4[0]] != 255:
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
        if area > 400:  # ajustez la taille minimale de la pièce selon vos besoins
            cv2.drawContours(img_with_contours, [contour], -1, (0, 0, 255), 2)

            # Trouver le centre de la pièce
            M = cv2.moments(contour)
            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])

                # Afficher les coordonnées du centre de la pièce
                cv2.putText(img_with_contours, f'({cx}, {cy})', (cx - 20, cy - 20),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

                # Calculer la distance et l'afficher
                taille_objet_pixels = max(cv2.arcLength(contour, True), 1)
                distance = calculer_distance(taille_objet_pixels)
                cv2.putText(img_with_contours, f'Distance: {distance:.2f} m', (cx - 20, cy + 20),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

                # Coordonnées 3D par rapport à la caméra
                coord_3d = np.array([[cx, cy, distance]])

                # Projection des coordonnées 3D dans le repère 2D de l'image
                rotation_vector = np.zeros((3, 1))
                translation_vector = np.zeros((3, 1))

                coord_2d = projeter_coord_3d_vers_2d(coord_3d, rotation_vector, translation_vector, camera_matrix)

                # Afficher les coordonnées 3D sur l'image
                cv2.putText(img_with_contours, f'({coord_3d[0, 0]:.2f}, {coord_3d[0, 1]:.2f}, {coord_3d[0, 2]:.2f})',
                            (coord_2d[0] - 20, coord_2d[1] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

            











        # Affichage de l'image avec les contours des pièces, les lignes de bissectrice et les angles
        cv2.imshow("Flux Vidéo Niryo", img_with_contours)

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

        robot.move_pose(x, y,((0.36*30/0.13)/10), 0.0, 1.57, -0.2)
        # Attendre une pression de touche pour quitter la boucle
        key = cv2.waitKey(1)
        if key == ord('q'):  # Quitter la boucle sur 'q'
            break

        robot.move_pose(x, y,((0.36*30/0.13)/10), 0.0, 1.57, -0.2)

       
    robot.pull_air_vacuum_pump() 
   
    #robot.pull_air_vacuum_pump()
    #robot.push_air_vacuum_pump()

    robot.move_pose(x, y, 0.25, 0.0, 1.57, -0.2)

    robot.move_pose(0.25, 0, 0.25, 0.0, 1.57, -0.2)

    robot.move_pose(bleu_pose)
    #robot.move_pose(0.208, 0.011, 0.036,  3.068, 1.464, -3.006)

    



    robot.push_air_vacuum_pump()

    robot.move_pose(0.25, 0, 0.25, 0.0, 1.57, -0.2)


def vert():










    x = 0.25
    y = 0.0
    z = 0.25
    yaw= -0.2


















    # Se connecter au robot
    robot = NiryoRobot("169.254.200.200")
    robot.calibrate_auto()

    # Déplacer le robot à la position d'observation
    robot.move_pose(observation_pose)

    # Créer la fenêtre pour l'affichage du flux vidéo
    cv2.namedWindow("Flux Vidéo Niryo", cv2.WINDOW_NORMAL)








    # Dessiner le quadrillage
    grid_size = 25  # ajustez la taille du quadrillage selon vos besoins
    for i in range(0, img_with_contours.shape[1], grid_size):
        cv2.line(img_with_contours, (i, 0), (i, img_with_contours.shape[0]), (0, 255, 0), 1)
    for j in range(0, img_with_contours.shape[0], grid_size):
        cv2.line(img_with_contours, (0, j), (img_with_contours.shape[1], j), (0, 255, 0), 1)

    # Calculer la moitié de la largeur et de la hauteur du quadrillage
    half_grid_width = img_with_contours.shape[1] / 2
    half_grid_height = img_with_contours.shape[0] / 2

    # Définir la matrice de la caméra avec le centre ajusté
    camera_matrix = np.array([[focale_camera, 0, half_grid_width],
                                [0, focale_camera, half_grid_height],
                                [0, 0, 1]])










    while True:
        # Obtenir l'image
        img_compressed = robot.get_img_compressed()

        # Décompresser l'image
        img_raw = uncompress_image(img_compressed)

        # Vérifier si la fenêtre existe encore
        if cv2.getWindowProperty("Flux Vidéo Niryo", cv2.WND_PROP_VISIBLE) < 1:
            break

        # Convertir l'image en espace de couleur HSV
        image_hsv = cv2.cvtColor(img_raw, cv2.COLOR_BGR2HSV)

        lower_vert = np.array([34, 54, 108])
        upper_vert = np.array([67, 118, 190])


        # Création des masques pour les deux plages de couleur rouge
        mask = cv2.inRange(image_hsv, lower1, upper1)

        # Trouver les contours des pièces
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Dessiner les contours autour des pièces en bleu sur l'image filtrée
        img_with_contours = cv2.drawContours(img_raw.copy(), contours, -1, (255, 0, 0), 2)
        
        # Calculer les coordonnées du centre de l'image
        height, width, _ = img_with_contours.shape
        center_x = width // 2
        center_y = height // 2
        height_vector = np.array([0, height])
        width_vector = np.array([width, 0])

    # Calculer le point médian entre les deux vecteurs
        median_point = (height_vector + width_vector) / 2

    # Calculer la bissectrice
        bisector_camera = median_point / np.linalg.norm(median_point)

    # Longueur des axes du repère
        axis_length = min(width, height) // 4

    # Coordonnées des extrémités des axes x et y par rapport au centre de l'image
        x_axis_start = (center_x - axis_length, center_y)
        x_axis_end = (center_x + axis_length, center_y)
        y_axis_start = (center_x, center_y - axis_length)
        y_axis_end = (center_x, center_y + axis_length)

    # Dessiner les axes x et y sur l'image
        cv2.line(img_with_contours, x_axis_start, x_axis_end, (0, 0, 255), 2)  # Rouge pour l'axe x
        cv2.line(img_with_contours, y_axis_start, y_axis_end, (0, 255, 0), 2)  # Vert pour l'axe y

        # Liste pour stocker les angles calculés pour les contours actuels
        angles_camera_to_angles = []

        # Boucle sur chaque contour
        for contour in contours:
            # Calculer le rectangle encadrant la pièce
            rect = cv2.minAreaRect(contour)
            box = cv2.boxPoints(rect)
            box = np.int0(box)

            # Dessiner l'encadrement de la pièce avec un rectangle vert
            cv2.drawContours(img_with_contours, [box], 0, (0, 165, 255), 4)

            # Calculer les coordonnées du centre du rectangle
            cX = int(rect[0][0])
            cY = int(rect[0][1])

            # Dessiner le repère par rapport à l'origine de la caméra
            cv2.arrowedLine(img_with_contours, (cX, cY), (int(cX + 50), cY), (0, 0, 255), 2)  # Axe X (rouge)
            cv2.arrowedLine(img_with_contours, (cX, cY), (cX, int(cY + 50)), (0, 255, 0), 2)  # Axe Y (vert)

        # Calculer l'angle par rapport à l'encadrement de la pièce
        angle = rect[2]
        if angle > 90:
            angle -= 180

        # Afficher l'angle à côté du rectangle encadrant la pièce
        cv2.putText(img_with_contours, f"Angle: {angle:.2f} deg", (cX + 20, cY), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

            



















        area = cv2.contourArea(contour)
        if area > 400:  # ajustez la taille minimale de la pièce selon vos besoins
            cv2.drawContours(img_with_contours, [contour], -1, (0, 0, 255), 2)

            # Trouver le centre de la pièce
            M = cv2.moments(contour)
            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])

                # Afficher les coordonnées du centre de la pièce
                cv2.putText(img_with_contours, f'({cx}, {cy})', (cx - 20, cy - 20),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

                # Calculer la distance et l'afficher
                taille_objet_pixels = max(cv2.arcLength(contour, True), 1)
                distance = calculer_distance(taille_objet_pixels)
                cv2.putText(img_with_contours, f'Distance: {distance:.2f} m', (cx - 20, cy + 20),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

                # Coordonnées 3D par rapport à la caméra
                coord_3d = np.array([[cx, cy, distance]])

                # Projection des coordonnées 3D dans le repère 2D de l'image
                rotation_vector = np.zeros((3, 1))
                translation_vector = np.zeros((3, 1))

                coord_2d = projeter_coord_3d_vers_2d(coord_3d, rotation_vector, translation_vector, camera_matrix)

                # Afficher les coordonnées 3D sur l'image
                cv2.putText(img_with_contours, f'({coord_3d[0, 0]:.2f}, {coord_3d[0, 1]:.2f}, {coord_3d[0, 2]:.2f})',
                            (coord_2d[0] - 20, coord_2d[1] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

            











        # Affichage de l'image avec les contours des pièces, les lignes de bissectrice et les angles
        cv2.imshow("Flux Vidéo Niryo", img_with_contours)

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

        robot.move_pose(x, y,((0.36*30/0.13)/10), 0.0, 1.57, -0.2)
        # Attendre une pression de touche pour quitter la boucle
        key = cv2.waitKey(1)
        if key == ord('q'):  # Quitter la boucle sur 'q'
            break

        robot.move_pose(x, y,((0.36*30/0.13)/10), 0.0, 1.57, -0.2)

       
    robot.pull_air_vacuum_pump() 
   
    #robot.pull_air_vacuum_pump()
    #robot.push_air_vacuum_pump()

    robot.move_pose(x, y, 0.25, 0.0, 1.57, -0.2)

    robot.move_pose(0.25, 0, 0.25, 0.0, 1.57, -0.2)

    robot.move_pose(green_pose)
    #robot.move_pose(0.208, 0.011, 0.036,  3.068, 1.464, -3.006)

    



    robot.push_air_vacuum_pump()

    robot.move_pose(0.25, 0, 0.25, 0.0, 1.57, -0.2)



def jaune():










    x = 0.25
    y = 0.0
    z = 0.25
    yaw= -0.2


















    # Se connecter au robot
    robot = NiryoRobot("169.254.200.200")
    robot.calibrate_auto()

    # Déplacer le robot à la position d'observation
    robot.move_pose(observation_pose)

    # Créer la fenêtre pour l'affichage du flux vidéo
    cv2.namedWindow("Flux Vidéo Niryo", cv2.WINDOW_NORMAL)








    # Dessiner le quadrillage
    grid_size = 25  # ajustez la taille du quadrillage selon vos besoins
    for i in range(0, img_with_contours.shape[1], grid_size):
        cv2.line(img_with_contours, (i, 0), (i, img_with_contours.shape[0]), (0, 255, 0), 1)
    for j in range(0, img_with_contours.shape[0], grid_size):
        cv2.line(img_with_contours, (0, j), (img_with_contours.shape[1], j), (0, 255, 0), 1)

    # Calculer la moitié de la largeur et de la hauteur du quadrillage
    half_grid_width = img_with_contours.shape[1] / 2
    half_grid_height = img_with_contours.shape[0] / 2

    # Définir la matrice de la caméra avec le centre ajusté
    camera_matrix = np.array([[focale_camera, 0, half_grid_width],
                                [0, focale_camera, half_grid_height],
                                [0, 0, 1]])










    while True:
        # Obtenir l'image
        img_compressed = robot.get_img_compressed()

        # Décompresser l'image
        img_raw = uncompress_image(img_compressed)

        # Vérifier si la fenêtre existe encore
        if cv2.getWindowProperty("Flux Vidéo Niryo", cv2.WND_PROP_VISIBLE) < 1:
            break

        # Convertir l'image en espace de couleur HSV
        image_hsv = cv2.cvtColor(img_raw, cv2.COLOR_BGR2HSV)

        lower1 = np.array([0, 100, 20])
        upper1 = np.array([30, 255, 255])


        # Création des masques pour les deux plages de couleur rouge
        mask = cv2.inRange(image_hsv, lower1, upper1)

        # Trouver les contours des pièces
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Dessiner les contours autour des pièces en bleu sur l'image filtrée
        img_with_contours = cv2.drawContours(img_raw.copy(), contours, -1, (255, 0, 0), 2)
        
        # Calculer les coordonnées du centre de l'image
        height, width, _ = img_with_contours.shape
        center_x = width // 2
        center_y = height // 2
        height_vector = np.array([0, height])
        width_vector = np.array([width, 0])

    # Calculer le point médian entre les deux vecteurs
        median_point = (height_vector + width_vector) / 2

    # Calculer la bissectrice
        bisector_camera = median_point / np.linalg.norm(median_point)

    # Longueur des axes du repère
        axis_length = min(width, height) // 4

    # Coordonnées des extrémités des axes x et y par rapport au centre de l'image
        x_axis_start = (center_x - axis_length, center_y)
        x_axis_end = (center_x + axis_length, center_y)
        y_axis_start = (center_x, center_y - axis_length)
        y_axis_end = (center_x, center_y + axis_length)

    # Dessiner les axes x et y sur l'image
        cv2.line(img_with_contours, x_axis_start, x_axis_end, (0, 0, 255), 2)  # Rouge pour l'axe x
        cv2.line(img_with_contours, y_axis_start, y_axis_end, (0, 255, 0), 2)  # Vert pour l'axe y

        # Liste pour stocker les angles calculés pour les contours actuels
        angles_camera_to_angles = []

        # Boucle sur chaque contour
        for contour in contours:
            # Approximer le contour
            epsilon = 0.02 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)

            # Identifier les angles droits dans l'approximation du contour
            for i in range(len(approx)):
                p1 = approx[i][0]
                p2 = approx[(i + 1) % len(approx)][0]
                p3 = approx[(i + 2) % len(approx)][0]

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
                    
                    # Vérifier si le point p4 est à l'intérieur des dimensions de mask
                    if 0 <= p4[1] < mask.shape[0] and 0 <= p4[0] < mask.shape[1]:
                        # Vérifier si le point p4 est dans une zone rouge du masque
                        if mask[p4[1], p4[0]] != 255:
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
        if area > 400:  # ajustez la taille minimale de la pièce selon vos besoins
            cv2.drawContours(img_with_contours, [contour], -1, (0, 0, 255), 2)

            # Trouver le centre de la pièce
            M = cv2.moments(contour)
            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])

                # Afficher les coordonnées du centre de la pièce
                cv2.putText(img_with_contours, f'({cx}, {cy})', (cx - 20, cy - 20),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

                # Calculer la distance et l'afficher
                taille_objet_pixels = max(cv2.arcLength(contour, True), 1)
                distance = calculer_distance(taille_objet_pixels)
                cv2.putText(img_with_contours, f'Distance: {distance:.2f} m', (cx - 20, cy + 20),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

                # Coordonnées 3D par rapport à la caméra
                coord_3d = np.array([[cx, cy, distance]])

                # Projection des coordonnées 3D dans le repère 2D de l'image
                rotation_vector = np.zeros((3, 1))
                translation_vector = np.zeros((3, 1))

                coord_2d = projeter_coord_3d_vers_2d(coord_3d, rotation_vector, translation_vector, camera_matrix)

                # Afficher les coordonnées 3D sur l'image
                cv2.putText(img_with_contours, f'({coord_3d[0, 0]:.2f}, {coord_3d[0, 1]:.2f}, {coord_3d[0, 2]:.2f})',
                            (coord_2d[0] - 20, coord_2d[1] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

            










        # Affichage de l'image avec les contours des pièces, les lignes de bissectrice et les angles
        cv2.imshow("Flux Vidéo Niryo", img_with_contours)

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

        robot.move_pose(x, y,((0.36*30/0.13)/10), 0.0, 1.57, -0.2)
        # Attendre une pression de touche pour quitter la boucle
        key = cv2.waitKey(1)
        if key == ord('q'):  # Quitter la boucle sur 'q'
            break

        robot.move_pose(x, y,((0.36*30/0.13)/10), 0.0, 1.57, -0.2)

       
    robot.pull_air_vacuum_pump() 
   
    #robot.pull_air_vacuum_pump()
    #robot.push_air_vacuum_pump()

    robot.move_pose(x, y, 0.25, 0.0, 1.57, -0.2)

    robot.move_pose(0.25, 0, 0.25, 0.0, 1.57, -0.2)

    robot.move_pose(yellow_pose)
    #robot.move_pose(0.208, 0.011, 0.036,  3.068, 1.464, -3.006)

    



    robot.push_air_vacuum_pump()

    robot.move_pose(0.25, 0, 0.25, 0.0, 1.57, -0.2)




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
