from collections import Counter
import cv2
import pickle
from entopy_coding import simple_huffman, encode
from i_frame_compression import compress_iframe
from P_frame_compression import compress_pframe


# io video
c=cv2.VideoCapture('/content/shadow-boxing.mp4')#replace it with your path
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

def loop_on_frame(newImage, prev_frame, frame_count):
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
    return display, motion_vectors, residual


def encode_and_test_and_evaluate(residual, motion_vectors, frame_packet, encoded_data):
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


while(True):
  c.grab()

  ret,image=c.retrieve()

# change color to YUV
  newImage=cv2.cvtColor(image,cv2.COLOR_BGR2YUV)

# Choose I-frames and P-frames (e.g., every 10th frame is an I-frame).
# I-frame and show result
# P-frame and show result
  display, motion_vectors, residual = loop_on_frame(newImage, prev_frame, frame_count)

# Entropy Codingand test and evaluate  
  encode_and_test_and_evaluate(residual, motion_vectors, frame_packet, frame_packet["encoded_data"])

  # Bitstream Formation
  bitstream.append(frame_packet)

  cv2.imshow('Frame', display)


  prev_frame=newImage.copy()
  frame_count+=1


with open("video_bitstream.bin", "wb") as f:
    pickle.dump(bitstream, f)




# 1.function zigzag,rle,compress_iframe,compress_pframe,simple_huffman,encode,decode,encode_and_test_and_evaluate
# 2.what is pickle
# 3.what is bitstream and why use it
# 4.why Q have this value
# 5.how to calculate motion vector
# 6.know each step and each topic in pdf and show we implemented it in code
# 7.how run code and show it doctor
# 8.whats video doctor will show it
# 9.how divide members of team on project
# 10.why this code and what is do
    #with open("video_bitstream.bin", "wb") as f:
    #   pickle.dump(bitstream, f)
    #
# 11.what is return in each functions



# main->loop_on_frame->compress_iframe,compress_pframe-> encode_and_test_and_evaluate->simple_huffman,encode -> main
#compress_iframe -> (zigzag,rle)
#compress_pframe
