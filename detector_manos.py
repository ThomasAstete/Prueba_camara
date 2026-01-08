import cv2
import mediapipe as mp
import pyautogui # <--- NUEVA LIBRERÍA
import time      # <--- Para evitar que presione la tecla 100 veces por segundo

cap = cv2.VideoCapture(0)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_drawing = mp.solutions.drawing_utils

# Variables para controlar el "cooldown" (tiempo de espera entre teclas)
ultimo_gesto = 0
tiempo_espera = 0

print("✅ IA lista. ✋ Abierta = Play | ✊ Puño = Pausa")

while cap.isOpened():
    success, image = cap.read()
    if not success: continue

    image = cv2.flip(image, 1)
    alto, ancho, _ = image.shape
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = hands.process(image_rgb)

    dedos_levantados = -1 # -1 significa "no hay mano"

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(image, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            lmList = []
            for id, lm in enumerate(hand_landmarks.landmark):
                cx, cy = int(lm.x * ancho), int(lm.y * alto)
                lmList.append([id, cx, cy])

            if len(lmList) != 0:
                dedos_ids = [8, 12, 16, 20]
                contador = 0
                
                # Pulgar (Lógica simple)
                if lmList[4][1] < lmList[3][1]: contador += 1
                
                # Otros 4 dedos
                for id in dedos_ids:
                    if lmList[id][2] < lmList[id-2][2]: contador += 1
                
                dedos_levantados = contador

    # --- SECCIÓN DE CONTROL DE PC ---
    
    # Solo actuamos si pasó suficiente tiempo desde la última acción (1 segundo)
    if time.time() - tiempo_espera > 1.0: 
        
        # Gesto: PUÑO CERRADO (0 dedos) -> PAUSA (Espacio)
        if dedos_levantados == 0:
            cv2.putText(image, "PAUSA", (200, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
            pyautogui.press('space') # Simula presionar Barra Espaciadora
            tiempo_espera = time.time() # Reseteamos el reloj
            
        # Gesto: MANO ABIERTA (5 dedos) -> PLAY (Espacio)
        elif dedos_levantados == 5:
            cv2.putText(image, "PLAY", (200, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)
            pyautogui.press('space') 
            tiempo_espera = time.time()

    # -------------------------------

    # Mostrar info
    cv2.rectangle(image, (20, 20), (170, 170), (0, 255, 0), cv2.FILLED)
    # Si no detecta mano, ponemos un guion "-"
    texto_mostrar = str(dedos_levantados) if dedos_levantados != -1 else "-"
    cv2.putText(image, texto_mostrar, (45, 145), cv2.FONT_HERSHEY_PLAIN, 10, (255, 0, 0), 12)
    
    cv2.imshow('Control IA', image)
    if cv2.waitKey(5) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()