import numpy as np

from ai_arm.feature_extractor import extract_landmark_features


def test_extract_landmark_features_returns_63_values_for_hand_landmarks():
    landmarks = [(0.0, 0.0, 0.0)] * 21
    features = extract_landmark_features(landmarks)
    assert features.shape == (63,)
    assert np.allclose(features, np.zeros(63))


def test_extract_landmark_features_changes_when_hand_moves():
    base = [(float(i) / 100.0, float(i) / 100.0, 0.0) for i in range(21)]
    moved = [(p[0] + 0.1, p[1] + 0.2, p[2]) for p in base]

    base_features = extract_landmark_features(base)
    moved_features = extract_landmark_features(moved)

    assert not np.allclose(base_features, moved_features)
