import cv2
import pytesseract
import os

# 1. THE DATA HEALTH CHECK (Scenario: Missing File)
SROIE2019_PATH = "/Users/bhooomickadg/Documents/GitHub/Personal Receipt Tracker/SROIE2019"

def validate_image(image_path):
    if not os.path.exists(image_path):
        return False, "Error: Receipt image not found."
    return True, "Image found. Starting OCR..."

# 2. THE OCR BRAIN
def extract_text(image_path):
    # Load image using OpenCV (NumPy-based array)
    image = cv2.imread(image_path)
    
    # Pre-processing: Convert to grayscale for better ML accuracy
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # OCR: Extract text from the processed image
    text = pytesseract.image_to_string(gray)
    return text

if __name__ == "__main__":
    # Test with a sample image if run directly
    import glob
    
    # Try to find a jpg in the SROIE dataset path
    sample_images = glob.glob(os.path.join(SROIE2019_PATH, "**", "*.jpg"), recursive=True)
    
    if sample_images:
        test_path = sample_images[0]
        print(f"Testing with: {test_path}")
        
        valid, msg = validate_image(test_path)
        print(msg)

        if valid:
            raw_text = extract_text(test_path)
            print("\n--- Extracted Text ---")
            print(raw_text)
            print("----------------------")
    else:
        print(f"No images found in {SROIE2019_PATH}. Please add .jpg receipts to test.")
    raw_text = extract_text(test_path)
    print("--- RAW TEXT EXTRACTED ---")
    print(raw_text)