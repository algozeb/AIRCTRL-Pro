\# AIRCTRL Pro



\*\*AI-Powered Gesture Control System\*\*



AIRCTRL Pro is a computer vision-based desktop application that lets users control essential computer functions using real-time hand gestures captured through a webcam.



Built with Python, MediaPipe, OpenCV, and PySide6, it combines gesture recognition with a modern desktop dashboard.



\## Features



\- \*\*Virtual Mouse:\*\* Move the cursor, perform left and right clicks, and drag and drop using hand gestures.

\- \*\*Volume Control:\*\* Adjust system volume using thumb and index finger distance.

\- \*\*Brightness Control:\*\* Adjust screen brightness using hand gestures.

\- \*\*Media Control:\*\* Play/pause, skip to the next track, and return to the previous track.

\- \*\*Live Camera Preview:\*\* View real-time webcam input.

\- \*\*Gesture Recognition:\*\* Uses MediaPipe hand landmarks and a gesture stability engine.

\- \*\*System Monitoring:\*\* Displays CPU and RAM usage.

\- \*\*Activity Log:\*\* Tracks system activity and status updates.

\- \*\*Safety Handling:\*\* Handles controller errors and mouse fail-safe events.



\## Technology Stack



\- Python 3.12

\- OpenCV

\- MediaPipe

\- PySide6

\- PyAutoGUI

\- Pycaw

\- Screen Brightness Control

\- Psutil



\## Project Structure



```text

AIRCTRL-Pro/

│

├── dashboard.py

├── camera\_worker.py

├── gesture\_engine.py

│

├── mouse\_controller.py

├── volume\_controller.py

├── brightness\_controller.py

├── media\_controller.py

│

├── system\_monitor.py

├── performance\_monitor.py

│

├── requirements.txt

├── README.md

└── .gitignore

```



Additional experimental and testing files are also included in the repository.



\## Installation



\### 1. Clone the repository



```bash

git clone https://github.com/algozeb/AIRCTRL-Pro.git

cd AIRCTRL-Pro

```



\### 2. Create a virtual environment



```bash

python -m venv venv

```



\### 3. Activate the environment



\*\*Windows PowerShell:\*\*



```powershell

.\\venv\\Scripts\\Activate.ps1

```



\### 4. Install dependencies



```bash

python -m pip install -r requirements.txt

```



\## Run the Application



```bash

python dashboard.py

```



Allow webcam access when prompted.



\## Gesture Controls



| Mode | Gesture | Action |

|---|---|---|

| Virtual Mouse | Index finger movement | Move cursor |

| Virtual Mouse | Short thumb-index pinch | Left click |

| Virtual Mouse | Long thumb-index pinch | Drag and drop |

| Virtual Mouse | Two fingers | Right click |

| Volume | Thumb-index distance | Adjust volume |

| Brightness | Thumb-index distance | Adjust brightness |

| Media | Thumb up | Play/Pause |

| Media | Index finger only | Next track |

| Media | Index and middle fingers | Previous track |



Gesture availability may depend on lighting, camera positioning, and hand visibility.



\## System Architecture



```text

Webcam

&#x20;  ↓

OpenCV

&#x20;  ↓

MediaPipe Hand Tracking

&#x20;  ↓

Gesture Recognition Engine

&#x20;  ↓

Gesture Controllers

&#x20;  ↓

System Actions

```



The PySide6 dashboard manages the camera worker, controller modes, system monitoring, and activity updates.



\## Future Improvements



\- Enhanced gesture recognition and calibration

\- Customizable gesture mapping

\- Improved cross-device compatibility

\- Additional accessibility features

\- Further performance optimization



\## Author



\*\*algozeb\*\*



GitHub: https://github.com/algozeb



\---



\*AIRCTRL Pro — Bringing gesture-based interaction to desktop computing.\*
