import cv2
import pytesseract
def image_to_text(image_path, lang="eng"):
    # Read image
    img = cv2.imread(image_path)
    # Convert to grayscale
    # Read image
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    #imwriter = cv2.imencode(".jpg", gray)[1]
    # imwriter.tofile("data/tig_processed.jpg")
    # Apply thresholding
    _, thresh = cv2.threshold(
        gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    # OCR
    text = pytesseract.image_to_string(thresh, lang=lang)
    print(text)
    return text
