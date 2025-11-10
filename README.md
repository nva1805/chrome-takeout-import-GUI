# Takeout to Chrome - Full Importer

Import **TẤT CẢ** dữ liệu từ Google Takeout: Bookmarks, Notes, Contacts, Tasks, Calendar, Mail.

## Tính năng

- ✅ Import **Chrome Bookmarks** trực tiếp vào Chrome profile
- ✅ Export **Keep Notes** sang Markdown và JSON
- ✅ Export **Contacts** sang CSV và JSON
- ✅ Export **Tasks** sang CSV và JSON
- ✅ Copy **Calendar** (.ics) sang thư mục riêng
- ✅ Copy **Mail** (.mbox) sang thư mục riêng
- ✅ Tự động backup bookmarks cũ
- ✅ Giao diện đồ họa đơn giản

## Cách dùng

1. Tải **Google Takeout** (chọn tất cả dữ liệu cần thiết)
2. Giải nén vào thư mục `Takeout`
3. Chạy `run.bat`
4. Nhập tên profile Chrome
5. Click "Import Bookmarks"
6. Kiểm tra thư mục `imported_data` cho dữ liệu đã export

## Kết quả

### Import vào Chrome
- **Bookmarks** → Chrome profile (tự động sync với Google)

### Export ra file
- **Keep Notes** → `imported_data/keep_notes_markdown/` (Markdown files)
- **Contacts** → `imported_data/contacts.csv` + `contacts.json`
- **Tasks** → `imported_data/tasks.csv` + `tasks.json`
- **Calendar** → `imported_data/calendar_ics/*.ics`
- **Mail** → `imported_data/mail_mbox/*.mbox`

## Files

- `takeout_to_chrome.py` - Script chính (import tất cả)
- `gui.py` - Giao diện GUI
- `run.bat` - Khởi chạy nhanh

## Yêu cầu

- Python 3.6+
- Google Chrome
- Google Takeout data

## Bước tiếp theo sau khi import

1. **Bookmarks**: Bật đồng bộ Chrome để sync lên Google
2. **Notes**: Import Markdown files vào Notion/Obsidian hoặc upload lại Google Keep
3. **Contacts**: Import CSV vào Google Contacts (contacts.google.com)
4. **Tasks**: Import CSV vào Google Tasks
5. **Calendar**: Import .ics vào Google Calendar
6. **Mail**: Import .mbox vào Gmail (qua Thunderbird hoặc tool khác)
. Chrome Bookmarks
Import trực tiếp vào Chrome profile
Tự động backup
Sync với Google account
2. Google Keep Notes 📝
Export sang Markdown files (dễ đọc)
Export sang JSON (backup)
Mỗi note = 1 file riêng
3. Contacts 👥
Export sang CSV (import vào Google Contacts)
Export sang JSON (backup)
Bao gồm: tên, số điện thoại, email
4. Google Tasks ✅
Export sang CSV và JSON
Bao gồm: title, status, due date, notes
5. Calendar 📅
Copy tất cả .ics files
Import vào Google Calendar hoặc Outlook
6. Mail 📧
Copy tất cả .mbox files
Import vào Gmail qua Thunderbird