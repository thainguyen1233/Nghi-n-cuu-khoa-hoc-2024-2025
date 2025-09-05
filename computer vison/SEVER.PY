from flask import Flask, request, jsonify
import os
from datetime import datetime
import json

app = Flask(__name__)

UPLOAD_FOLDER = 'captured_images'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Biến toàn cục lưu danh sách tên màu gần nhất (ví dụ: ["RED", "BLUE"])
latest_detected_colors_summary = []

@app.route('/classify', methods=['POST'])
def classify():
    global latest_detected_colors_summary

    if 'image' not in request.files:
        return {"message": "Không có phần 'image' trong request"}, 400
    
    image_file = request.files['image']
    if not image_file or image_file.filename == '':
        return {"message": "Không có hình ảnh nào được chọn/gửi"}, 400

    # Nhận dữ liệu màu từ form-data
    colors_json_string = request.form.get('colors_data')
    detected_colors_list = []

    if colors_json_string:
        try:
            detected_colors_list = json.loads(colors_json_string)
            if isinstance(detected_colors_list, list):
                if detected_colors_list:
                    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] SERVER: Dữ liệu màu nhận được: {detected_colors_list}")
                else:
                    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] SERVER: Danh sách màu rỗng.")
            else:
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] SERVER: 'colors_data' không phải danh sách.")
                detected_colors_list = []
        except json.JSONDecodeError:
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] SERVER: Lỗi JSON trong 'colors_data'.")
            return {"message": "Định dạng JSON không hợp lệ cho 'colors_data'"}, 400
    else:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] SERVER: Không nhận được 'colors_data' từ client.")

    # Lưu hình ảnh
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    original_filename = image_file.filename
    extension = original_filename.rsplit('.', 1)[-1].lower() if '.' in original_filename else 'jpg'
    filename = f"image_{timestamp}.{extension}"
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    image_file.save(filepath)

    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] SERVER: Đã lưu hình ảnh vào {filepath}")

    # Tạo danh sách tên màu từ dữ liệu chi tiết
    current_detected_colors_summary = [item.get('color_name', 'Không xác định') for item in detected_colors_list]

    # Cập nhật biến toàn cục
    latest_detected_colors_summary = current_detected_colors_summary
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] SERVER: Cập nhật latest_detected_colors_summary: {latest_detected_colors_summary}")

    return {
        "message": "Đã nhận hình ảnh và dữ liệu màu.",
        "image_saved_as": filename,
        "detected_colors_summary": current_detected_colors_summary,
        "full_color_data_received": detected_colors_list
    }, 200

# Endpoint cho ESP8266 lấy dữ liệu màu mới nhất
@app.route('/get_latest_color', methods=['GET'])
def get_latest_color():
    global latest_detected_colors_summary
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] SERVER: Trả về latest_detected_colors_summary: {latest_detected_colors_summary}")
    return jsonify(latest_detected_colors_summary)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9090, debug=True)
