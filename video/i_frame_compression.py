import numpy as np
import cv2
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

