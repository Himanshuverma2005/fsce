# Air Drawing

Air Drawing is a Python application that lets you draw in the air using your webcam and hand gestures. It uses OpenCV and MediaPipe to detect your hand and interpret gestures for drawing, erasing, and changing colors.

## Description

This project demonstrates real-time hand gesture recognition to create a virtual drawing experience. By tracking your hand movements through your webcam, the application allows you to draw, erase, and switch colors on a digital canvas without touching any physical surface. The intuitive gesture controls make it easy and fun to create digital art or sketches in mid-air, showcasing the power of computer vision and gesture-based interfaces.

## Features

- **Draw:** Raise your index finger to draw on the canvas.
- **Erase:** Raise your index and middle fingers to erase at the touch point.
- **Change Color:** Raise all five fingers to switch drawing colors.
- **Clear Canvas:** Press `c` to clear the canvas.
- **Save Drawing:** Press `s` to save your drawing as `air_drawing.png`.
- **Quit:** Press `q` to exit the application.

## Requirements

- Python 3.7+
- Webcam

Install dependencies with:

```sh
pip install -r requirements.txt
```

## Usage

Run the application:

```sh
python air_drawing.py
```

Follow the on-screen instructions and use your hand gestures in front of the webcam to draw.

## Dependencies

- [opencv-python](https://pypi.org/project/opencv-python/)
- [mediapipe](https://pypi.org/project/mediapipe/)
- [numpy](https://pypi.org/project/numpy/)

## License

This project is provided only for educational Purpose 