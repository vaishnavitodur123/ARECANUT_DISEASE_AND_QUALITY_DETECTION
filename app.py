import os
import cv2
import numpy as np
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense
import matplotlib.pyplot as plt
from tensorflow.keras.preprocessing.image import load_img,img_to_array
from keras.preprocessing.image import img_to_array
import pickle
from flask import Flask, render_template, url_for, request
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from tensorflow.keras.preprocessing.image import load_img
from keras.preprocessing.image import load_img
from keras.preprocessing.image import img_to_array, array_to_img
from keras.preprocessing import image
import sqlite3
import shutil




app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/userlog', methods=['GET', 'POST'])
def userlog():
    if request.method == 'POST':

        connection = sqlite3.connect('user_data.db')
        cursor = connection.cursor()

        name = request.form['name']
        password = request.form['password']

        query = "SELECT name, password FROM user WHERE name = '"+name+"' AND password= '"+password+"'"
        cursor.execute(query)

        result = cursor.fetchall()

        if len(result) == 0:
            return render_template('index.html', msg='Sorry, Incorrect Credentials Provided,  Try Again')
        else:
            return render_template('userlog.html')

    return render_template('index.html')


@app.route('/userreg', methods=['GET', 'POST'])
def userreg():
    if request.method == 'POST':

        connection = sqlite3.connect('user_data.db')
        cursor = connection.cursor()

        name = request.form['name']
        password = request.form['password']
        mobile = request.form['phone']
        email = request.form['email']
        
        print(name, mobile, email, password)

        command = """CREATE TABLE IF NOT EXISTS user(name TEXT, password TEXT, mobile TEXT, email TEXT)"""
        cursor.execute(command)

        cursor.execute("INSERT INTO user VALUES ('"+name+"', '"+password+"', '"+mobile+"', '"+email+"')")
        connection.commit()

        return render_template('index.html', msg='Successfully Registered')
    
    return render_template('index.html')

@app.route('/userlog.html')
def userlogg():
    return render_template('userlog.html')

@app.route('/developer.html')
def developer():
    return render_template('developer.html')

@app.route('/graph.html', methods=['GET', 'POST'])
def graph():
    
    images = ['http://127.0.0.1:5000/static/accuracy_plot.png',
              'http://127.0.0.1:5000/static/loss_plot.png',
              
              'http://127.0.0.1:5000/static/confusion_matrix.png']
    content=['Accuracy Graph',
             'Loss Graph',
             'Confusion Matrix']

            
    
        
    return render_template('graph.html',images=images,content=content)
    


@app.route('/image', methods=['GET', 'POST'])
def image():
    if request.method == 'POST':
 
        dirPath = "static/images"
        fileList = os.listdir(dirPath)
        for fileName in fileList:
            os.remove(dirPath + "/" + fileName)
        fileName=request.form['filename']
        dst = "static/images"
        
        

        shutil.copy("test/"+fileName, dst)
        image = cv2.imread("test/"+fileName)
        
        #color conversion
        gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        cv2.imwrite('static/gray.jpg', gray_image)
        #apply the Canny edge detection
        edges = cv2.Canny(image, 250, 254)
        cv2.imwrite('static/edges.jpg', edges)
        #apply thresholding to segment the image
        retval2,threshold2 = cv2.threshold(gray_image,128,255,cv2.THRESH_BINARY)
        cv2.imwrite('static/threshold.jpg', threshold2)
         # # create the sharpening kernel
        kernel_sharpening = np.array([[-1,-1,-1],
                                     [-1, 9,-1],
                                    [-1,-1,-1]])

        # # apply the sharpening kernel to the image
        sharpened =cv2.filter2D(image, -1, kernel_sharpening)

        # save the sharpened image
        cv2.imwrite('static/sharpened.jpg', sharpened)

       
        
        
        
        model=load_model('Arecanut_classifier.h5')
        path='static/images/'+fileName


        # Load the class names
        with open('class_names.pkl', 'rb') as f:
            class_names = pickle.load(f)
        rem=""
        rem1=""
        p=""
        p1=""
        # Function to preprocess the input image
        def preprocess_input_image(path):
            img = load_img(path, target_size=(150,150))
            img_array = img_to_array(img)
            img_array = np.expand_dims(img_array, axis=0)
            img_array /= 255.0  # Normalize the image
            return img_array

        # Function to make predictions on a single image
        def predict_single_image(path):
            input_image = preprocess_input_image(path)
            prediction = model.predict(input_image)
            print(prediction)
            predicted_class_index = np.argmax(prediction)
            predicted_class = class_names[predicted_class_index]
            confidence = prediction[0][predicted_class_index]

            print(f"Predicted Class: {predicted_class}")
            print(f"Confidence: {confidence:.2%}")
                
            return predicted_class, confidence 

        predicted_class, confidence = predict_single_image(path)
        #predicted_class, confidence = predict_single_image(path, model, class_names)
        print(predicted_class, confidence)
        if predicted_class == 'Bad':
            str_label = "Bad"
            rem="Remedies for Arecanut"
            rem1=["Remove damaged nuts during harvesting.",
            "Improve irrigation and drainage."
            "Maintain optimal nutrient balance in soil."]
            p="Pesticides:"
            p1=["Copper oxychloride sprays.",
            "Mancozeb-based fungicides.",
            "Neem oil formulations."]
                        
            
             
           
        elif predicted_class == 'bud borer':
            str_label = "bud borer"
            rem="Remedies for Arecanut"
            rem1=["Regular pruning of infected buds.",
            "Maintain hygiene around the plantation.",
            "Introduce pheromone traps to monitor and control pests."]
            p="Pesticides:"
            p1=["Chlorpyrifos.",
            "Carbaryl 50% WP.",
            "Monocrotophos."]
            

        elif predicted_class == 'Good':
            str_label = "Good"
            rem="Remedies for Arecanut"
            rem1=["Maintain proper irrigation.",
            "Regular application of organic manure.",
            "Implement pest and disease monitoring programs."]

            p="Pesticides"
            p1=["Not applicable (good nuts are healthy)."]

           
            
            

        elif predicted_class == 'healthy_foot':
            str_label = "healthy_foot"
            rem="Remedies for Arecanut"
            rem1=["Keep soil aerated to avoid foot rot.",
            "Apply organic compost to enhance root health.",
            "Avoid overwatering and ensure proper drainage."]
            p="Pesticides:"
            p1=["Copper sulphate.",
            "Bordeaux mixture.",
            "Trichoderma-based formulations."]
                    

        elif predicted_class =='Healthy_Leaf':
            str_label = "Healthy_Leaf"
            rem="Remedies for Arecanut"
            rem1=["Spray micronutrient solutions like zinc sulfate.",
            "Avoid water stagnation near roots.",
            "Use organic foliar sprays for leaf health."]

            p="Pesticides:"
            p1=["Azadirachtin (Neem-based).",
            "Mancozeb.",
            "Carbendazim."]
           
        elif predicted_class == 'Healthy_Nut':
            str_label = "Healthy_Nut"
            rem="Remedies for Arecanut"
            rem1=["Apply potassium-rich fertilizers.",
            "Use organic manure like cow dung.",
            "Ensure proper irrigation and sunlight exposure."]

            p="Pesticides:"
            p1=["Not applicable (healthy nuts are pest-free)."]

        elif predicted_class =='Healthy_Trunk':
            str_label = "Healthy_Trunk"
            rem="Remedies for Arecanut"
            rem1=["Use lime application to avoid fungal infections.",
            "Treat wounds with Bordeaux paste.",
            "Maintain plantation hygiene to prevent trunk diseases."]

            p="Pesticides:"
            p1=["Bordeaux mixture.",
            "Neem-based bio-pesticides."
            "Trichoderma viride."]
                    

        elif predicted_class == 'Mahali_Koleroga':
            str_label = "Mahali_Koleroga"
            rem="Remedies for Arecanut"
            rem1=["Early spraying of Bordeaux mixture before monsoon.",
            "Use resistant areca nut varieties."
            "Remove infected nuts and plant parts."]
                    

            p="Pesticides:"
            p1=["Carbendazim 50% WP.",
            "Copper oxychloride.",
            "Mancozeb."]

        elif predicted_class =='stem cracking':
            str_label = "stem cracking"
            rem="Remedies for Arecanut"
            rem1=["Maintain consistent irrigation schedules.",
            "Enhance potassium levels in soil.",
            "Avoid mechanical injuries to the trunk.."]
            

            p="Pesticides:"
            p1=["Copper oxychloride.",
            "Trichoderma harzianum.",
            "Neem oil-based sprays."]

        elif predicted_class == 'Stem_bleeding':
            str_label = "Stem_bleeding"
            rem="Remedies for Arecanut"
            rem1=["Apply Bordeaux paste to the affected area.",
            "Use fungicide-treated sawdust for wound dressing.",
            "Improve soil aeration and drainage."]
                    

            p="Pesticides:"
            p1=["Carbendazim.",
            "Copper oxychloride.",
            "Chlorothalonil.."]
           

        elif predicted_class == 'yellow leaf disease':
            str_label = "yellow leaf disease"
            rem="Remedies for Arecanut"
            rem1=["Apply magnesium sulfate for nutrient correction.",
            "Use biofertilizers like Azospirillum.",
            "Ensure adequate irrigation during dry spells."]
           

            p="Pesticides:"
            p1=["Phorate granules.",
            "Monocrotophos.",
            "Imidacloprid."]
                    
       
           
            
        accuracy = f"The predicted image is {str_label} with a confidence of {confidence:.2%}"
       
            

       


        return render_template('results.html', status=str_label,accuracy=accuracy,Remedies=rem,Remedies1=rem1,Pesticides=p,Pesticides1=p1, ImageDisplay="http://127.0.0.1:5000/static/images/"+fileName,ImageDisplay1="http://127.0.0.1:5000/static/gray.jpg",ImageDisplay2="http://127.0.0.1:5000/static/edges.jpg",ImageDisplay3="http://127.0.0.1:5000/static/threshold.jpg",ImageDisplay4="http://127.0.0.1:5000/static/sharpened.jpg")
        
    return render_template('userlog.html')

@app.route('/logout')
def logout():
    return render_template('index.html')

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
