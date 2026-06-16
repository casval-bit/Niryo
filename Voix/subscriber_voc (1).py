import speech_recognition as sr
from pyniryo import *
import time 
import gtts as gt 
from std_msgs.msg import String
import rospy

Message = ""

def callback(data):
    global Message
    Message = data.data
    rospy.loginfo("Received: %s", Message)

    
def subscriber():
    rospy.Subscriber('message_VOC', String, callback)

        

if __name__ == "__main__":

    rospy.init_node('node_VOC', anonymous=True)
    subscriber()
    
    while(1):
        time.sleep(1)
        rospy.sleep(1)
        print("message",Message)
        if (Message != ""):
            commande = Message
            Message = ""
            print(commande)
            if commande == "observation":
                robot = NiryoRobot("169.254.200.200")
                robot.calibrate_auto()
                robot.move_joints([0.00, 0.08, -0.11, -0.06, -1.46, 2.53])
	
            if commande == "en haut":
                robot = NiryoRobot("169.254.200.200")
                robot.calibrate_auto()
                robot.move_joints([-0.02, -0.51, 0.09, -0.07, -1.17, 2.53])
	
            	# Close the connection
	
            if commande == "en bas":
                robot = NiryoRobot("169.254.200.200")
                robot.calibrate_auto()
                robot.move_joints([-0.01, -0.02, -0.22, -0.01, -1.27, 2.53])
	
            	# Close the connection
  	
	
            if commande == "à gauche":
        	      robot = NiryoRobot("169.254.200.200")
        	      robot.calibrate_auto()
        	      robot.move_joints([-0.12, -0.31 , -0.13, -0.10, -1.17, 2.53])
	
            	# Close the connection
 	
	
            if commande == "à droite":
                robot = NiryoRobot("169.254.200.200")
                robot.calibrate_auto()
                robot.move_joints([0.14, -0.33, -0.13, -0.09, -1.17, 2.53])
	
        	# Close the connection
	
            if commande == "quitter":
            	break
