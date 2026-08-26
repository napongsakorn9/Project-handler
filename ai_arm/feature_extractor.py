"""Feature extraction for hand landmarks used in ML prediction."""

from __future__ import annotations

import numpy as np


def extract_landmark_features(landmarks):
    """Flatten a MediaPipe hand landmark list into a 63-dim vector.

    Each landmark contributes x, y, z values, giving 21 * 3 = 63 features.
    """
    flat = []
    for point in landmarks:
        if len(point) != 3:
            raise ValueError("Each landmark must contain x, y, z values.")
        flat.extend([point[0], point[1], point[2]])
    return np.asarray(flat, dtype=np.float32)
