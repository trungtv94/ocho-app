# OchoApp

Ứng dụng desktop đa chức năng được xây dựng bằng **PyQt6**.

## Yêu cầu

- Python 3.10+
- ffmpeg (để merge video + audio)

## Cài đặt

```bash
pip install -r requirements.txt
```

## Chạy

```bash
cd OchoApp
python main.py
```

## Cấu trúc

```
OchoApp/
├── main.py                          # Entry point
├── app/
│   ├── constants.py                 # App constants
│   ├── main_window.py               # MainWindow + QTabWidget
│   ├── styles/theme.qss             # Dark theme
│   └── tabs/
│       └── ytb_downloader/          # YouTube Downloader tab
│           ├── tab_widget.py        # UI
│           ├── worker.py            # QThread workers
│           └── utils.py             # Helpers
```

## Thêm tab mới

1. Tạo folder `app/tabs/<feature_name>/`
2. Tạo `tab_widget.py` với class kế thừa `QWidget`
3. Đăng ký trong `app/main_window.py`:
   ```python
   self._tabs.addTab(NewTab(), "🔧 Tab Name")
   ```
# ocho-app
