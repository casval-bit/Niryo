import speech_recognition as sr
from pyniryo import *
import time 
import gtts as gt 
from std_msgs.msg import String

def detecter_voix():
    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        print("Dites quelque chose...")
        recognizer.adjust_for_ambient_noise(source)  
        audio = recognizer.listen(source, timeout=5)

    try:
        texte = recognizer.recognize_google(audio, language="fr-FR")
        print("Vous avez dit : " + texte)
        return texte
    except sr.UnknownValueError:
        print("Impossible de comprendre l'audio")
    except sr.RequestError as e:
        print("Erreur lors de la requête à Google Speech Recognition service; {0}".format(e))

        

if __name__ == "__main__":



    while(1) : 
        
        commande = detecter_voix()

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


        
