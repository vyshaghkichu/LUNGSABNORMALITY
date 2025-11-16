import numpy as np
import cv2
from keras.models import load_model

# Define class labels (update if needed)
class_names = ['Cancer', 'Covid-19', 'Emphysema', 'Fibrosis', 'Normal', 'Pneumonia', 'Tuberculosis']


# Function to preprocess the image
def preprocess_image(image_path):
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    img_resized = cv2.resize(img, (48, 48), interpolation=cv2.INTER_CUBIC)
    img_normalized = img_resized.astype('float32') / 255.0  # Normalize
    img_reshaped = img_normalized.reshape(1, 48, 48, 1)  # Reshape for model
    return img_reshaped


# Prediction function
def prediction_function1(image_path):
    # Load trained Keras model
    model = load_model(r'C:\Users\user\PycharmProjects\lungabnormality\LAI_APP\VGG_custom_model_ctnewnewnew.h5')

    # Preprocess the image
    processed_image = preprocess_image(image_path)

    # Predict class
    prediction = model.predict(processed_image)
    predicted_class_index = np.argmax(prediction)
    predicted_class_name = class_names[predicted_class_index]

    print("Predicted Class:", predicted_class_name)
    return predicted_class_name
