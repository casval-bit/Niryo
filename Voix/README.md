Pour exécuter le tout : 

1. python3 enhanced-niryo.py 
2. en parallèle, tu ouvres un terminal en lançant la commande : 

    curl -X POST -F "file=@ponf.wav" http://localhost:5000/command
        
    curl -X POST -F "file=@en-haut-.wav" http://localhost:5000/command

    curl -X POST -F "file=@en-bas.wav" http://localhost:5000/command

    curl -X POST -F "file=@A-gauche-.wav" http://localhost:5000/command

    curl -X POST -F "file=@a-droite-.wav" http://localhost:5000/command





3. vu que le module de speechRecognition accepte les fichiers de type .wav, j'ai fait 
un enregistrement audio, ou j'ai dit "observation", qui a analysé avec succès 
Et il est parti se connecter au robot juste après quoi (Mais vu que le robot n'est pas là, on ne peux pas voir le résultat. )

(à tester demain)
