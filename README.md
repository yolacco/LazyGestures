# Lazy Gestures

**Are you the laziest person on earth? Me too!! Control your PC with one hand and a webcam.** Scroll pages, change the volume and control your videos without touching mouse or keyboard. Handy when you are cooking, eating, or just too lazy to reach for the desk.
**Apart from jokes** it would really help me if you could answer this form: (ITALIAN: https://docs.google.com/forms/d/e/1FAIpQLSck2n8TcM3aFVM01MWDaUJX-VBYj_8AQDDFWWqwe_11CrToQg/viewform?usp=dialog) ENG:https://docs.google.com/forms/d/e/1FAIpQLSf8We3hHaKY4tLCf3N-3eM8S9EtXpm43rKe-pt19dDzOxN9kg/viewform?usp=dialog; and leave a feedback, i would really appreciate it and who knows, maybe i'll change stuff that you suggested and you could be mentioned in this beautiful repo ahah.

![Lazy Gestures demo](assets/lazy_gestures_demo_v2.gif)

> **Windows only.** Volume control and window detection use Windows features.

## Gestures

You start in **home**, where nothing happens by accident. Hold a pose until the circle fills up to enter a mode. Please note that these are just test variables and you can fully customize those in any module.

| Pose | Hold for | Goes to |
|---|---|---|
| Index finger | 0.6 s | **Scroll** |
| Index + middle | 0.6 s | **Volume** |
| Index + middle + ring | 0.6 s | **Media** |
| Horns (index + pinky) | 0.7 s | **Home**, from any mode |

### Scroll

Point your index finger up or down. The more you tilt it, the faster it scrolls; keep it horizontal to stop. The page under the mouse cursor is the one that scrolls. If you want to understand how i computed this check the scroll_notes program! 

### Volume

1. Pinch thumb and middle finger to start editing.
2. Open or close thumb and index finger to choose the level.
3. Pinch thumb and middle finger again to confirm.

The volume only changes when you confirm. If your hand leaves the frame, the edit is cancelled.

### Media

| Gesture | Action |
|---|---|
| Open palm | Play / pause |
| Index pointing right | Next |
| Index pointing left | Previous |

If the mouse cursor is over a YouTube window, the command goes to YouTube. Otherwise the standard Windows media keys are used, so Spotify and other players work too.

On YouTube, "previous" is the browser's back button, so it takes you to the last page you visited.

## Installation

You need Windows, a webcam and Python 3.12 or newer.

```bash
git clone <repository-url>
cd <repository-folder>
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Check that `hand_landmarker.task` is next to `main.py`. If it is missing, download it from the [MediaPipe Hand Landmarker page](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker).

## Usage

```bash
python main.py
```

| Key | Action |
|---|---|
| `d` | Demo mode: hides the webcam and shows only the hand skeleton |
| `Esc` | Quit |

Both keys work only while the program window is selected.

## How it works

The brief summary is that for every webcam frame:

1. [MediaPipe](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker) finds 21 points on the hand.
2. `ModeSwitcher` checks which fingers are up and decides the current mode.
3. `main.py` passes the hand to the active module only, so gestures never clash.

Distances are measured relative to the size of the hand, so gestures work whether you are close to the camera or further away.

If you want to discover more in depth what are the techniques that i used and developed to make this happen, make sure to check out the "notes" file of each module, in each of those i explain clearly the process of the code and how it is working, why i chose that and how i implemented it. 
Apart from that, the starting point, so hand recognition and hand tracking module is totally learnt from this video: https://www.youtube.com/watch?v=01sAkU_NvOY . 
```
main.py                              webcam loop, connects everything
hand_tracking_module.py              hand detection with MediaPipe
hand_landmarker.task                 MediaPipe model
fingers_modess.py                    tells which fingers are up
gestures/
    mode_switcher.py                 home and mode selection
    scroll_module.py                 scroll
    volume_control_module.py         volume
    multimedial_actions_module.py    play/pause, next, previous
*_notes.py                           standalone versions with my study notes
```

## Tuning

Every module takes its settings as arguments, so you can adjust them in `main.py`:

```python
scrollCtrl = ScrollController(maxStepsPerSec=25)
```

| Setting | Class | Default | Effect |
|---|---|---|---|
| `holdSelect` | `ModeSwitcher` | 0.6 | Seconds to enter a mode |
| `holdHome` | `ModeSwitcher` | 0.7 | Seconds to go back home |
| `maxStepsPerSec` | `ScrollController` | 15 | Maximum scroll speed |
| `sign` | `ScrollController` | 1 | Set to -1 to invert the scroll |
| `maxRatio` | `VolumeController` | 1.80 | Finger opening that means 100% |
| `holdTime` | `MediaController` | 0.4 | Seconds to hold a media gesture |

## Limitations

- Windows only, one hand at a time.
- Poor light or half-open fingers make poses harder to recognise.

- Media actions work only on system default audio reproduction apps and yt cause i needed to select keywords for what to recognize as a reproducible source. But it is easy to implement and add exceptions. Will sure do in the future. YouTube is detected from the window title, so its tab must be the visible one.

## Privacy

Webcam images are processed on your computer. This program does not record or upload them.

MediaPipe, the Google library used for hand detection, does not send images to Google, but it does send Google metrics about its performance and usage. See the [MediaPipe privacy notice](https://developers.google.com/edge/mediapipe/solutions/privacy).

## Credits

- Built with [MediaPipe](https://github.com/google-ai-edge/mediapipe), [OpenCV](https://github.com/opencv/opencv-python), [pycaw](https://github.com/AndreMiras/pycaw) and [pynput](https://github.com/moses-palmer/pynput).
- Developed with the help of [Claude](https://claude.ai), which i used for the interface (loading circle and everything you see that is interface),readme, and developing the modules only!!! Programs are made by me and the only thing i used claude for in initial programs(the ones with the notes) is for stuff that i didnt know was already built like pycaw. In developing Claude helped me with rewriting my programs as module, cause you know, this project is LazyGestures, do you expect me to not be lazy? I am THE lazy. Btw nobody needs to feel ashamed of using ai, it is a powerful and useful tool for developers and i totally support ai projects. The only thing that devs need to take into account, is understanding what ai does. In this case it is not hard or high level programming code, so it was easier for me. But if you can understand what ai does and it can help you, you'd be a fool if you don't use it
- Started everything from this beautiful video about cv: https://www.youtube.com/watch?v=01sAkU_NvOY

## Feedback

This is a first version and I am still working on it. Ideas, bugs and gestures that feel awkward are all welcome: please open an issue.

## License

[MIT](LICENSE)
