import cv2
import numpy as np
from pyniryo import *

def compare_color_histograms(image1, image2, threshold=0.9):
    # Convertir les images en espaces de couleurs HSV
    hsv1 = cv2.cvtColor(image1, cv2.COLOR_BGR2HSV)
    hsv2 = cv2.cvtColor(image2, cv2.COLOR_BGR2HSV)

    # Calculer les histogrammes des couleurs
    hist1 = cv2.calcHist([hsv1], [0, 1], None, [180, 256], [0, 180, 0, 256])
    hist2 = cv2.calcHist([hsv2], [0, 1], None, [180, 256], [0, 180, 0, 256])

    # Normaliser les histogrammes
    hist1 = cv2.normalize(hist1, hist1, 0, 1, cv2.NORM_MINMAX)
    hist2 = cv2.normalize(hist2, hist2, 0, 1, cv2.NORM_MINMAX)

    # Calculer la corrélation entre les deux histogrammes
    correlation = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)

    # Comparer la corrélation avec le seuil
    if correlation > threshold:
        return True
    else:
        return False

# - Constantes
workspace_name = "workspace_1"  # Nom de l'espace de travail du robot
robot_ip_address = "169.254.200.200"

# La pose à partir de laquelle le traitement d'image est effectué
observation_pose = PoseObject(
    x=0.16, y=0.0, z=0.35,
    roll=0.0, pitch=1.57, yaw=0.0,
)
# Pose de placement
place_pose = PoseObject(
    x=0.0, y=-0.2, z=0.12,
    roll=0.0, pitch=1.57, yaw=-1.57
)

# - Initialisation

# Se connecter au robot
robot = NiryoRobot(robot_ip_address)
# Calibrer le robot si nécessaire
robot.calibrate_auto()
# Mettre à jour l'outil
robot.update_tool()

# Charger l'image de référence
image = cv2.imread('/Users/mathistelle/IATIC/myenv/Nyrio/animal-before.jpg')  # Laisser les couleurs en RGB

if image is None:
    print("L'image de référence n'a pas pu être chargée.")
    exit()
else:
    # Obtenir les dimensions de l'image
    height, width = image.shape[:2]

    # Diviser l'image en 4 parties égales
    top_left = image[0:height//2, 0:width//2]
    top_right = image[0:height//2, width//2:]
    bottom_left = image[height//2:, 0:width//2]
    bottom_right = image[height//2:, width//2:]

    # Enregistrer les images découpées
    cv2.imwrite('top_left.jpg', top_left)
    cv2.imwrite('top_right.jpg', top_right)
    cv2.imwrite('bottom_left.jpg', bottom_left)
    cv2.imwrite('bottom_right.jpg', bottom_right)
    P = ['top_left.jpg', 'top_right.jpg', 'bottom_left.jpg', 'bottom_right.jpg']

# Ouvrir la capture vidéo de la webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Erreur: Impossible d'ouvrir la webcam.")
    exit()

while True:
    # Lire un cadre du flux vidéo
    ret, frame = cap.read()

    if not ret:
        print("Erreur: Impossible de lire le cadre.")
        break

    # Obtenir les dimensions du cadre
    height1, width1 = frame.shape[:2]

    # Redimensionner les parties de l'image de référence pour qu'elles aient la même taille que les parties de l'image de la webcam
    top_left_ref = cv2.resize(top_left, (width1 // 2, height1 // 2))
    top_right_ref = cv2.resize(top_right, (width1 // 2, height1 // 2))
    bottom_left_ref = cv2.resize(bottom_left, (width1 // 2, height1 // 2))
    bottom_right_ref = cv2.resize(bottom_right, (width1 // 2, height1 // 2))

    # Diviser l'image de la webcam en 4 parties égales
    top_left_frame = frame[0:height1//2, 0:width1//2]
    top_right_frame = frame[0:height1//2, width1//2:]
    bottom_left_frame = frame[height1//2:, 0:width1//2]
    bottom_right_frame = frame[height1//2:, width1//2:]

    # Comparer les parties de l'image de référence avec les parties de l'image de la webcam
    similar_top_left = compare_color_histograms(top_left_frame, top_left_ref)
    similar_top_right = compare_color_histograms(top_right_frame, top_right_ref)
    similar_bottom_left = compare_color_histograms(bottom_left_frame, bottom_left_ref)
    similar_bottom_right = compare_color_histograms(bottom_right_frame, bottom_right_ref)

    # Afficher les résultats
    if similar_top_left:
        print("Top Left : Les images sont similaires.")
    if similar_top_right:
        print("Top Right : Les images sont similaires.")
    if similar_bottom_left:
        print("Bottom Left : Les images sont similaires.")
    if similar_bottom_right:
        print("Bottom Right : Les images sont similaires.")

    # Afficher les images de la webcam
    cv2.imshow('Webcam', frame)

    # Quitter la boucle lorsque la touche 'q' est pressée
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Libérer les ressources
cap.release()
cv2.destroyAllWindows()

# Fermer la connexion du robot
robot.close_connection()
