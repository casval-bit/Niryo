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
    print("reçu", Message)  # Déplacez l'impression ici
     
def subscriber():
    rospy.init_node('node_VOC', anonymous=True)
    rospy.Subscriber('message_VOC', String, callback)
    #rospy.spin()

        

if __name__ == "__main__":



    while(1):
    
        
        
        subscriber()
        time.sleep(1)
        print("reçut",Message)
    
        commande = Message

    
        """
        if commande == "observation":

                robot = NiryoRobot("169.254.200.200")
                robot.calibrate_auto()
                robot.move_joints([0.00, 0.08, -0.11, -0.06, -1.46, 2.53])


            

        # Close the connection


        if commande == "en haut":
        
 

            # Move the robot joints based on your requirements
            robot.move_joints([-0.02, -0.51, 0.09, -0.07, -1.17, 2.53])

            # Close the connection

        if commande == "en bas":



        # Move the robot joints based on your requirements
            robot.move_joints([-0.01, -0.02, -0.22, -0.01, -1.27, 2.53])

            # Close the connection
  

        if commande == "à gauche":


        
        # Move the robot joints based on your requirements
            robot.move_joints([-0.12, -0.31 , -0.13, -0.10, -1.17, 2.53])

            # Close the connection
 

        if commande == "à droite":


            # Move the robot joints based on your requirements
            robot.move_joints([0.14, -0.33, -0.13, -0.09, -1.17, 2.53])

        # Close the connection

        if commande == "quitter":
            break 
      
        """

        
