import rospy
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
import numpy as np

# Définir la taille réelle de l'objet en mètres
taille_reelle_objet = 0.1  # À remplacer par la taille réelle de votre objet

# Définir la focale de la caméra en pixels (à remplacer par la valeur appropriée)
focale_camera = 1000.0
# focale_camera = 5000.0

# Définir la position de la caméra dans le repère 3D
camera_position = np.array([0, 0, 0])
x_moy = 320
y_moy = 240

# Initialiser les variables pour les coordonnées du barycentre par couleur
cx1_rouge, cy1_rouge = None, None
cx1_vert, cy1_vert = None, None
cx1_bleu, cy1_bleu = None, None
cx1_jaune, cy1_jaune = None, None

cy = None
cx = None


def calculer_distance(taille_objet_pixels):
    # Calculer la distance en utilisant la formule de la lentille
    distance = (taille_reelle_objet * focale_camera) / taille_objet_pixels
    return distance

def projeter_coord_3d_vers_2d(coord_3d, rotation_vector, translation_vector, camera_matrix):
    # Utiliser cv2.projectPoints pour projeter les coordonnées 3D dans l'image 2D
    coord_2d, _ = cv2.projectPoints(coord_3d, rotation_vector, translation_vector, camera_matrix, None)
    return tuple(coord_2d[0].astype(int).ravel())

def process_image(img_raw):
    # Définir les plages de couleurs HSV pour la détection de couleur
    plages_couleurs = {
        "rouge": (np.array([0, 100, 100]), np.array([10, 255, 255])),
        "vert": (np.array([40, 40, 40]), np.array([80, 255, 255])),
        "bleu": (np.array([105, 50, 50]), np.array([135, 255, 255])),
        "jaune": (np.array([20, 100, 100]), np.array([30, 255, 255]))
    }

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
            area = cv2.contourArea(contour)
            if area > 400:  # ajustez la taille minimale de la pièce selon vos besoins
                cv2.drawContours(img_raw, [contour], -1, (0, 0, 255), 2)

                # Trouver le centre de la pièce
                M = cv2.moments(contour)
                if M["m00"] != 0:
                    global cx, cy
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                    cx1 = cx - 320
                    cy1 = -(cy - 240)

                # Calculer la distance et l'afficher
                taille_objet_pixels = max(cv2.arcLength(contour, True), 1)
                distance = calculer_distance(taille_objet_pixels)

                # Coordonnées 3D par rapport à la caméra
                coord_3d = np.array([[cx, cy, distance]])

                # Projection des coordonnées 3D dans le repère 2D de l'image
                rotation_vector = np.zeros((3, 1))
                translation_vector = np.zeros((3, 1))
                camera_matrix = np.array([[focale_camera, 0, img_raw.shape[1] / 2],
                                          [0, focale_camera, img_raw.shape[0] / 2],
                                          [0, 0, 1]])

                coord_2d = projeter_coord_3d_vers_2d(coord_3d, rotation_vector, translation_vector, camera_matrix)

                # Créer la variable de forme matricielle pour la pièce
                piece = [
                    "cx: {}".format(cx),
                    "cy: {}".format(cy),
                    "ALPHA: {}".format(45),  # Exemple de valeur pour l'angle ALPHA
                    "couleur: {}".format(color_name)
                ]
                #print(piece)

                # Convertir la variable de forme matricielle en chaîne de caractères
                piece_str = '\n'.join(piece)
                
                # Afficher les coordonnées 3D sur l'image
                cv2.putText(img_raw, f'({coord_3d[0, 0]:.2f}, {coord_3d[0, 1]:.2f}, {coord_3d[0, 2]:.2f})',(coord_2d[0] - 20, coord_2d[1] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255),2)
                return piece_str, img_raw

    return None, img_raw

def image_callback(data):

    bridge = CvBridge()

    img_raw = bridge.imgmsg_to_cv2(data, "bgr8")

    piece_data, img_with_contours = process_image(img_raw)

    if (piece_data != None):
        print("\n\n\n information de la piece:")
        print(piece_data) #"information de la pièce:\n", piece_data)

        # Afficher le cadre résultant
        cv2.imshow("Grid and Piece Detection", img_with_contours)

        # Quitter la boucle si la touche 'q' est enfoncée
        if cv2.waitKey(1) & 0xFF == ord('q'):
            cv2.destroyAllWindows()
        


def image_subscriber():

    rospy.Subscriber('robot_camera_image', Image, image_callback)
    rospy.spin()


def piece_publisher(piece_data):

    piece_publisher = rospy.Publisher('piece_data', String, queue_size=10)
    rate = rospy.Rate(10)
    

    if (piece_data != None):
       piece_publisher.publish(piece_data)
    rate.sleep()

if __name__ == '__main__':

    rospy.init_node('piece_publisher', anonymous=True)
    image_subscriber()
    piece_publisher(piece_data)

    
