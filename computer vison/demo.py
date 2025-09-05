import cv2
import urllib.request
import numpy as np
import requests
import json
import time
import os

#url_esp32_cam = 'http://192.168.100.141/cam-lo.jpg'
url_esp32_cam = 'http://192.168.0.156/cam-lo.jpg'
url_flask_server = 'http://192.168.0.47:9090/classify'

ROI_X_RATIO_START = 0.20
ROI_Y_RATIO_START = 0.20
ROI_X_RATIO_END = 0.80
ROI_Y_RATIO_END = 0.80

LOWER_RED1 = np.array([0, 120, 70])
UPPER_RED1 = np.array([10, 255, 255])
LOWER_RED2 = np.array([170, 120, 70])
UPPER_RED2 = np.array([179, 255, 255])
LOWER_GREEN = np.array([36, 100, 100])
UPPER_GREEN = np.array([86, 255, 255])
LOWER_BLUE = np.array([90, 100, 100])
UPPER_BLUE = np.array([130, 255, 255])
MIN_CONTOUR_AREA = 300


def process_color_in_roi(roi_to_draw_on, hsv_roi, lower_bound1, upper_bound1, color_name,
                         text_and_contour_color_bgr, lower_bound2=None, upper_bound2=None):
    detected_color_objects = []
    if lower_bound2 is not None and upper_bound2 is not None:
        mask1 = cv2.inRange(hsv_roi, lower_bound1, upper_bound1)
        mask2 = cv2.inRange(hsv_roi, lower_bound2, upper_bound2)
        color_mask = cv2.bitwise_or(mask1, mask2)
    else:
        color_mask = cv2.inRange(hsv_roi, lower_bound1, upper_bound1)

    kernel = np.ones((3, 3), np.uint8)
    color_mask = cv2.erode(color_mask, kernel, iterations=1)
    color_mask = cv2.dilate(color_mask, kernel, iterations=2)
    cnts, _ = cv2.findContours(color_mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    for c in cnts:
        area = cv2.contourArea(c)
        if area > MIN_CONTOUR_AREA:
            cv2.drawContours(roi_to_draw_on, [c], -1, text_and_contour_color_bgr, 2)
            M = cv2.moments(c)
            cx_roi, cy_roi = -1, -1
            if M["m00"] != 0:
                cx_roi = int(M["m10"] / M["m00"])
                cy_roi = int(M["m01"] / M["m00"])
                cv2.putText(roi_to_draw_on, color_name, (cx_roi - 25, cy_roi - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, text_and_contour_color_bgr, 2)

            x_roi, y_roi, w_roi, h_roi = cv2.boundingRect(c)
            detected_color_objects.append({
                "color_name": color_name,
                "area_roi": float(area), 
                
            })
    return color_mask, detected_color_objects
cv2.namedWindow("Live Transmission", cv2.WINDOW_AUTOSIZE)
cv2.namedWindow("ROI Combined Mask", cv2.WINDOW_AUTOSIZE)
cv2.namedWindow("ROI Detected Colors", cv2.WINDOW_AUTOSIZE)

last_request_time = time.time()
REQUEST_INTERVAL = 2
last_printed_colors_tuple = tuple() 


while True:
    all_detected_colors_in_frame_details = []
    combined_mask_roi_display = None
    res_roi_display = None
    frame_original = None

    try:
        img_resp = urllib.request.urlopen(url_esp32_cam, timeout=2)
        imgnp = np.array(bytearray(img_resp.read()), dtype=np.uint8)
        frame_original = cv2.imdecode(imgnp, -1)

        if frame_original is None:
            current_colors_tuple = tuple() 
            if current_colors_tuple != last_printed_colors_tuple:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] CLIENT: Không thể giải mã frame / Mất tín hiệu cam.")
                last_printed_colors_tuple = current_colors_tuple
            
            frame_to_display_and_process = np.zeros((240, 320, 3), dtype=np.uint8)
            cv2.putText(frame_to_display_and_process, "No Cam Signal", (30,120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
            cv2.imshow("Live Transmission", frame_to_display_and_process)
            key = cv2.waitKey(100)
            if key == ord('q'): break
            continue
    except Exception as e:
        current_colors_tuple = tuple() 
        if current_colors_tuple != last_printed_colors_tuple:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] CLIENT: Lỗi khi lấy/giải mã frame: {e}")
            last_printed_colors_tuple = current_colors_tuple

        frame_to_display_and_process = np.zeros((240, 320, 3), dtype=np.uint8)
        cv2.putText(frame_to_display_and_process, "Cam Error", (30,120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)
        cv2.imshow("Live Transmission", frame_to_display_and_process)
        key = cv2.waitKey(100)
        if key == ord('q'): break
        continue

    frame_to_display_and_process = frame_original.copy()
    frame_height, frame_width = frame_to_display_and_process.shape[:2]

    roi_x1 = int(frame_width * ROI_X_RATIO_START)
    roi_y1 = int(frame_height * ROI_Y_RATIO_START)
    roi_x2 = int(frame_width * ROI_X_RATIO_END)
    roi_y2 = int(frame_height * ROI_Y_RATIO_END)

    cv2.rectangle(frame_to_display_and_process, (roi_x1, roi_y1), (roi_x2, roi_y2), (0, 255, 255), 2)

    roi_original_for_res_local = None
    roi_to_draw_on = None

    if roi_x1 < roi_x2 and roi_y1 < roi_y2:
        if frame_to_display_and_process[roi_y1:roi_y2, roi_x1:roi_x2].size > 0:
            roi_original_for_res_local = frame_to_display_and_process[roi_y1:roi_y2, roi_x1:roi_x2].copy()
            roi_to_draw_on = frame_to_display_and_process[roi_y1:roi_y2, roi_x1:roi_x2]
        else:
            roi_to_draw_on = None
    else:
        roi_to_draw_on = None

    if roi_to_draw_on is not None and roi_to_draw_on.size > 0:
        hsv_roi = cv2.cvtColor(roi_to_draw_on, cv2.COLOR_BGR2HSV)
        mask_r, detected_r = process_color_in_roi(roi_to_draw_on, hsv_roi, LOWER_RED1, UPPER_RED1, "RED", (0, 0, 255), LOWER_RED2, UPPER_RED2)
        mask_g, detected_g = process_color_in_roi(roi_to_draw_on, hsv_roi, LOWER_GREEN, UPPER_GREEN, "GREEN", (0, 255, 0))
        mask_b, detected_b = process_color_in_roi(roi_to_draw_on, hsv_roi, LOWER_BLUE, UPPER_BLUE, "BLUE", (255, 0, 0))

        all_detected_colors_in_frame_details.extend(detected_r)
        all_detected_colors_in_frame_details.extend(detected_g)
        all_detected_colors_in_frame_details.extend(detected_b)

        combined_mask_roi_display = cv2.bitwise_or(mask_r, mask_g)
        combined_mask_roi_display = cv2.bitwise_or(combined_mask_roi_display, mask_b)
        if roi_original_for_res_local is not None:
             res_roi_display = cv2.bitwise_and(roi_original_for_res_local, roi_original_for_res_local, mask=combined_mask_roi_display)
    current_detected_color_names = sorted(list(set(item['color_name'] for item in all_detected_colors_in_frame_details)))
    current_colors_tuple_for_printing = tuple(current_detected_color_names)


    if current_colors_tuple_for_printing != last_printed_colors_tuple:
        if not current_colors_tuple_for_printing: 
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] CLIENT: Không phát hiện màu nào.")
        else: 
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] CLIENT: Màu sắc phát hiện được: {list(current_colors_tuple_for_printing)}")
        last_printed_colors_tuple = current_colors_tuple_for_printing 
    current_time = time.time()
    if (current_time - last_request_time > REQUEST_INTERVAL) and frame_original is not None:
        try:
            _, img_encoded = cv2.imencode('.jpg', frame_original)
            image_data_to_send = img_encoded.tobytes()
            files_to_send = {'image': ('frame.jpg', image_data_to_send, 'image/jpeg')}
            payload_data = {'colors_data': json.dumps(all_detected_colors_in_frame_details)}

            response = requests.post(url_flask_server, files=files_to_send, data=payload_data, timeout=3)
            response.raise_for_status()
            server_response = response.json()
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] CLIENT: Phản hồi từ Server: {server_response}")
            last_request_time = current_time
        except requests.exceptions.RequestException as e:
            print(f"Lỗi khi gửi dữ liệu đến Flask server: {e}")
        except Exception as e:
            print(f"Đã xảy ra lỗi không mong muốn trong quá trình giao tiếp với server: {e}")

    cv2.imshow("Live Transmission", frame_to_display_and_process)
    if combined_mask_roi_display is not None and combined_mask_roi_display.size > 0 :
        cv2.imshow("ROI Combined Mask", combined_mask_roi_display)
    if res_roi_display is not None and res_roi_display.size > 0:
        cv2.imshow("ROI Detected Colors", res_roi_display)

    key = cv2.waitKey(5)
    if key == ord('q'):
        print("Đang thoát...")
        break

cv2.destroyAllWindows()
print("Đã thoát script OpenCV client.")