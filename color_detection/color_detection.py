import cv2
import pandas as pd
import os
import numpy as np
import requests
from urllib.parse import urlparse

# Load colors from CSV
csv = pd.read_csv('colors.csv')

# Get input
img_input = input("Enter image path or URL: ").strip('"')

# Function to check if it's a URL
def is_url(path):
    try:
        result = urlparse(path)
        return all([result.scheme, result.netloc])
    except:
        return False

# Load image from local or URL
if is_url(img_input):
    try:
        response = requests.get(img_input)
        img_array = np.asarray(bytearray(response.content), dtype=np.uint8)
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Image could not be decoded.")
    except Exception as e:
        print(f"❌ Error loading image from URL: {e}")
        exit()
else:
    if not os.path.exists(img_input):
        print("❌ Error: File not found at given path.")
        exit()
    img = cv2.imread(img_input)

clicked = False
r = g = b = xpos = ypos = 0

# Find closest color name
def get_color_name(R, G, B):
    minimum = float('inf')
    cname = ""
    for i in range(len(csv)):
        try:
            r_val = int(csv.loc[i, "R"])
            g_val = int(csv.loc[i, "G"])
            b_val = int(csv.loc[i, "B"])
        except:
            continue
        d = abs(R - r_val) + abs(G - g_val) + abs(B - b_val)
        if d < minimum:
            minimum = d
            cname = csv.loc[i, "color_name"]
    return cname

# Mouse click event
def draw_function(event, x, y, flags, param):
    global b, g, r, xpos, ypos, clicked
    if event == cv2.EVENT_LBUTTONDOWN:
        clicked = True
        xpos = x
        ypos = y
        b, g, r = img[y, x]
        b = int(b)
        g = int(g)
        r = int(r)

cv2.namedWindow('Image')
cv2.setMouseCallback('Image', draw_function)

# Display image and capture color clicks
while True:
    cv2.imshow("Image", img)
    if clicked:
        cv2.rectangle(img, (20, 20), (600, 60), (b, g, r), -1)
        text = f'{get_color_name(r, g, b)} R={r} G={g} B={b}'
        cv2.putText(img, text, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255-b, 255-g, 255-r), 2, cv2.LINE_AA)
        clicked = False

    if cv2.waitKey(20) & 0xFF == 27:  # Esc to exit
        break

cv2.destroyAllWindows()


# to run: python color_detection.py