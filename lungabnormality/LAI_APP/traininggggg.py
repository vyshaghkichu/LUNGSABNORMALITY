import os
import numpy as np
import cv2
import tensorflow as tf
import seaborn as sns
import matplotlib.pyplot as plt
from tensorflow.keras.models import Model, Sequential, load_model
from tensorflow.keras.layers import Dense, Dropout, GlobalAveragePooling2D
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.utils import to_categorical
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from tensorflow.keras.applications import EfficientNetB0

# 🔹 1. Load Dataset & Handle Corrupt Images
def load_images_from_folder(folder, img_size=(224, 224)):
    images, labels = [], []
    classes = sorted(os.listdir(folder))  # Sort classes alphabetically
    class_dict = {cls: idx for idx, cls in enumerate(classes)}

    for cls in classes:
        cls_path = os.path.join(folder, cls)
        if not os.path.isdir(cls_path):
            continue

        for file in os.listdir(cls_path):
            file_path = os.path.join(cls_path, file)

            try:
                img = cv2.imread(file_path)
                if img is None:
                    print(f"Skipping unreadable image: {file_path}")
                    continue

                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                img = cv2.resize(img, img_size)
                images.append(img)
                labels.append(class_dict[cls])  # Assign numeric label
            except Exception as e:
                print(f"Skipping corrupted file: {file_path} -> {e}")

    return np.array(images), np.array(labels)

# 🔹 2. Load & Preprocess Data
dataset_path = r"D:\dataset\data1"
X, y = load_images_from_folder(dataset_path)

X = X.astype('float32') / 255.0  # Normalize images
y = to_categorical(y, num_classes=7)  # One-hot encoding

# Split into train & test
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 🔹 3. Data Augmentation
datagen = ImageDataGenerator(
    rotation_range=20,
    width_shift_range=0.2,
    height_shift_range=0.2,
    horizontal_flip=True,
    zoom_range=0.2
)
train_generator = datagen.flow(X_train, y_train, batch_size=32)

# 🔹 4. Load Pretrained EfficientNet & Fine-Tune
base_model = EfficientNetB0(weights="imagenet", include_top=False, input_shape=(224, 224, 3))
base_model.trainable = True  # Allow fine-tuning
for layer in base_model.layers[:150]:  # Freeze first 150 layers
    layer.trainable = False

# 🔹 5. Build Model
model = Sequential([
    base_model,
    GlobalAveragePooling2D(),
    Dense(1024, activation='relu'),
    Dropout(0.5),
    Dense(512, activation='relu'),
    Dropout(0.5),
    Dense(7, activation='softmax')
])

# 🔹 6. Compile Model with Lower Learning Rate
optimizer = tf.keras.optimizers.Adam(learning_rate=0.0005)
model.compile(loss="categorical_crossentropy", optimizer=optimizer, metrics=["accuracy"])

# 🔹 7. Train Model with Early Stopping
early_stopping = tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=5, restore_best_weights=True)
model.fit(train_generator, epochs=10, validation_data=(X_test, y_test), callbacks=[early_stopping])

# Save trained model
model.save("lung_disease_model.h5")

# 🔹 8. Evaluate Model
y_pred = model.predict(X_test)
y_pred_classes = np.argmax(y_pred, axis=1)
y_true_classes = np.argmax(y_test, axis=1)

# Confusion Matrix
cf_matrix = confusion_matrix(y_true_classes, y_pred_classes)
plt.figure(figsize=(8, 6))
sns.heatmap(cf_matrix, annot=True, fmt="d", cmap="Blues",
            xticklabels=sorted(os.listdir(dataset_path)),
            yticklabels=sorted(os.listdir(dataset_path)))
plt.xlabel("Predicted")
plt.ylabel("Actual")
plt.title("Confusion Matrix")
plt.show()

# Classification Report
print("\n✅ Classification Report:\n", classification_report(y_true_classes, y_pred_classes))

# 🔹 9. Grad-CAM Visualization
def grad_cam(image, model, layer_name="top_conv"):
    grad_model = Model(inputs=model.input, outputs=[model.get_layer(layer_name).output, model.output])
    img_array = np.expand_dims(image, axis=0)

    with tf.GradientTape() as tape:
        conv_outputs, predictions = grad_model(img_array)
        loss = predictions[:, np.argmax(predictions)]

    grads = tape.gradient(loss, conv_outputs)[0]
    pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))

    heatmap = conv_outputs[0] @ pooled_grads[..., tf.newaxis]
    heatmap = tf.squeeze(heatmap)
    heatmap = tf.maximum(heatmap, 0) / tf.reduce_max(heatmap)

    return heatmap.numpy()

def visualize_grad_cam(image_path, model):
    img = cv2.imread(image_path)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (224, 224))
    img = img.astype('float32') / 255.0

    heatmap = grad_cam(img, model)
    heatmap = cv2.resize(heatmap, (224, 224))

    heatmap = np.uint8(255 * heatmap)
    heatmap = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
    superimposed_img = cv2.addWeighted(img, 0.6, heatmap, 0.4, 0)

    plt.figure(figsize=(6, 6))
    plt.subplot(1, 2, 1)
    plt.imshow(img)
    plt.title("Original Image")

    plt.subplot(1, 2, 2)
    plt.imshow(superimposed_img)
    plt.title("Grad-CAM")
    plt.show()

# Test Grad-CAM
# test_img_path = r"D:\dataset\data1\Cancer\test_image.jpg"  # Replace with actual test image
# visualize_grad_cam(test_img_path, model)
