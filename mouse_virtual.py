import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import time

# --- AJUSTES DE CALIBRACIÓN ---
ancho_cam, alto_cam = 640, 480
margen = 140          # <--- SÚBELO si no llegas a las esquinas (ej. 150)
suavizado = 7         # <--- SÚBELO si el mouse tiembla mucho (ej. 10)
distancia_click = 30  # <--- BÁJALO si hace clicks falsos (ej. 25)

pyautogui.FAILSAFE = False
cap = cv2.VideoCapture(0)
cap.set(3, ancho_cam)
cap.set(4, alto_cam)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_drawing = mp.solutions.drawing_utils

ancho_pantalla, alto_pantalla = pyautogui.size()
prev_x, prev_y = 0, 0
curr_x, curr_y = 0, 0
click_estado = False # Para saber si ya estamos manteniendo el click presionado

print("🔧 Modo Diagnóstico Iniciado")

while cap.isOpened():
    success, image = cap.read()
    if not success: continue

    image = cv2.flip(image, 1)
    img_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    
    # Dibujar cuadro guía
    cv2.rectangle(image, (margen, margen), (ancho_cam - margen, alto_cam - margen), (255, 0, 255), 2)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(image, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Coordenadas Índice (8) y Pulgar (4)
            x8 = int(hand_landmarks.landmark[8].x * ancho_cam)
            y8 = int(hand_landmarks.landmark[8].y * alto_cam)
            x4 = int(hand_landmarks.landmark[4].x * ancho_cam)
            y4 = int(hand_landmarks.landmark[4].y * alto_cam)

            # Mapeo de movimiento
            x_mouse = np.interp(x8, (margen, ancho_cam - margen), (0, ancho_pantalla))
            y_mouse = np.interp(y8, (margen, alto_cam - margen), (0, alto_pantalla))

            # Suavizado
            curr_x = prev_x + (x_mouse - prev_x) / suavizado
            curr_y = prev_y + (y_mouse - prev_y) / suavizado

            pyautogui.moveTo(curr_x, curr_y)
            prev_x, prev_y = curr_x, curr_y

            # --- LÓGICA DE CLICK MEJORADA ---
            # Distancia euclidiana
            distancia = int(np.hypot(x8 - x4, y8 - y4))

            # MOSTRAR LA DISTANCIA EN PANTALLA (Para que calibres)
            cv2.putText(image, f'Dist: {distancia}', (40, 40), cv2.FONT_HERSHEY_COMPLEX, 1, (255, 255, 255), 2)

            if distancia < distancia_click:
                cv2.circle(image, (x8, y8), 15, (0, 255, 0), cv2.FILLED)
                cv2.putText(image, "CLICK", (40, 80), cv2.FONT_HERSHEY_COMPLEX, 1, (0, 255, 0), 2)
                
                if not click_estado: # Si no estaba clickeado, hacemos click abajo
                    pyautogui.mouseDown()
                    click_estado = True
            else:
                if click_estado: # Si estaba clickeado y se separaron, soltamos
                    pyautogui.mouseUp()
                    click_estado = False
            
    cv2.imshow("Mouse Virtual - Diagnostico", image)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()