import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.models import Model
from tensorflow.keras.layers import GlobalAveragePooling2D, Dense, Dropout, Input
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import matplotlib.pyplot as plt

# ------------------------------
# ✅ Variables
NUM_CLASSES = 7
BATCH_SIZE = 32
EPOCHS = 50
IMG_SIZE = 224  # VGG19 input size
INPUT_SHAPE = (IMG_SIZE, IMG_SIZE, 3)
DATASET_PATH = r"D:\dataset\Data\train"  # Update with your dataset path

# ------------------------------
# ✅ Data Augmentation & Loading (Efficient)
datagen = ImageDataGenerator(
    rescale=1.0 / 255,  # Normalize images
    rotation_range=10,
    width_shift_range=0.1,
    height_shift_range=0.1,
    horizontal_flip=True,
    validation_split=0.2  # 20% data for validation
)

train_generator = datagen.flow_from_directory(
    DATASET_PATH,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode="categorical",
    subset="training"
)

val_generator = datagen.flow_from_directory(
    DATASET_PATH,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode="categorical",
    subset="validation"
)

# ------------------------------
# ✅ VGG19 Model Architecture (Fixed Functional API)
inputs = Input(shape=INPUT_SHAPE)  # ✅ Ensures correct input handling
base_model = keras.applications.VGG19(weights="imagenet", include_top=False, input_tensor=inputs)

# Freeze base model layers
base_model.trainable = False

# ✅ Custom Layers on top of VGG19
x = GlobalAveragePooling2D()(base_model.output)  # ✅ Fixes Flatten() issue
x = Dense(512, activation='relu')(x)
x = Dropout(0.5)(x)
output_layer = Dense(NUM_CLASSES, activation='softmax')(x)

# ✅ Define Final Model
model = Model(inputs=inputs, outputs=output_layer)

# ✅ Compile Model (Fixed Optimizer Issue)
model.compile(
    loss='categorical_crossentropy',
    optimizer=keras.optimizers.Adam(learning_rate=0.001),  # ✅ Fixed optimizer
    metrics=['accuracy']
)

# ------------------------------
# ✅ Train Model with Progress Tracking
history = model.fit(
    train_generator,
    validation_data=val_generator,
    epochs=EPOCHS,
    verbose=1
)

# ✅ Save Model
model.save("VGG19_lung_abnormality.h5")
print("Training complete. Model saved!")

# ------------------------------
# ✅ Display Epoch-wise Accuracy & Loss
print("\nEpoch-wise Accuracy & Loss:")
for i in range(EPOCHS):
    train_acc = history.history['accuracy'][i] * 100
    val_acc = history.history['val_accuracy'][i] * 100
    train_loss = history.history['loss'][i] * 100
    val_loss = history.history['val_loss'][i] * 100
    print(f"Epoch {i + 1}: Train Acc: {train_acc:.2f}% | Val Acc: {val_acc:.2f}% | Train Loss: {train_loss:.2f}% | Val Loss: {val_loss:.2f}%")

# ------------------------------
# ✅ Plot Training Performance
plt.figure(figsize=(12, 5))

# Accuracy Plot
plt.subplot(1, 2, 1)
plt.plot(history.history['accuracy'], label="Train Accuracy")
plt.plot(history.history['val_accuracy'], label="Validation Accuracy")
plt.xlabel("Epochs")
plt.ylabel("Accuracy")
plt.legend()
plt.title("Accuracy Over Epochs")

# Loss Plot
plt.subplot(1, 2, 2)
plt.plot(history.history['loss'], label="Train Loss")
plt.plot(history.history['val_loss'], label="Validation Loss")
plt.xlabel("Epochs")
plt.ylabel("Loss")
plt.legend()
plt.title("Loss Over Epochs")

plt.show()