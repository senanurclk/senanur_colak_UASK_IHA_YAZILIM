import cv2
import numpy as np

def mavi_nesneleri_isle(frame, mask_blue, min_alan=500):
    cikti = frame.copy()
    konturlar, _ = cv2.findContours(
        mask_blue, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    mavi_sayisi = 0

    for kontur in konturlar:
        if cv2.contourArea(kontur) < min_alan:
            continue

        mavi_sayisi += 1
        cv2.drawContours(cikti, [kontur], -1, (255, 255, 0), 2)

        moment = cv2.moments(kontur)
        if moment["m00"] != 0:
            cx = int(moment["m10"] / moment["m00"])
            cy = int(moment["m01"] / moment["m00"])
            cv2.circle(cikti, (cx, cy), 7, (0, 255, 255), -1)

    return cikti, mavi_sayisi

def main():
    cap = cv2.VideoCapture(0)

    mavi_alt = np.array([100, 120, 70])
    mavi_ust = np.array([135, 255, 255])

    kirmizi_alt_1 = np.array([0, 120, 70])
    kirmizi_ust_1 = np.array([10, 255, 255])

    kirmizi_alt_2 = np.array([170, 120, 70])
    kirmizi_ust_2 = np.array([179, 255, 255])

    min_alan = 500

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        mask_blue = cv2.inRange(hsv, mavi_alt, mavi_ust)

        mask_red_1 = cv2.inRange(hsv, kirmizi_alt_1, kirmizi_ust_1)
        mask_red_2 = cv2.inRange(hsv, kirmizi_alt_2, kirmizi_ust_2)
        mask_red = cv2.bitwise_or(mask_red_1, mask_red_2)

        contour_blue, mavi_sayisi = mavi_nesneleri_isle(frame, mask_blue, min_alan)

        kirmizi_var = cv2.countNonZero(mask_red) > 0

        if kirmizi_var:
            print("Tehdit Algılandı")
        elif mavi_sayisi == 0:
            print("Nesne Bulunamadı")

        cv2.imshow("mask_blue", mask_blue)
        cv2.imshow("mask_red", mask_red)
        cv2.imshow("contour_blue", contour_blue)

        tus = cv2.waitKey(1) & 0xFF
        if tus == ord("q") or tus == ord("Q"):
            break

    cap.release()
    cv2.destroyAllWindows()


main()