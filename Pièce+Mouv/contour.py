import cv2
import numpy as np
from pyniryo import *

def compare_images_contours(image1, image2, threshold=0.1):
    # Appliquer la détection de contours (utilisation de Canny ici)
    edges1 = cv2.Canny(image1, 100, 200)
    edges2 = cv2.Canny(image2, 100, 200)

    # Calculer les moments de Hu pour représenter les formes des contours
    moments1 = cv2.HuMoments(cv2.moments(edges1)).flatten()
    moments2 = cv2.HuMoments(cv2.moments(edges2)).flatten()

    # Calculer la similarité entre les moments de Hu
    similarity = cv2.matchShapes(moments1, moments2, cv2.CONTOURS_MATCH_I2, 0.0)

    # Comparer la similarité avec le seuil
    if similarity < threshold:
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
