
import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import math
import time
import os

# Volume control imports (Windows only)
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

frame_reduction = 100

# Initialize MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# Screen size
screen_width, screen_height = pyautogui.size()

# Volume setup
devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(
    IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))
vol_range = volume.GetVolumeRange()
min_vol = vol_range[0]
max_vol = vol_range[1]

# Webcam 
cap = cv2.VideoCapture(0)

# for scrolling section
prev_y = None
scroll_direction = 0   # 1 = up, -1 = down
scrolling = False
scroll_speed = 40
pyautogui.FAILSAFE = False

# for screenshot
screenshot_start_time = None
screenshot_delay = 1   # seconds
# Path: Pictures/Screenshots
save_folder = save_folder = r"C:\Users\vedan\OneDrive\Pictures\Screenshots"
# Create folder if not exists
os.makedirs(save_folder, exist_ok=True)

prev_click_time = 0
click_delay = 0.3

def get_finger_states(hand_landmarks):
    fingers = []

    # Thumb
    if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # Other 4 fingers
    tip_ids = [8, 12, 16, 20]
    for tip in tip_ids:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers

while True:
    success, frame = cap.read()
    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb_frame)

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:

            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            fingers = get_finger_states(hand_landmarks)

            total_fingers = fingers.count(1)

            # Index finger tip
            index_x = int(hand_landmarks.landmark[8].x * screen_width)
            index_y = int(hand_landmarks.landmark[8].y * screen_height)

            # Gesture: One finger → Move cursor
            if total_fingers == 1 and fingers[1] == 1:
                cam_x = hand_landmarks.landmark[8].x * frame.shape[1]
                cam_y = hand_landmarks.landmark[8].y * frame.shape[0]

                # Convert to screen coordinates
                screen_x = np.interp(cam_x,(frame_reduction, frame.shape[1] - frame_reduction),(0, screen_width))
                screen_y = np.interp(cam_y,(frame_reduction, frame.shape[0] - frame_reduction),(0, screen_height))

                # Prevent mouse from hitting extreme edges
                screen_x = np.clip(screen_x, 1, screen_width - 2)
                screen_y = np.clip(screen_y, 1, screen_height - 2)

                pyautogui.moveTo(screen_x, screen_y, duration=0.05)

            # Gesture: Two fingers → Left click
            if total_fingers == 2 and fingers[1] == 1 and fingers[2] == 1:
                if time.time() - prev_click_time > click_delay:
                    pyautogui.click()
                    prev_click_time = time.time()

            # Gesture: Three fingers → Right click
            if total_fingers == 3:
                if time.time() - prev_click_time > click_delay:
                    pyautogui.rightClick()
                    prev_click_time = time.time()

            # Gesture: Four fingers → Scroll
            # Gesture: 4 fingers (no thumb)
            if total_fingers >= 4:

                current_y = hand_landmarks.landmark[9].y

                if prev_y is not None:
                    diff = current_y - prev_y

                    # Detect direction only when movement happens
                    if abs(diff) > 0.02:
                        if diff < 0:
                            scroll_direction = 1   # UP
                        else:
                            scroll_direction = -1  # DOWN

                        scrolling = True

                prev_y = current_y

            else:
                scrolling = False
                prev_y = None
            if scrolling:
                 pyautogui.scroll(scroll_direction * scroll_speed)

            #Screenshot (Index + Middle Finger only)
            # Gesture: Victory ✌️ (Index + Middle only)
            if fingers[1] == 1 and fingers[2] == 1 and fingers[3] == 0 and fingers[4] == 0:

                # Start timer if not started
                if screenshot_start_time is None:
                    screenshot_start_time = time.time()

                # Check if held for 1 second
                elif time.time() - screenshot_start_time > screenshot_delay:
                    screenshot = pyautogui.screenshot()
                    filename = f"screenshot_{int(time.time())}.png"
                    filepath = os.path.join(save_folder, filename)
                    screenshot.save(filepath)
                    print(f"Saved at: {filepath}")

                    print("Screenshot Taken 📸")

                    # Reset to avoid multiple screenshots
                    screenshot_start_time = None
                    time.sleep(1)   # small delay to prevent spam

            else:
                screenshot_start_time = None
                
            # Gesture: Thumb + Index → Volume Control
            # Gesture: Index + Little Finger → Volume Control
            if fingers[1] == 1 and fingers[4] == 1 and total_fingers == 2:

                index_x = hand_landmarks.landmark[8].x * frame.shape[1]
                index_y = hand_landmarks.landmark[8].y * frame.shape[0]

                little_x = hand_landmarks.landmark[20].x * frame.shape[1]
                little_y = hand_landmarks.landmark[20].y * frame.shape[0]

                # Distance between index and little finger
                length = math.hypot(index_x - little_x, index_y - little_y)

                # Map distance to system volume
                vol = np.interp(length, [30, 200], [min_vol, max_vol])
                volume.SetMasterVolumeLevel(vol, None)

                # Draw line for visualization
                cv2.line(frame, (int(index_x), int(index_y)), (int(little_x), int(little_y)), (0,255,0), 3)

    cv2.imshow("Hand Gesture Control", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
































# import cv2
# import mediapipe as mp
# import pyautogui
# import numpy as np
# import time

# pyautogui.FAILSAFE = False

# frame_reduction = 100
# smoothening = 3

# # Initialize MediaPipe
# mp_hands = mp.solutions.hands
# hands = mp_hands.Hands(max_num_hands=1)
# mp_draw = mp.solutions.drawing_utils

# # Screen size
# screen_width, screen_height = pyautogui.size()

# # Webcam
# cap = cv2.VideoCapture(0)

# prev_click_time = 0
# click_delay = 0.4

# prev_x, prev_y = 0, 0
# curr_x, curr_y = 0, 0


# def get_finger_states(hand_landmarks):
#     fingers = []

#     # Thumb
#     if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
#         fingers.append(1)
#     else:
#         fingers.append(0)

#     # Other fingers
#     tip_ids = [8, 12, 16, 20]
#     for tip in tip_ids:
#         if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
#             fingers.append(1)
#         else:
#             fingers.append(0)

#     return fingers


# while True:

#     success, frame = cap.read()
#     frame = cv2.flip(frame, 1)

#     rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#     result = hands.process(rgb_frame)

#     if result.multi_hand_landmarks:

#         for hand_landmarks in result.multi_hand_landmarks:

#             mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

#             fingers = get_finger_states(hand_landmarks)
#             total_fingers = fingers.count(1)

#             # Index finger
#             cam_x = hand_landmarks.landmark[8].x * frame.shape[1]
#             cam_y = hand_landmarks.landmark[8].y * frame.shape[0]

#             screen_x = np.interp(cam_x,
#                                  (frame_reduction, frame.shape[1] - frame_reduction),
#                                  (0, screen_width))

#             screen_y = np.interp(cam_y,
#                                  (frame_reduction, frame.shape[0] - frame_reduction),
#                                  (0, screen_height))

#             # Smooth movement
#             curr_x = prev_x + (screen_x - prev_x) / smoothening
#             curr_y = prev_y + (screen_y - prev_y) / smoothening

#             # Gesture 1 : Move Cursor
#             if total_fingers == 1 and fingers[1] == 1:
#                 pyautogui.moveTo(curr_x, curr_y)

#             prev_x, prev_y = curr_x, curr_y

#             # Gesture 2 : Left Click
#             if total_fingers == 2 and fingers[1] == 1 and fingers[2] == 1:
#                 if time.time() - prev_click_time > click_delay:
#                     pyautogui.click()
#                     prev_click_time = time.time()

#             # Gesture 3 : Right Click
#             if total_fingers == 3:
#                 if time.time() - prev_click_time > click_delay:
#                     pyautogui.rightClick()
#                     prev_click_time = time.time()

#             # Gesture 4 : Screenshot
#             if total_fingers == 5:
#                 screenshot = pyautogui.screenshot()
#                 screenshot.save(f"screenshot_{int(time.time())}.png")
#                 time.sleep(1)

#     cv2.imshow("Hand Gesture Control", frame)

#     if cv2.waitKey(1) & 0xFF == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()