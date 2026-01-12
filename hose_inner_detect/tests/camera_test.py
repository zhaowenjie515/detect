from core.services.camera_service import CameraService


if __name__ == "__main__":

    cam = CameraService("192.168.2.67", "192.168.2.22", 1)
    ret, msg = cam.load_device()
    print(msg)
