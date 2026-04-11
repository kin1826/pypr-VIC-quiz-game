# Mosquito Quiz Game (VKU Theme)

Game quiz tương tác thời gian thực bằng **Python + OpenCV + MediaPipe + PIL**.

## Tính năng
- 5 câu hỏi mỗi lượt chơi
- Muỗi mang đáp án A/B/C/D bay ngẫu nhiên
- Dùng camera để nhận diện bàn tay
- Chỉ khi **nắm tay** mới chọn đáp án
- Điểm:
  - Đúng: +10
  - Sai: -5
  - Hết giờ: 0
- UI theo tông màu VKU
- Hỗ trợ tiếng Việt bằng PIL
- Có camera preview góc trái dưới
- Có nền công viên và ảnh muỗi PNG tách nền

## Cài đặt
```bash
python -m pip install -r requirements.txt
```

## Chạy game
```bash
python main.py
```

## Điều khiển
- `SPACE`: bắt đầu / chơi lại
- `Q` hoặc `ESC`: thoát

## Ảnh cho câu hỏi
- Thả ảnh câu hỏi vào thư mục `data/question_images/`.
- Trong `data/quiz.csv`, cột `image_link` chỉ cần ghi tên file, ví dụ: `alan_turing.jpg`.
- Bạn vẫn có thể dùng đường dẫn tương đối từ thư mục `data` hoặc đường dẫn tuyệt đối nếu cần.

## Ghi chú font tiếng Việt
Code sẽ tự thử các font phổ biến:
- `assets/font.ttf`
- `C:/Windows/Fonts/arial.ttf`
- `C:/Windows/Fonts/tahoma.ttf`
- font mặc định nếu không tìm thấy

Nếu ký tự tiếng Việt hiển thị chưa đẹp, hãy tự thêm file `assets/font.ttf` (ví dụ Noto Sans hoặc Arial Unicode) trên máy của bạn.
