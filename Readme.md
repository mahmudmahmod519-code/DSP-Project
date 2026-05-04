
# library
`pip install opencv-python numpy scipy matplotlib soundfile pillow`

```bash
audio_video_compression/
│
├── main_gui.py                    ← AI
│
├── audio_compression/
│   ├── __init__.py
│   ├── audio_codec.py             ← Person 1
│   ├── audio_io.py                ← Person 2
│   ├── stft_mdct.py               ← Person 3
│   ├── quantization.py            ← Person 3
│   ├── entropy.py                 ← Person 3
│   └── utils_audio.py             ← Person 2
│
├── video_compression/ mahmoud_mustafa
│   ├── __init__.py
│   ├── video_codec.py             ← Person 4 and mahmoud_mustafa
│   ├── yuv_converter.py           ← Person 5 and mahmoud_mustafa
│   ├── intra_frame.py             ← Person 5 and mahmoud_mustafa
│   ├── inter_frame.py             ← Person 6 and mahmoud_mustafa
│   ├── entropy_video.py           ← Person 6 and mahmoud_mustafa
│   └── bitstream.py               ← Person 6 and mahmoud_mustafa
│
└── common/
    ├── __init__.py                ← AI
    ├── metrics.py                 ← AI
    └── plots.py                   ← AI
```

# فريق Audio (3 أشخاص)

## Person A – Audio Input + Transformation
قراءة/كتابة WAV (PCM)

إضافة ضوضاء وفترات صمت

رسم الإشارات (Signal with/without noise)

تطبيق STFT أو MDCT + تقسيم frequency bands

## Person B – Quantization + Bit Allocation
تنفيذ quantization (linear / non-linear)

Bit allocation بناءً على energy per band (زي psychoacoustic model مبسط)

## Person C – Entropy Encoding + Testing
Huffman أو RLE على القيم بعد quantization

Decompression (inverse quantization + inverse transform)

حساب SNR بين الإشارة الأصلية والمضغوطة


`team video`
```bash 

mahmoud mustafa

```
# فريق Video (3 أشخاص)

## Person D – Video Input + YUV + Frame Types
قراءة الفيديو frame-by-frame باستخدام OpenCV

تحويل RGB → YUV

تحديد I-frames و P-frames (مثلاً كل 10 frames I-frame)

## Person E – Intra-frame Compression (I-frames)
تقسيم frame إلى 8x8 blocks

DCT لكل block

Quantization + Zig-zag scan + RLE

## Person F – Inter-frame Compression (P-frames)
Motion estimation باستخدام block matching

حساب motion vectors (MV)

Encoding الـ MV + residuals

Entropy coding (Huffman/Arithmetic)