import numpy as np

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
