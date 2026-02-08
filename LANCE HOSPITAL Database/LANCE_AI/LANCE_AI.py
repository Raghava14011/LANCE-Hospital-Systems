from flask import Flask, render_template, request
import google.generativeai as genai
import cv2
import os

# Configure Gemini API
genai.configure(api_key='AIzaSyCYN3BI9eSKDvPrOMRL6ND3gsLipgdfbRg')
#AIzaSyDWAsrBCFlwje9xk9dhWa348MlIRgq9d8g

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def doctor_analyze(image_path: str) -> str:
    """
    Analyze image like a doctor using Gemini AI.
    """
    # Read and save image (just to ensure proper format)
    image = cv2.imread(image_path)
    cv2.imwrite("temp_file.jpg", image)

    # Upload image to Gemini
    sample_file = genai.upload_file(path="temp_file.jpg", display_name="Medical Image")

    # Use Gemini model
    model = genai.GenerativeModel(model_name="gemini-2.0-flash")
    prompt = ("You are a doctor. Analyze the given image like a professional physician or radiologist. "
              "Provide a detailed medical report, mentioning possible findings. "
              "Do not include disclaimers or generic advice.")

    response = model.generate_content([sample_file, prompt])
    return response.text

@app.route("/", methods=["GET", "POST"])
def index():
    analysis = None
    if request.method == "POST":
        if "file" not in request.files:
            return "No file part"
        file = request.files["file"]
        if file.filename == "":
            return "No selected file"
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(file_path)

        # Get AI analysis
        analysis = doctor_analyze(file_path)

    return render_template("index.html", analysis=analysis)

if __name__ == "__main__":
    app.run(debug=True)
