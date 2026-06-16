import cv2
import numpy as np
from pyniryo import *

observation_pose = PoseObject(
    x=0.25, y=0.0, z=0.25,
    roll=0.0, pitch=1.57, yaw=-0.2,
)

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

def detect_piece_position():
    # Se connecter au robot
    robot = NiryoRobot("169.254.200.200")
    robot.calibrate_auto()

    # Déplacer le robot à la position d'observation
    robot.move_pose(observation_pose)

    # Créer la fenêtre pour l'affichage du flux vidéo
    cv2.namedWindow("Flux Vidéo Niryo", cv2.WINDOW_NORMAL)


    while True:
        img_compressed = robot.get_img_compressed()

        # Décompresser l'image
        frame = uncompress_image(img_compressed)

        # Vérifier si la fenêtre existe encore
        if cv2.getWindowProperty("Flux Vidéo Niryo", cv2.WND_PROP_VISIBLE) < 1:
            break

        # Convertir le cadre en niveaux de gris
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Appliquer un flou pour réduire le bruit
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)

        # Détecter les contours avec l'algorithme de Canny
        edges = cv2.Canny(blurred, 50, 150)

        # Trouver les contours dans l'image
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Dessiner le quadrillage
        grid_size = 25  # ajustez la taille du quadrillage selon vos besoins
        for i in range(0, frame.shape[1], grid_size):
            cv2.line(frame, (i, 0), (i, frame.shape[0]), (0, 255, 0), 1)
        for j in range(0, frame.shape[0], grid_size):
            cv2.line(frame, (0, j), (frame.shape[1], j), (0, 255, 0), 1)

        # Calculer la moitié de la largeur et de la hauteur du quadrillage
        half_grid_width = frame.shape[1] / 2
        half_grid_height = frame.shape[0] / 2

        # Définir la matrice de la caméra avec le centre ajusté
        camera_matrix = np.array([[focale_camera, 0, half_grid_width],
                                  [0, focale_camera, half_grid_height],
                                  [0, 0, 1]])

        # Dessiner les contours des pièces détectées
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
                    cv2.putText(frame, f'({cx}, {cy})', (cx - 20, cy - 20),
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

                    coord_2d = projeter_coord_3d_vers_2d(coord_3d, rotation_vector, translation_vector, camera_matrix)

                    # Afficher les coordonnées 3D sur l'image
                    cv2.putText(frame, f'({coord_3d[0, 0]:.2f}, {coord_3d[0, 1]:.2f}, {coord_3d[0, 2]:.2f})',
                                (coord_2d[0] - 20, coord_2d[1] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

        # Afficher le cadre résultant
        cv2.imshow("Grid and Piece Detection", frame)

        # Quitter la boucle si la touche 'q' est enfoncée
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Libérer la capture vidéo et fermer les fenêtres
    cap.release()
    cv2.destroyAllWindows()

# Appeler la fonction pour démarrer la détection en direct
detect_piece_position()
