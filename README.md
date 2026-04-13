# 🎮 PYPR VIC Quiz Game

Một dự án game trắc nghiệm đơn giản viết bằng Python do VIC (VKU IT CLUB), dùng để học và luyện tập lập trình qua nhiều phiên bản phát triển.

Liên hệ: [VIC FANPAGE](https://www.facebook.com/vic.club.vku)

---

## 📌 Giới thiệu

**PYPR VIC Quiz Game** là một ứng dụng quiz chạy trên console.
Dự án được xây dựng theo từng phiên bản (branch), mỗi version sẽ bổ sung thêm tính năng và cải thiện logic.

---

## 🚀 Tính năng

* 🧠 Hệ thống câu hỏi trắc nghiệm
* 📊 Tính điểm
* 🔄 Chơi lại
* 🧩 Phát triển theo version
* 🎯 Chọn độ khó (từ v3)

---

## 🌿 Cấu trúc project (theo branch)

| Branch | Mô tả                      |
| ------ | -------------------------- |
| `v1`   | Version cơ bản             |
| `v2`   | 1 level cố định            |
| `v3`   | Chọn level từ dễ → cực khó |

---

## ⚙️ Yêu cầu

* Python 3.x

---

## 🛠️ Cài đặt & chạy theo từng version

### 🔹 Clone repository

```bash
git clone https://github.com/kin1826/pypr-VIC-quiz-game.git
cd pypr-VIC-quiz-game
```

---

### 🔹 Chạy version v1

```bash
git checkout v1
python main.py
```

---

### 🔹 Chạy version v2 (1 level cố định)

```bash
git checkout v2
python main.py
```

---

### 🔹 Chạy version v3 (chọn level)

```bash
git checkout v3
python main.py
```

---

## ⚡ Clone nhanh từng version (không cần tải toàn bộ lịch sử)

Nếu bạn chỉ muốn tải **một version cụ thể**, dùng:

### v1

```bash
git clone -b v1 --single-branch https://github.com/kin1826/pypr-VIC-quiz-game.git
```

### v2

```bash
git clone -b v2 --single-branch https://github.com/kin1826/pypr-VIC-quiz-game.git
```

### v3

```bash
git clone -b v3 --single-branch https://github.com/kin1826/pypr-VIC-quiz-game.git
```

👉 Cách này giống “clone mỗi version riêng” (nhẹ hơn, nhanh hơn).

---

## 🎮 Cách chơi

1. Chạy chương trình
2. (v3) chọn level
3. Trả lời câu hỏi
4. Xem điểm

---

## 📈 Hướng phát triển

* GUI (Tkinter / PyQt)
* Lưu câu hỏi (JSON / API)
* Timer
* Leaderboard

---

## 🤝 Đóng góp

1. Fork repo
2. Tạo branch
3. Commit
4. Pull Request

---

## 📄 License

MIT License

---

## 👨‍💻 Tác giả

**kin1826**
