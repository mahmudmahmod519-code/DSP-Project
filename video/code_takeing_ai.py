from collections import Counter
import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from google.colab.patches import cv2_imshow
import heapq
import pickle


###########step 3,4

Q = np.array([
    [16,11,10,16,24,40,51,61],
    [12,12,14,19,26,58,60,55],
    [14,13,16,24,40,57,69,56],
    [14,17,22,29,51,87,80,62],
    [18,22,37,56,68,109,103,77],
    [24,35,55,64,81,104,113,92],
    [49,64,78,87,103,121,120,101],
    [72,92,95,98,112,100,103,99]
])



# zigzag order
def zigzag(block):
    h, w = block.shape
    result = []
    for s in range(h + w - 1):
        if s % 2 == 0:
            for i in range(s + 1):
                j = s - i
                if i < h and j < w:
                    result.append(block[i][j])
        else:
            for i in range(s + 1):
                j = s - i
                if j < h and i < w:
                    result.append(block[j][i])
    return result

# Run-Length Encoding بسيط
def rle(arr):
    result = []
    count = 1
    prev = arr[0]

    for i in range(1, len(arr)):
        if arr[i] == prev:
            count += 1
        else:
            result.append((prev, count))
            prev = arr[i]
            count = 1

    result.append((prev, count))
    return result


def compress_iframe(frame):
    # تحويل ل grayscale لتبسيط
    img = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    img = np.float32(img) - 128

    h, w = img.shape
    compressed_img = np.zeros_like(img)

    for i in range(0, h, 8):
        for j in range(0, w, 8):

            block = img[i:i+8, j:j+8]

            if block.shape != (8, 8):
                continue

            # 1. DCT
            dct = cv2.dct(block)

            # 2. Quantization
            quantized = np.round(dct / Q)

            # 3. ZigZag
            zz = zigzag(quantized)

            # 4. RLE (مش هنستخدمه في الرجوع هنا، بس للتطبيق)
            encoded = rle(zz)

            # ===== إعادة بناء الصورة =====

            # dequantize
            dequant = quantized * Q

            # inverse DCT
            idct = cv2.idct(dequant)

            compressed_img[i:i+8, j:j+8] = idct

    compressed_img = compressed_img + 128
    compressed_img = np.clip(compressed_img, 0, 255)

    return np.uint8(compressed_img)




def compress_pframe(curr_frame, prev_frame, block_size=16, search_range=8):
    h, w, _ = curr_frame.shape

    motion_vectors = []
    residual_img = np.zeros_like(curr_frame)

    for y in range(0, h - block_size, block_size):
        for x in range(0, w - block_size, block_size):

            current_block = curr_frame[y:y+block_size, x:x+block_size]

            best_match = None
            min_error = float('inf')
            best_dx, best_dy = 0, 0

            # 🔍 Search Window
            for dy in range(-search_range, search_range):
                for dx in range(-search_range, search_range):

                    ref_x = x + dx
                    ref_y = y + dy

                    if (ref_x < 0 or ref_y < 0 or
                        ref_x + block_size > w or
                        ref_y + block_size > h):
                        continue

                    ref_block = prev_frame[ref_y:ref_y+block_size, ref_x:ref_x+block_size]

                    # SAD (Sum of Absolute Differences)
                    error = np.sum(np.abs(current_block - ref_block))

                    if error < min_error:
                        min_error = error
                        best_match = ref_block
                        best_dx, best_dy = dx, dy

            # حفظ motion vector
            motion_vectors.append((x, y, best_dx, best_dy))

            # حساب residual
            residual = current_block - best_match
            residual_img[y:y+block_size, x:x+block_size] = residual

    return motion_vectors, residual_img



##################step5,6

def simple_huffman(data):
    freq = Counter(data)

    # ترتيب القيم حسب التكرار (الأكثر يتاخد كود أقصر)
    sorted_items = sorted(freq.items(), key=lambda x: x[1], reverse=True)

    codes = {}
    code = 0

    for value, _ in sorted_items:
        codes[value] = bin(code)[2:]  # تحويل ل binary string
        code += 1

    return codes

def encode(data, codes):
  result = ""
  for v in data:
      result += codes[v]
  return result


#################### step 1
# io video
c=cv2.VideoCapture('/content/shadow-boxing.mp4')
if not c.isOpened():
    exit()

frame_count=0
prev_frame=None
frame_type='I-frame'

bitstream = []

frame_packet = {
    "frame_index": frame_count,
    "frame_type": frame_type,
    "motion_vectors": None,
    "encoded_data": None
}

while(True):
# read video frame frame
  c.grab()

  ret,image=c.retrieve()

# change color to YUV
  newImage=cv2.cvtColor(image,cv2.COLOR_BGR2YUV)

# Choose I-frames and P-frames (e.g., every 10th frame is an I-frame).
# I-frame and show result
# P-frame and show result
  if frame_count%10==0:
    frame_packet['frame_type'] = "I-frame"

    display=compress_iframe(newImage)

    frame_packet["motion_vectors"] = None
    frame_packet["encoded_data"] = None

  else:
    frame_packet['frame_type'] = "P-frame"

    # diff = cv2.absdiff(newImage, prev_frame)
    motion_vectors, residual = compress_pframe(newImage, prev_frame)

    # display=diff
    display = cv2.convertScaleAbs(residual)

  # Entropy Coding
    data = residual.flatten().tolist()
    mv_data = [dx for (_, _, dx, dy) in motion_vectors] + \
            [dy for (_, _, dx, dy) in motion_vectors]

    freq = Counter(data)

    codes = simple_huffman(data)

    encoded_data = encode(data, codes)

    frame_packet["motion_vectors"] = motion_vectors
    frame_packet["encoded_data"] = encoded_data

    # Testing & Evaluation step 7
    print("Original size:", len(data))
    print("Compressed bits:", len(encoded_data))
    
    
    compression_ratio = len(data) * 8 / len(encoded_data)
    print("Compression Ratio:", compression_ratio)


  # Bitstream Formation
  bitstream.append(frame_packet)

  cv2_imshow(display)


  prev_frame=newImage.copy()
  frame_count+=1


with open("video_bitstream.bin", "wb") as f:
    pickle.dump(bitstream, f)

