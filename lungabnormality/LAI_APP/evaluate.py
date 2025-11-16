import os
import numpy as np
import tensorflow as tf
import seaborn as sns
import matplotlib.pyplot as plt
from tensorflow.keras.preprocessing import image
from sklearn.metrics import confusion_matrix, classification_report

# ===== STEP 1: LOAD TRAINED MODEL =====
model_path = r"C:\Users\user\PycharmProjects\lungabnormality\LAI_APP\VGG_custom_model_ctnew.h5"  # Update your actual model path
if not os.path.exists(model_path):
    raise FileNotFoundError(f"❌ Model file '{model_path}' not found! Check the path.")

model = tf.keras.models.load_model(model_path)
print(f"✅ Model '{model_path}' loaded successfully.")

# ===== STEP 2: SET IMAGE DIRECTORY PATH =====
image_folder = r"D:\dataset\Data\train"  # Update with your actual dataset path

# Ensure the folder exists
if not os.path.exists(image_folder):
    raise FileNotFoundError(f"❌ Folder '{image_folder}' not found! Check the path.")

# ===== STEP 3: DEFINE CLASS LABELS =====
class_labels = {
    "cancer": 0,
    "COVID19": 1,
    "emphysema": 2,
    "fibrosis": 3,
    "normal": 4,
    "PNEUMONIA": 5,
    "tuberculosis": 6
}
num_classes = len(class_labels)

# ===== STEP 4: FIND ALL IMAGE FILES INSIDE SUBFOLDERS =====
image_files = []
y_true = []

for root, _, files in os.walk(image_folder):  # Search all subfolders
    folder_name = os.path.basename(root)  # Extract folder name
    if folder_name in class_labels:  # Only process valid class folders
        for file in files:
            if file.lower().endswith(('.jpg', '.png', '.jpeg')):
                image_files.append(os.path.join(root, file))  # Save full path
                y_true.append(class_labels[folder_name])  # Assign correct label

# If no images found, raise an error
num_images = len(image_files)
if num_images == 0:
    raise ValueError(f"❌ No images found in '{image_folder}' or its subfolders. Please check the dataset!")

# Convert labels to NumPy array
y_true = np.array(y_true)

print(f"✅ Found {num_images} images across {len(set(y_true))} classes.")

# ===== STEP 5: LOAD AND PREPROCESS IMAGES =====
def load_and_preprocess_image(img_path, target_size=(48, 48)):
    img = image.load_img(img_path, target_size=target_size, color_mode="grayscale")
    img_array = image.img_to_array(img)  # Shape: (48, 48, 1)
    img_array = np.expand_dims(img_array, axis=0)  # Add batch dimension (1, 48, 48, 1)
    img_array = img_array / 255.0  # Normalize
    return img_array



# Load and preprocess all images
X_test = np.vstack([load_and_preprocess_image(img) for img in image_files])

# ===== STEP 6: MAKE PREDICTIONS =====
y_pred_probs = model.predict(X_test)  # Get probability predictions

# Convert probabilities to class labels (argmax for multi-class classification)
y_pred = np.argmax(y_pred_probs, axis=1)

# ===== STEP 7: EVALUATE MODEL =====
cm = confusion_matrix(y_true, y_pred)
print("\n✅ Confusion Matrix:\n", cm)
print("\n✅ Classification Report:\n", classification_report(y_true, y_pred, target_names=class_labels.keys()))

# ===== STEP 8: VISUALIZE CONFUSION MATRIX =====
plt.figure(figsize=(6, 5))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=class_labels.keys(), yticklabels=class_labels.keys())
plt.xlabel("Predicted")
plt.ylabel("Actual")
plt.title("Confusion Matrix")
plt.xticks(rotation=45)
plt.yticks(rotation=45)
plt.show()
