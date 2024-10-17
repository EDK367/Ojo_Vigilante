import cv2
import mediapipe as mp

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence = 0.7,
                       min_tracking_confidence = 0.7)
mp_drawing = mp.solutions.drawing_utils
cap = cv2.VideoCapture(0)

def count_fingers(hand_landmarks):
    finger_tips_ids = [4,8,12,16,20]
    finger_pip_ids = [3,7,11,15,19]
    count = 0
    all_closed = True
    
    for tip_id, pip_id in zip(finger_tips_ids, finger_pip_ids):
        if hand_landmarks.landmark[tip_id].y < hand_landmarks.landmark[pip_id].y:
            count += 1
            all_closed = False
    if all_closed:
        return 0
    else:
        return count
    
while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    frame = cv2.GaussianBlur(frame, (5,5),0)
    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)
    
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            fingers_count = count_fingers(hand_landmarks)
            cv2.putText(frame, f'Dedos: {fingers_count}', (10,70), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,25,45), 2)
            
    cv2.imshow("Manos de ojo Vigilante", frame)
    k = cv2.waitKey(1) & 0xFF
    if not cv2.getWindowProperty("Manos de ojo Vigilante", cv2.WND_PROP_VISIBLE):
        break
    if k == ord('f') or k == 27:
        break
        
cap.release()
cv2.destroyAllWindows()