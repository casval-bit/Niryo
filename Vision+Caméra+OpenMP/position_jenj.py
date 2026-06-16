import cv2
import numpy as np
from pyniryo import *

# Définir la taille réelle de l'objet en mètres
taille_reelle_objet = 0.1  # À remplacer par la taille réelle de votre objet

# Définir la focale de la caméra en pixels (à remplacer par la valeur appropriée)
focale_camera = 1000.0
# focale_camera = 5000.0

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

# Définir la position de la caméra dans le repère 3D
camera_position = np.array([0, 0, 0])
x_moy = 320
y_moy = 240

# Initialiser les variables pour les coordonnées du barycentre par couleur
cx1_rouge, cy1_rouge = None, None
cx1_vert, cy1_vert = None, None
cx1_bleu, cy1_bleu = None, None
cx1_jaune, cy1_jaune = None, None

# Définir la taille minimale du contour de la pièce
min_contour_area = 400  # À ajuster selon vos besoins

observation_pose = PoseObject(x=0.25, y=0.0, z=-0.0, roll=0.0, pitch=1.57, yaw=-0.2)
def projeter_coord_3d_vers_2d(coord_3d, rotation_vector, translation_vector, camera_matrix):
    # Utiliser cv2.projectPoints pour projeter les coordonnées 3D dans l'image 2D
    coord_2d, _ = cv2.projectPoints(coord_3d, rotation_vector, translation_vector, camera_matrix, None)
    return tuple(coord_2d[0].astype(int).ravel())

def calculer_distance(taille_objet_pixels):
    # Calculer la distance en utilisant la formule de la lentille
    distance = (taille_reelle_objet * focale_camera) / taille_objet_pixels
    return distance

def detect_piece_position():
    x = 0.25
    y = 0.0
    z = 0.25
    yaw =-0.2 
    """
    # Ouvrir la capture vidéo de la webcam (index 0 par défaut)
    cap = cv2.VideoCapture(0)

    # Vérifier si la capture vidéo est ouverte correctement
    if not cap.isOpened():
        print("Erreur: Impossible d'ouvrir la capture vidéo.")
        return
    """
    # Définir les plages de couleurs HSV pour la détection de couleur
    plages_couleurs = {
        "rouge": (np.array([0, 100, 100]), np.array([40, 255, 255])),}
        
    """
        "vert": (np.array([40, 40, 40]), np.array([80, 255, 255])),
        "bleu": (np.array([105, 50, 50]), np.array([135, 255, 255])),
        "jaune": (np.array([20, 100, 100]), np.array([30, 255, 255]))
    """
    

    # Initialiser la liste des rectangles orange
    orange_rectangles = []
    x_pos = 0
    y_pos = 0
    while ((x_pos == 0) and (y_pos == 0)):
        img_compressed = robot.get_img_compressed()

        # Décompresser l'image
        img_raw = uncompress_image(img_compressed)

        # Convertir l'image en espace de couleur HSV
        hsv_image = cv2.cvtColor(img_raw, cv2.COLOR_BGR2HSV)
        # Vérifier si la lecture du cadre est réussie

        # Convertir l'image en espace de couleur HSV
                # Convertir l'image en espace de couleur HSV
        hsv_image = cv2.cvtColor(img_raw, cv2.COLOR_BGR2HSV)

        # Dessiner le quadrillage
        grid_size = 25  # ajustez la taille du quadrillage selon vos besoins
        for i in range(0, img_raw.shape[1], grid_size):
            cv2.line(img_raw, (i, 0), (i, img_raw.shape[0]), (0, 255, 0), 1)
        for j in range(0, img_raw.shape[0], grid_size):
            cv2.line(img_raw, (0, j), (img_raw.shape[1], j), (0, 255, 0), 1)


        for color_name, (lower, upper) in plages_couleurs.items():
            # Créer le masque pour la plage de couleur actuelle
            mask = cv2.inRange(hsv_image, lower, upper)
            # Appliquer l'ouverture morphologique pour éliminer les petits bruits
            kernel = np.ones((5, 5), np.uint8)
            mask_opened = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            # Trouver les contours dans le masque de couleur
            contours, _ = cv2.findContours(mask_opened, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

 
            # Dessiner les contours des pièces détectées
            for contour in contours:
                approx = cv2.approxPolyDP(contour, 0.02 * cv2.arcLength(contour, True), True)
                if len(approx) == 4 and cv2.contourArea(contour) > min_contour_area:
                    orange_rectangles.append(contour)

                    # Dessiner les rectangles orange sur l'image
                    img_raw = img_raw.copy()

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

                # Calculer le rectangle encadrant la pièce
                rect = cv2.minAreaRect(contour)
                box = cv2.boxPoints(rect)
                box = np.int0(box)
                # Dessiner l'encadrement de la pièce avec un rectangle orange
                cv2.drawContours(img_raw, [box], 0, (0, 165, 255), 4)

                # Calculer les coordonnées du centre du rectangle
                cX = int(rect[0][0])
                cY = int(rect[0][1])

                # Dessiner le repère par rapport à l'origine de la caméra
                cv2.arrowedLine(img_raw, (cX, cY), (int(cX + 50), cY), (0, 0, 255), 2)  # Axe X (rouge)
                cv2.arrowedLine(img_raw, (cX, cY), (cX, int(cY + 50)), (0, 255, 0), 2)  # Axe Y (vert)

                # Calculer l'angle par rapport à l'encadrement de la pièce
                angle = rect[2]
                if angle > 90:
                    angle -= 180

                # Afficher l'angle à côté du rectangle encadrant la pièce
                cv2.putText(img_raw, f"Angle: {angle:.2f} deg", (cX + 20, cY), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
                area = cv2.contourArea(contour)

                if area > 400:  # ajustez la taille minimale de la pièce selon vos besoins
                    cv2.drawContours(img_raw, [contour], -1, (0, 0, 255), 2)
   
                    # Trouver le centre de la pièce
                    M = cv2.moments(contour)
                    if M["m00"] != 0:
                        cx = int(M["m10"] / M["m00"])
                        cy = int(M["m01"] / M["m00"])
                        cx1 = cx - 320
                        cy1 = -(cy - 240)
 
                    # Assigner les coordonnées du barycentre en fonction de la couleur détectée
                        if color_name == "rouge":
                            global cx1_rouge, cy1_rouge
                            cx1_rouge, cy1_rouge = cx1, cy1
                        elif color_name == "vert":
                            global cx1_vert, cy1_vert
                            cx1_vert, cy1_vert = cx1, cy1
                        elif color_name == "bleu":
                            global cx1_bleu, cy1_bleu
                            cx1_bleu, cy1_bleu = cx1, cy1
                        elif color_name == "jaune":
                            global cx1_jaune, cy1_jaune
                            cx1_jaune, cy1_jaune = cx1, cy1
 
                    # Afficher les coordonnées du centre de la pièce
                        print(f"({color_name}): ({cx1}, {cy1})")
   
                        cv2.putText(img_raw, f'({cx1}, {cy1})', (cx - 20, cy - 20),cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
                        cv2.putText(img_raw, f'({color_name})', (cx - 30, cy - 30),cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
                        # Calculer la distance et l'afficher
                        taille_objet_pixels = max(cv2.arcLength(contour, True), 1)
                        distance = calculer_distance(taille_objet_pixels)
                        cv2.putText(img_raw, f'Distance: {distance:.2f} m', (cx - 20, cy + 20),cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

                    # Coordonnées 3D par rapport à la caméra
                        coord_3d = np.array([[cx, cy, distance]])

                    # Projection des coordonnées 3D dans le repère 2D de l'image
                    rotation_vector = np.zeros((3, 1))
                    translation_vector = np.zeros((3, 1))
                    camera_matrix = np.array([[focale_camera, 0, img_raw.shape[1] / 2],
                                              [0, focale_camera, img_raw.shape[0] / 2],
                                              [0, 0, 1]])

                    coord_2d = projeter_coord_3d_vers_2d(coord_3d, rotation_vector, translation_vector, camera_matrix)
 
                    # Afficher les coordonnées 3D sur l'image
                    cv2.putText(img_raw, f'({coord_3d[0, 0]:.2f}, {coord_3d[0, 1]:.2f}, {coord_3d[0, 2]:.2f})',
                                (coord_2d[0] - 20, coord_2d[1] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255),2)
                    
                    # Calculer les déplacements en fonction de la position de la pièce
                    dx = 0
                    dy = 0

                    if (-250 < cy < (200-10)):
                        dx = 0.005
                    elif ((200+10) < cy < 900):
                        dx = -0.015
                    else:
                        x_pos = 1
                                      
                    if (-10 < cx < (300-10)):
                        dy = 0.01
                    elif ((300+10) < cx < 550):
                        dy = -0.015
                    else:
                        y_pos = 1

                    
                    # Mettre à jour la position du robot
                    x += dx
                    y += dy 
                    robot.move_pose(x, y, z, 0.0, 1.57, -0.2)


             # Afficher le cadre résultant
            cv2.imshow("Grid and Piece Detection", img_raw)

            # Quitter la boucle si la touche 'q' est enfoncée
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Libérer la capture vidéo
    #cap.release()
    cv2.destroyAllWindows()

# Appeler la fonction pour démarrer la détection en direct
detect_piece_position()
