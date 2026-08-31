import numpy as np


def test_low_confidence_prediction_falls_back_to_idle(monkeypatch):
    import live_predict

    class DummyModel:
        def __init__(self, *args, **kwargs):
            self.model = self
            self.label_to_index = {"idle": 0, "left": 1, "right": 2, "near": 3, "far": 4, "grip": 5}
            self.index_to_label = {v: k for k, v in self.label_to_index.items()}

        def load(self):
            return None

        def predict(self, features):
            return np.array([5], dtype=np.int32)

        def predict_proba(self, features):
            return np.array([[0.10, 0.10, 0.10, 0.10, 0.10, 0.50]], dtype=np.float32)

    monkeypatch.setattr(live_predict, "HandGestureClassifier", DummyModel)
    predictor = live_predict.LivePredictor(model_path="dummy.joblib", serial_port=None)

    result = predictor._predict_gesture(np.ones(63, dtype=np.float32))
    assert result == "idle"


def test_last_valid_command_is_kept_during_short_detection_gap(monkeypatch):
    import live_predict

    class DummyModel:
        def __init__(self, *args, **kwargs):
            self.model = self

        def load(self):
            return None

        def predict(self, features):
            return "right"

        def predict_proba(self, features):
            return np.array([[0.05, 0.80, 0.15]], dtype=np.float32)

    monkeypatch.setattr(live_predict, "HandGestureClassifier", DummyModel)
    predictor = live_predict.LivePredictor(model_path="dummy.joblib", serial_port=None)
    predictor.last_valid_prediction = "right"
    predictor.last_valid_command = {1: 140, 2: 90, 3: 90, 4: 90, 5: 90, 6: 30}
    predictor.last_command_time = predictor._now() - 0.10

    prediction, command = predictor._resolve_runtime_command("idle", {1: 90, 2: 90, 3: 90, 4: 90, 5: 90, 6: 30}, has_hand=False)

    assert prediction == "right"
    assert command[1] == 140
