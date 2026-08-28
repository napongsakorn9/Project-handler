import types


PARKING = {1: 90, 2: 90, 3: 90, 4: 90, 5: 90, 6: 30}


def test_live_predict_initializes_in_parking_state(monkeypatch):
    import live_predict

    class DummyBridge:
        def __init__(self, port=None):
            self.port = port or "dummy"
            self.serial_conn = object()

        def send_command(self, command):
            self.sent_command = command.copy()
            return True

    class DummyModel:
        def __init__(self, *args, **kwargs):
            pass

        def load(self):
            return None

    class DummyGestureController:
        def continuous_command(self, *args, **kwargs):
            return {"base_angle": 90, "elbow_angle": 90, "gripper_angle": 30}

    class DummyArmController:
        def __init__(self):
            self.current = PARKING.copy()
            self.target = self.current.copy()

        def hold(self):
            return self.current.copy()

        def apply_continuous_position(self, **kwargs):
            return self.current.copy()

    class DummyHands:
        def __init__(self, *args, **kwargs):
            pass

    monkeypatch.setattr(live_predict, "HandGestureClassifier", DummyModel)
    monkeypatch.setattr(live_predict, "GestureController", DummyGestureController)
    monkeypatch.setattr(live_predict, "SerialBridge", DummyBridge)
    monkeypatch.setattr(live_predict, "ServoArmController", DummyArmController)
    monkeypatch.setattr(live_predict.mp, "solutions", types.SimpleNamespace(hands=types.SimpleNamespace(Hands=DummyHands)))

    predictor = live_predict.LivePredictor(serial_port="dummy")

    assert predictor.arm.current == PARKING
    assert predictor.bridge.sent_command == PARKING
