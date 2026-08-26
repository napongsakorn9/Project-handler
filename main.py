from __future__ import annotations

import argparse

from ai_arm.hand_pipeline import HandControlPipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="AI robotic arm controlled by hand gestures and Arduino UNO")
    parser.add_argument("--camera", type=int, default=0, help="Camera index to use")
    parser.add_argument("--port", type=str, default=None, help="Serial port for Arduino UNO, e.g. /dev/ttyUSB0 or COM3")
    parser.add_argument("--preview", action="store_true", help="Run the live preview without requiring a trained model")
    args = parser.parse_args()

    if args.preview:
        from preview_app import run_preview

        run_preview(camera_index=args.camera, serial_port=args.port)
        return

    pipeline = HandControlPipeline(camera_index=args.camera, serial_port=args.port)
    pipeline.run()


if __name__ == "__main__":
    main()
