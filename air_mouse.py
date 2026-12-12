import cv2
import mediapipe as mp
import pyautogui
import math
import time

# ==========================================
# AIR MOUSE - COMPUTER VISION PROJECT
# ==========================================

# Mouse settings
screen_w, screen_h = pyautogui.size()
pyautogui.PAUSE = 0.01

# Camera
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# MediaPipe
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# ==========================================
# VARIABLES
# ==========================================

prev_x = screen_w // 2
prev_y = screen_h // 2

smooth = 5

last_left_click = 0
last_right_click = 0

click_delay = 0.5

previous_scroll_y = None

# ==========================================
# FUNCTIONS
# ==========================================

def distance(x1, y1, x2, y2):
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


def finger_up(hand, tip, pip):
    return hand.landmark[tip].y < hand.landmark[pip].y


# ==========================================
# START
# ==========================================

print("--------------------------------")
print("       AIR MOUSE STARTED")
print("--------------------------------")
print("INDEX FINGER  = MOVE")
print("PINCH          = LEFT CLICK")
print("TWO FINGERS    = RIGHT CLICK")
print("OPEN HAND      = SCROLL")
print("Q / ESC        = EXIT")
print("--------------------------------")

while True:

    success, frame = cap.read()

    if not success:
        print("ERROR: Camera could not be opened.")
        break

    # Mirror camera
    frame = cv2.flip(frame, 1)

    h, w, _ = frame.shape

    # Convert BGR -> RGB
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Detect hand
    results = hands.process(rgb)

    gesture = "No Hand"

    if results.multi_hand_landmarks:

        hand = results.multi_hand_landmarks[0]

        # Draw hand skeleton
        mp_draw.draw_landmarks(
            frame,
            hand,
            mp_hands.HAND_CONNECTIONS
        )

        # ==================================
        # LANDMARKS
        # ==================================

        thumb = hand.landmark[4]
        index = hand.landmark[8]
        middle = hand.landmark[12]
        ring = hand.landmark[16]
        pinky = hand.landmark[20]

        # Pixel coordinates
        ix = int(index.x * w)
        iy = int(index.y * h)

        tx = int(thumb.x * w)
        ty = int(thumb.y * h)

        # ==================================
        # FINGER STATUS
        # ==================================

        index_up = finger_up(hand, 8, 6)
        middle_up = finger_up(hand, 12, 10)
        ring_up = finger_up(hand, 16, 14)
        pinky_up = finger_up(hand, 20, 18)

        # ==================================
        # PINCH DISTANCE
        # ==================================

        pinch = distance(ix, iy, tx, ty)

        # Draw line between thumb and index
        cv2.line(
            frame,
            (ix, iy),
            (tx, ty),
            (255, 0, 255),
            3
        )

        cv2.circle(
            frame,
            (ix, iy),
            10,
            (0, 255, 0),
            -1
        )

        # ==================================
        # 1. LEFT CLICK - PINCH
        # ==================================

        if pinch < 35:

            gesture = "LEFT CLICK"

            current_time = time.time()

            if current_time - last_left_click > click_delay:

                pyautogui.click()

                last_left_click = current_time

        # ==================================
        # 2. RIGHT CLICK - TWO FINGERS
        # ==================================

        elif index_up and middle_up and not ring_up and not pinky_up:

            gesture = "RIGHT CLICK"

            current_time = time.time()

            if current_time - last_right_click > click_delay:

                pyautogui.rightClick()

                last_right_click = current_time

        # ==================================
        # 3. OPEN HAND - SCROLL
        # ==================================

        elif index_up and middle_up and ring_up and pinky_up:

            gesture = "SCROLL"

            if previous_scroll_y is not None:

                movement = previous_scroll_y - iy

                if abs(movement) > 5:

                    scroll_amount = int(movement / 8)

                    scroll_amount = max(
                        -8,
                        min(8, scroll_amount)
                    )

                    pyautogui.scroll(scroll_amount)

            previous_scroll_y = iy

        # ==================================
        # 4. INDEX FINGER - MOVE CURSOR
        # ==================================

        elif index_up and not middle_up:

            gesture = "MOVE"

            # Keep cursor inside safe camera area
            camera_x = max(80, min(w - 80, ix))
            camera_y = max(80, min(h - 80, iy))

            # Convert camera coordinates to screen
            target_x = (camera_x - 80) / (w - 160)
            target_y = (camera_y - 80) / (h - 160)

            target_x = max(0, min(1, target_x))
            target_y = max(0, min(1, target_y))

            target_screen_x = target_x * screen_w
            target_screen_y = target_y * screen_h

            # Smooth movement
            current_x = prev_x + (
                target_screen_x - prev_x
            ) / smooth

            current_y = prev_y + (
                target_screen_y - prev_y
            ) / smooth

            pyautogui.moveTo(
                int(current_x),
                int(current_y)
            )

            prev_x = current_x
            prev_y = current_y

            previous_scroll_y = None

        # ==================================
        # 5. FIST - PAUSE
        # ==================================

        elif not index_up and not middle_up and not ring_up and not pinky_up:

            gesture = "PAUSED"

            previous_scroll_y = None

        else:

            gesture = "READY"

            previous_scroll_y = None

        # ==================================
        # DISPLAY GESTURE
        # ==================================

        cv2.putText(
            frame,
            "Gesture: " + gesture,
            (30, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

    # ======================================
    # UI
    # ======================================

    cv2.rectangle(
        frame,
        (0, 0),
        (w, 35),
        (30, 30, 30),
        -1
    )

    cv2.putText(
        frame,
        "AIR MOUSE | Q / ESC = EXIT",
        (15, 25),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )

    # Instructions
    cv2.putText(
        frame,
        "Index = Move | Pinch = Click | Two Fingers = Right Click",
        (20, h - 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        "Open Palm = Scroll | Fist = Pause",
        (20, h - 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 255),
        2
    )

    # Show camera
    cv2.imshow("AI Air Mouse", frame)

    # ======================================
    # EXIT
    # ======================================

    key = cv2.waitKey(1) & 0xFF

    if key == ord("q") or key == 27:
        break


# ==========================================
# CLEANUP
# ==========================================

cap.release()
cv2.destroyAllWindows()
hands.close()

print("Air Mouse stopped.")