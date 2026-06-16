import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np
from pyniryo import *
import time


# Configuration initiale et connexion au robot
# Connect to robot
robot_ip_address = "169.254.200.200" # Robot address
robot = NiryoRobot(robot_ip_address)
# Changing tool
robot.update_tool()
# Calibrate robot if robot needs calibration
robot.calibrate_auto()

observation_pose = PoseObject(x=0.25, y=0.0, z=0.25, roll=0.0, pitch=1.57, yaw=-0.2)
cy = None
cx = None

def piece_callback(data):
    piece_data = json.loads(data.data)
    rospy.loginfo("Données de la pièce reçues : %s", piece_data)
    

    cx = piece_data['cx']
    cy = piece_data['cy']
    ALPHA = piece_data['ALPHA']
    couleur = piece_data['couleur']
    print(cx,cy,ALPHA,couleur)
    print(piece_data)
    
def piece_subscriber():
    rospy.init_node('piece_subscriber', anonymous=True)
    rospy.Subscriber('piece_data', String, piece_callback)
    rospy.spin()




def video_publisher():
    rospy.init_node('camera_publisher', anonymous=True)
    rate = rospy.Rate(10)  # Définir la fréquence de publication
    bridge = CvBridge()
    pub = rospy.Publisher('robot_camera_image', Image, queue_size=10)
    print("publication réussi")

    while not rospy.is_shutdown():
        img_compressed = robot.get_img_compressed()
        img_raw = uncompress_image(img_compressed)
        image_message = bridge.cv2_to_imgmsg(img_raw, encoding="bgr8")
        pub.publish(image_message)
        rate.sleep()
        

if __name__ == '__main__':
    robot.move_pose(observation_pose)
    video_publisher()
    time.sleep(1)
    print("1")
    piece_subscriber()
    print(piece_data)

    
