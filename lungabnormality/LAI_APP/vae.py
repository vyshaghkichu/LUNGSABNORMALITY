import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import numpy as np
import matplotlib.pyplot as plt

# ------------------------------
# ✅ Define VAE Model
# ------------------------------

# Encoder
latent_dim = 2  # Latent space dimension

encoder_inputs = tf.keras.Input(shape=(28, 28, 1))
x = layers.Conv2D(32, 3, activation="relu", strides=2, padding="same")(encoder_inputs)
x = layers.Conv2D(64, 3, activation="relu", strides=2, padding="same")(x)
x = layers.Flatten()(x)
x = layers.Dense(16, activation="relu")(x)

# Latent space
z_mean = layers.Dense(latent_dim, name="z_mean")(x)
z_log_var = layers.Dense(latent_dim, name="z_log_var")(x)

# Reparameterization trick
def sampling(args):
    z_mean, z_log_var = args
    batch = tf.shape(z_mean)[0]
    dim = tf.shape(z_mean)[1]
    epsilon = tf.keras.backend.random_normal(shape=(batch, dim))
    return z_mean + tf.exp(0.5 * z_log_var) * epsilon

z = layers.Lambda(sampling, name="z")([z_mean, z_log_var])

# Encoder model
encoder = models.Model(encoder_inputs, [z_mean, z_log_var, z], name="encoder")

# Decoder
latent_inputs = tf.keras.Input(shape=(latent_dim,))
x = layers.Dense(7 * 7 * 64, activation="relu")(latent_inputs)
x = layers.Reshape((7, 7, 64))(x)
x = layers.Conv2DTranspose(64, 3, activation="relu", strides=2, padding="same")(x)
x = layers.Conv2DTranspose(32, 3, activation="relu", strides=2, padding="same")(x)
decoder_outputs = layers.Conv2DTranspose(1, 3, activation="sigmoid", padding="same")(x)

# Decoder model
decoder = models.Model(latent_inputs, decoder_outputs, name="decoder")

# VAE model
outputs = decoder(encoder(encoder_inputs)[2])
vae = models.Model(encoder_inputs, outputs, name="vae")

# ------------------------------
# ✅ Define Loss Function
# ------------------------------

# Reconstruction loss
reconstruction_loss = tf.keras.losses.binary_crossentropy(
    tf.keras.backend.flatten(encoder_inputs), tf.keras.backend.flatten(outputs))
reconstruction_loss *= 28 * 28  # Scale by image dimensions

# KL divergence loss
kl_loss = 1 + z_log_var - tf.square(z_mean) - tf.exp(z_log_var)
kl_loss = tf.reduce_sum(kl_loss, axis=-1)
kl_loss *= -0.5

# Total loss
vae_loss = tf.reduce_mean(reconstruction_loss + kl_loss)
vae.add_loss(vae_loss)
vae.compile(optimizer="adam")

# ------------------------------
# ✅ Load and Preprocess Custom Dataset
# ------------------------------

# Define the path to your dataset
dataset_path = r'D:\dataset\Data\train\tuberculosis'  # Replace with your dataset path

# Use ImageDataGenerator to load and preprocess the dataset
datagen = ImageDataGenerator(rescale=1.0 / 255.0)
train_generator = datagen.flow_from_directory(
    dataset_path,
    target_size=(28, 28),  # Resize images to 28x28
    batch_size=32,
    class_mode="input",  # Use "input" for autoencoders
    color_mode="grayscale",  # Convert images to grayscale
)

# ------------------------------
# ✅ Train VAE
# ------------------------------

# Train the VAE on the custom dataset
vae.fit(train_generator, epochs=20)

# ------------------------------
# ✅ Generate New Samples (Data Augmentation)
# ------------------------------

def generate_samples(num_samples):
    # Sample from the latent space
    z_samples = np.random.normal(size=(num_samples, latent_dim))
    # Decode the samples
    generated_images = decoder.predict(z_samples)
    return generated_images

# Generate 10 new samples
generated_images = generate_samples(10)

# Plot generated samples
plt.figure(figsize=(10, 2))
for i in range(10):
    plt.subplot(1, 10, i + 1)
    plt.imshow(generated_images[i].reshape(28, 28), cmap="gray")
    plt.axis("off")
plt.show()