import speech_recognition as sr
from pyniryo import NiryoRobot
import time
import gtts as gt



from flask import Flask, request

app = Flask(__name__)


def detecter_voix(audio_file):
    recognizer = sr.Recognizer()

    with sr.AudioFile(audio_file) as source:
        print("Processing audio file...")
        audio = recognizer.record(source)

    try:
        texte = recognizer.recognize_google(audio, language="fr-FR")
        print("Vous avez dit : " + texte)
        return texte
    except sr.UnknownValueError:
        print("Impossible de comprendre l'audio")
    except sr.RequestError as e:
        print("Erreur lors de la requête à Google Speech Recognition service; {0}".format(e))

    
@app.route('/', methods=['GET'])
def index():
    return 'Welcome to the root URL!'

@app.route('/command', methods=['POST'])
def command():
    if request.method == 'POST':
        if 'file' not in request.files:
            return 'No file part', 400

        file = request.files['file']
        if file.filename == '':
            return 'No selected file', 400

        # Your existing code for handling POST requests to the /command endpoint
        commande = detecter_voix(file)
        if commande == "observation":
            robot = NiryoRobot("169.254.200.200")
            robot.calibrate_auto()
            robot.move_joints([0.00, 0.08, -0.11, -0.06, -1.46, 2.53])
            robot.close()
        elif commande == "en haut":
            robot = NiryoRobot("169.254.200.200")
            robot.move_joints([-0.02, -0.51, 0.09, -0.07, -1.17, 2.53])
            robot.close()
        elif commande == "en bas":
            robot = NiryoRobot("169.254.200.200")
            robot.move_joints([-0.01, -0.02, -0.22, -0.01, -1.27, 2.53])
            robot.close()
        elif commande == "à gauche":
            robot = NiryoRobot("169.254.200.200")
            robot.move_joints([-0.12, -0.31 , -0.13, -0.10, -1.17, 2.53])
            robot.close()
        elif commande == "à droite":
            robot = NiryoRobot("169.254.200.200")
            robot.move_joints([0.14, -0.33, -0.13, -0.09, -1.17, 2.53])
            robot.close()
        elif commande == "quitter":
            return 'Quitting', 200

        return 'Command executed', 200
    else:
        return 'Method not allowed', 405

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)



