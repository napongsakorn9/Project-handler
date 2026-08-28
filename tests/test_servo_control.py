from ai_arm.servo_control import ServoArmController


def test_servo_controller_moves_gradually_toward_target():
    controller = ServoArmController()
    controller.current = {1: 90, 2: 90, 3: 90, 4: 90, 5: 90, 6: 30}
    controller.target = {1: 30, 2: 90, 3: 90, 4: 90, 5: 90, 6: 30}

    next_state = controller.step()

    assert next_state[1] < 90
    assert next_state[1] > 30


def test_servo_controller_holds_last_position_when_no_new_gesture():
    controller = ServoArmController()
    controller.current = {1: 90, 2: 90, 3: 90, 4: 90, 5: 90, 6: 30}
    controller.target = {1: 90, 2: 90, 3: 90, 4: 90, 5: 90, 6: 30}

    next_state = controller.step()

    assert next_state == {1: 90, 2: 90, 3: 90, 4: 90, 5: 90, 6: 30}
