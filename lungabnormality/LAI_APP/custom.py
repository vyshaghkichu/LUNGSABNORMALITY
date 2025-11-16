import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, AveragePooling2D
from tensorflow.keras.layers import Dense, Dropout, Flatten, BatchNormalization
from tensorflow.keras.preprocessing.image import ImageDataGenerator

# Variables
num_classes = 7
batch_size = 64  # Reduced batch size for better convergence
epochs = 50  # Reduce if overfitting occurs
img_size = (48, 48)  # Image dimensions

# ------------------------------
# ✅ Data Preprocessing
train_datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.2,
    rotation_range=20,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True
)

train_generator = train_datagen.flow_from_directory(
    "D:/dataset/Data/train",
    target_size=img_size,
    batch_size=batch_size,
    color_mode="grayscale",
    class_mode="categorical",
    subset="training"
)

validation_generator = train_datagen.flow_from_directory(
    "D:/dataset/Data/train",
    target_size=img_size,
    batch_size=batch_size,
    color_mode="grayscale",
    class_mode="categorical",
    subset="validation"
)

# ------------------------------
# ✅ Improved CNN Model
model = Sequential()

# 1st Conv Block
model.add(Conv2D(64, (3, 3), activation='relu', input_shape=(48, 48, 1)))
model.add(BatchNormalization())
model.add(MaxPooling2D(pool_size=(2, 2)))

# 2nd Conv Block
model.add(Conv2D(128, (3, 3), activation='relu'))
model.add(BatchNormalization())
model.add(MaxPooling2D(pool_size=(2, 2)))

# 3rd Conv Block
model.add(Conv2D(256, (3, 3), activation='relu'))
model.add(BatchNormalization())
model.add(MaxPooling2D(pool_size=(2, 2)))

# Flatten and Fully Connected Layers
model.add(Flatten())
model.add(Dense(512, activation='relu'))
model.add(Dropout(0.3))  # Increased dropout for regularization
model.add(Dense(256, activation='relu'))
model.add(Dropout(0.3))
model.add(Dense(num_classes, activation='softmax'))

# Compile the model
model.compile(
    loss='categorical_crossentropy',
    optimizer=keras.optimizers.Adam(learning_rate=0.0005),  # Reduced LR for stability
    metrics=['accuracy']
)

# ------------------------------
# ✅ Train the Model
if not os.path.exists("VGG_custom_model_ct11.h5"):
    model.fit(
        train_generator,
        validation_data=validation_generator,
        epochs=epochs
    )
    model.save("VGG_custom_model_ct11.h5")
else:
    model = keras.models.load_model("VGG_custom_model_ct11.h5")

# ------------------------------
# ✅ Prediction Function
def predict(image_path):
    img = keras.preprocessing.image.load_img(image_path, color_mode="grayscale", target_size=img_size)
    img_array = keras.preprocessing.image.img_to_array(img) / 255.0  # Normalize
    img_array = np.expand_dims(img_array, axis=0)  # Reshape for model

    prediction = model.predict(img_array)
    predicted_class = np.argmax(prediction)
    return predicted_class

# Test Prediction
# print(predict(r"C:\Users\user\PycharmProjects\lungabnormality\media\fib.jpg"))
