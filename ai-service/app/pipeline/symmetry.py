import numpy as np
import cv2
from app.utils.logger import get_logger

logger = get_logger(__name__)


def apply_symmetry(image_array: np.ndarray, mask: np.ndarray) -> np.ndarray:
    h, w = image_array.shape[:2]
    result = image_array.copy()
    mask_binary = (mask > 127).astype(np.uint8)
    logger.info("Analyzing symmetry...")

    v_score, v_axis = _detect_vertical_symmetry(image_array, mask_binary)
    logger.info(f"Vertical symmetry: score={v_score:.3f}, axis={v_axis}")

    h_score, h_axis = _detect_horizontal_symmetry(image_array, mask_binary)
    logger.info(f"Horizontal symmetry: score={h_score:.3f}, axis={h_axis}")

    if v_score > 0.3:
        result = _mirror_vertical(result, mask_binary, v_axis)
        logger.info("Applied vertical mirroring")
    if h_score > 0.3:
        result = _mirror_horizontal(result, mask_binary, h_axis)
        logger.info("Applied horizontal mirroring")
    if v_score <= 0.3 and h_score <= 0.3:
        logger.info("No strong symmetry, using basic fill")
        result = _basic_fill(result, mask_binary)

    return result


def _detect_vertical_symmetry(image, mask):
    h, w = image.shape[:2]
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    best_score, best_axis = 0, w // 2
    step = max(1, w // 20)
    for axis in range(max(w // 4, 1), min(3 * w // 4, w), step):
        mw = min(axis, w - axis)
        if mw < 10:
            continue
        left = gray[:, axis - mw:axis]
        right_flipped = cv2.flip(gray[:, axis:axis + mw], 1)
        lm = mask[:, axis - mw:axis]
        rm_flipped = cv2.flip(mask[:, axis:axis + mw], 1)
        valid = (lm == 0) & (rm_flipped == 0)
        if np.sum(valid) < 100:
            continue
        diff = np.abs(left[valid].astype(float) - right_flipped[valid].astype(float))
        score = 1.0 - (np.mean(diff) / 255.0)
        if score > best_score:
            best_score, best_axis = score, axis
    return best_score, best_axis


def _detect_horizontal_symmetry(image, mask):
    h, w = image.shape[:2]
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    best_score, best_axis = 0, h // 2
    step = max(1, h // 20)
    for axis in range(max(h // 4, 1), min(3 * h // 4, h), step):
        mh = min(axis, h - axis)
        if mh < 10:
            continue
        top = gray[axis - mh:axis, :]
        bot_flipped = cv2.flip(gray[axis:axis + mh, :], 0)
        tm = mask[axis - mh:axis, :]
        bm_flipped = cv2.flip(mask[axis:axis + mh, :], 0)
        valid = (tm == 0) & (bm_flipped == 0)
        if np.sum(valid) < 100:
            continue
        diff = np.abs(top[valid].astype(float) - bot_flipped[valid].astype(float))
        score = 1.0 - (np.mean(diff) / 255.0)
        if score > best_score:
            best_score, best_axis = score, axis
    return best_score, best_axis


def _mirror_vertical(image, mask, axis):
    result = image.copy()
    h, w = image.shape[:2]
    for y in range(h):
        for x in range(w):
            if mask[y, x] == 1:
                mx = 2 * axis - x
                if 0 <= mx < w and mask[y, mx] == 0:
                    result[y, x] = image[y, mx]
    return result


def _mirror_horizontal(image, mask, axis):
    result = image.copy()
    h, w = image.shape[:2]
    for y in range(h):
        for x in range(w):
            if mask[y, x] == 1:
                my = 2 * axis - y
                if 0 <= my < h and mask[my, x] == 0:
                    result[y, x] = image[my, x]
    return result


def _basic_fill(image, mask):
    mask_uint8 = (mask * 255).astype(np.uint8)
    return cv2.inpaint(image, mask_uint8, inpaintRadius=5, flags=cv2.INPAINT_TELEA)
