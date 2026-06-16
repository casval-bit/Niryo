import speech_recognition as sr
from pyniryo import *
import time 
import gtts as gt 
from std_msgs.msg import String
import rospy


"""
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
"""

def publisher(message):
    rospy.init_node('Node_VOC', anonymous=True)
    pub = rospy.Publisher('message_VOC', String, queue_size=10)
    rate = rospy.Rate(1)  # 1 message par seconde

    while not rospy.is_shutdown():
        
        #message = "Hello ROS!"
        rospy.loginfo("Retour du message vocal: %s", message)
        pub.publish(message)
        rate.sleep()
        

if __name__ == "__main__":



    while (1):
        
        time.sleep(1)
        
        #message = detecter_voix()
        
        message = "canard"
        
        publisher(message)
        
