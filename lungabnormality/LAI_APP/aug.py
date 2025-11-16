import os
import cv2
import imgaug.augmenters as iaa
from glob import glob

# Input and output directories
input_folder = r"D:\dataset\data1\trainn"  # Folder containing original images
output_folder = r"D:\dataset\data1\trainn"  # Separate folder to save augmented images

# Create output folder if it doesn't exist
os.makedirs(output_folder, exist_ok=True)

# Define augmentation sequence
augmenters = iaa.Sequential([
    iaa.Fliplr(0.5),  # 50% chance to flip horizontally
    iaa.Affine(rotate=(-20, 20)),  # Rotate between -20 and 20 degrees
    iaa.GaussianBlur(sigma=(0, 1.5)),  # Apply Gaussian blur
    iaa.Multiply((0.8, 1.2)),  # Change brightness
])

# Get list of images (all formats)
image_paths = glob(os.path.join(input_folder, "*.*"))  # Process all image formats

# Process images
for img_path in image_paths:
    try:
        img = cv2.imread(img_path)
        if img is None:
            print(f"Skipping unreadable image: {img_path}")
            continue

        # Generate augmented images
        for i in range(1):  # Number of augmented images per original
            aug_img = augmenters(image=img)
            base_name = os.path.basename(img_path).split('.')[0]
            output_path = os.path.join(output_folder, f"{base_name}_aug_{i}.jpg")
            cv2.imwrite(output_path, aug_img)

        print(f"Processed: {img_path}")
    except Exception as e:
        print(f"Error processing {img_path}: {e}")

print("Augmentation complete. Images saved in", output_folder)