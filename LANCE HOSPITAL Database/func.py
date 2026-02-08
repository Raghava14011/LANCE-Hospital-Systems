import google.generativeai as genai
import os
import cv2
import base64


genai.configure(api_key='AIzaSyDXrvJ9qfwteHqRSxvuzbLnyADEpbyPg6E')

        #NEW AIzaSyBj0MQ6iw8lhuGti2kaKwDA46hZNWtZzlY
        #NEW AIzaSyBMKEPnI22BVoJkXozy7jPiHRIxkwGjLI8
        #NEW AIzaSyB2q4_XZNuuiNEpcD-o5GeRUoofdP919wY
#Inuse 
def eye_check(image_path):
        image = cv2.imread(image_path)
        cv2.imwrite('temp_file.jpg',image)
        sample_file = genai.upload_file(path='temp_file.jpg',display_name="Diagram")
        model = genai.GenerativeModel(model_name="gemini-2.0-flash")
        prompt = ("you are a eye analyzer , Generate a medical report for the given image. And check for conjectivites and cataract, Do not display any disclaimer ")
        response = model.generate_content([sample_file, prompt])
        return response.text


def diag(image_path):
        image = cv2.imread(image_path)
        cv2.imwrite('temp_file.jpg',image)
        sample_file = genai.upload_file(path='temp_file.jpg',display_name="Diagram")
        model = genai.GenerativeModel(model_name="gemini-2.0-flash")
        prompt = ("you are a radiologist , Briefly analyze the Radiology scan for tumor in given ,Do not display any disclaimer ")
        response = model.generate_content([sample_file, prompt])
        return response.text
