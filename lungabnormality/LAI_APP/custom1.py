import tensorflow as tf
from tensorflow.keras.applications import ResNet50
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Dense, Flatten, Dropout
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import EarlyStopping
from tensorflow.keras.optimizers import Adam

# ✅ Step 1: Load Pretrained ResNet50
base_model = ResNet50(weights='imagenet', include_top=False, input_shape=(224, 224, 3))

# ✅ Step 2: Freeze all layers in the base model
for layer in base_model.layers:
    layer.trainable = False

# ✅ Step 3: Add Custom Layers
x = Flatten()(base_model.output)
x = Dense(512, activation='relu')(x)
x = Dropout(0.5)(x)  # Regularization to reduce overfitting
x = Dense(7, activation='softmax')(x)  # 7 output classes

# ✅ Step 4: Define the final model
model = Model(inputs=base_model.input, outputs=x)

# ✅ Step 5: Compile the Model
model.compile(optimizer=Adam(learning_rate=0.0001),
              loss='categorical_crossentropy',
              metrics=['accuracy'])

# ✅ Step 6: Define Data Augmentation
datagen = ImageDataGenerator(
    rescale=1./255,  # Normalize pixel values
    rotation_range=20,
    width_shift_range=0.2,
    height_shift_range=0.2,
    horizontal_flip=True,
    brightness_range=[0.8, 1.2],
    validation_split=0.2  # 80% train, 20% validation
)

# ✅ Step 7: Load Data
train_generator = datagen.flow_from_directory(
    r'D:\dataset\dataset',  # Replace with your dataset directory
    target_size=(224, 224),
    batch_size=32,
    class_mode='categorical',
    subset='training'
)

val_generator = datagen.flow_from_directory(
    r'D:\dataset\dataset',
    target_size=(224, 224),
    batch_size=32,
    class_mode='categorical',
    subset='validation'
)

# ✅ Step 8: Early Stopping (Prevents Overfitting)
early_stopping = EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)

# ✅ Step 9: Train the Model
history = model.fit(
    train_generator,
    validation_data=val_generator,
    epochs=20,
    callbacks=[early_stopping],
    verbose=1
)

# ✅ Step 10: Save the Trained Model
model.save("lung_abnormality_model.h5")

print("🎉 Model Training Complete!")
