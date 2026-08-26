import math

from ai_arm.gesture_controller import GestureController


def test_turn_left_when_hand_moves_left_of_center():
    controller = GestureController()
    hand = {
        "wrist": (120, 240),
        "index_tip": (90, 180),
        "thumb_tip": (100, 200),
        "middle_tip": (150, 190),
        "pinky_tip": (180, 200),
    }

    result = controller.analyze(hand, frame_width=320, frame_height=240)

    assert result["turn"] == "left"


def test_move_down_when_hand_moved_closer_to_camera():
    controller = GestureController()
    hand = {
        "wrist": (150, 160),
        "index_tip": (145, 110),
        "thumb_tip": (165, 120),
        "middle_tip": (160, 120),
        "pinky_tip": (170, 140),
    }

    result = controller.analyze(hand, frame_width=320, frame_height=240)

    assert result["approach"] == "near"


def test_grip_when_index_and_thumb_are_close():
    controller = GestureController()
    hand = {
        "wrist": (160, 170),
        "index_tip": (150, 170),
        "thumb_tip": (155, 170),
        "middle_tip": (190, 180),
        "pinky_tip": (210, 180),
    }

    result = controller.analyze(hand, frame_width=320, frame_height=240)

    assert result["grip"] == "close"


def test_open_hand_is_not_gripping():
    controller = GestureController()
    hand = {
        "wrist": (160, 170),
        "index_tip": (200, 150),
        "thumb_tip": (80, 150),
        "middle_tip": (200, 100),
        "pinky_tip": (220, 150),
    }

    result = controller.analyze(hand, frame_width=320, frame_height=240)

    assert result["grip"] == "open"
