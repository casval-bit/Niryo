from pyniryo import *
import cv2
import numpy as np







# Définir la taille réelle de l'objet en mètres
taille_reelle_objet = 0.1  # À remplacer par la taille réelle de votre objet

# Définir la focale de la caméra en pixels (à remplacer par la valeur appropriée)
focale_camera = 1000.0
#focale_camera = 5000.0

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










def rouge()
    # Se connecter au robot
    robot = NiryoRobot("169.254.200.200")
    robot.calibrate_auto()

    # Déplacer le robot à la position d'observation
    robot.move_pose(observation_pose)

    # Créer la fenêtre pour l'affichage du flux vidéo
    # Créer la fenêtre pour l'affichage du flux vidéo
    cv2.namedWindow("Flux Vidéo Niryo", cv2.WINDOW_NORMAL)
    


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
        contours, _ = cv2.findContours(full_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Dessiner les contours autour des pièces en bleu sur l'image filtrée
        img_with_contours = cv2.drawContours(img_raw.copy(), contours, -1, (255, 0, 0), 2)
        
        grid_size = 25  # ajustez la taille du quadrillage selon vos besoins
        for i in range(0, img_raw.shape[1], grid_size):
            cv2.line(img_raw, (i, 0), (i, img_raw.shape[0]), (0, 255, 0), 1)
        for j in range(0, img_raw.shape[0], grid_size):
            cv2.line(img_raw, (0, j), (img_raw.shape[1], j), (0, 255, 0), 1)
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

        # Dessiner le quadrillage
        grid_size = 25  # ajustez la taille du quadrillage selon vos besoins
        for i in range(0, frame.shape[1], grid_size):
            cv2.line(frame, (i, 0), (i, frame.shape[0]), (0, 255, 0), 1)
        for j in range(0, frame.shape[0], grid_size):
            cv2.line(frame, (0, j), (frame.shape[1], j), (0, 255, 0), 1)
                    
        # Boucle sur chaque contour
        for contour in contours:
        
        
        
        
        
        
        
        
        area = cv2.contourArea(contour)
            if area > 400:  # ajustez la taille minimale de la pièce selon vos besoins
                cv2.drawContours(frame, [contour], -1, (0, 0, 255), 2)

                # Trouver le centre de la pièce
                M = cv2.moments(contour)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])

                    # Afficher les coordonnées du centre de la pièce
                    cv2.putText(frame, f'(x = {cx}, y = {cy})', (cx - 20, cy - 20),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

                    # Calculer la distance et l'afficher
                    taille_objet_pixels = max(cv2.arcLength(contour, True), 1)
                    distance = calculer_distance(taille_objet_pixels)
                    cv2.putText(frame, f'Distance: {distance:.2f} m', (cx - 20, cy + 20),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

                    # Coordonnées 3D par rapport à la caméra
                    coord_3d = np.array([[cx, cy, distance]])

                    # Projection des coordonnées 3D dans le repère 2D de l'image
                    rotation_vector = np.zeros((3, 1))
                    translation_vector = np.zeros((3, 1))
                    camera_matrix = np.array([[focale_camera, 0, frame.shape[1] / 2],
                                              [0, focale_camera, frame.shape[0] / 2],
                                              [0, 0, 1]])

                    coord_2d = projeter_coord_3d_vers_2d(coord_3d, rotation_vector, translation_vector, camera_matrix)

                    # Afficher les coordonnées 3D sur l'image
                    cv2.putText(frame, f'({coord_3d[0, 0]:.2f}, {coord_3d[0, 1]:.2f}, {coord_3d[0, 2]:.2f})',
                                (coord_2d[0] - 20, coord_2d[1] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)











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

        # Affichage de l'image avec les contours des pièces, les lignes de bissectrice et les angles
        cv2.imshow("Flux Vidéo Niryo", img_with_contours)

        # Attendre une pression de touche pour quitter la boucle
        key = cv2.waitKey(1)
        if key == ord('q'):  # Quitter la boucle sur 'q'
            break


if __name__ == "__main__":
    observation_pose = PoseObject(
        x=0.25, y=0.0, z=0.25,
        roll=0.0, pitch=1.57, yaw=-0.2,
    )

    rouge()
    # Fermer la fenêtre OpenCV et déconnecter le robot
    cv2.destroyAllWindows()
    robot.close_connection()
