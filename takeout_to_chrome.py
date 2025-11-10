#!/usr/bin/env python3
"""
Google Takeout Importer - Import tất cả dữ liệu từ Google Takeout
Hỗ trợ: Chrome Bookmarks, Keep Notes, Contacts, Tasks, Calendar, Mail
"""

import json
import shutil
import os
import csv
import sqlite3
from pathlib import Path
from datetime import datetime
import subprocess
from html.parser import HTMLParser


class BookmarkParser(HTMLParser):
    """Parser cho Chrome Bookmarks HTML"""
    def __init__(self):
        super().__init__()
        self.bookmarks = []
        self.current_folder = []
        self.current_item = {}
        
    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if tag == 'h3':
            self.current_item['type'] = 'folder'
        elif tag == 'a':
            self.current_item = {
                'type': 'bookmark',
                'href': attrs_dict.get('href', ''),
                'add_date': attrs_dict.get('add_date', ''),
                'folder_path': ' > '.join(self.current_folder) if self.current_folder else 'Root'
            }
    
    def handle_endtag(self, tag):
        if tag == 'dl' and self.current_folder:
            self.current_folder.pop()
    
    def handle_data(self, data):
        data = data.strip()
        if data and self.current_item:
            if self.current_item.get('type') == 'folder':
                self.current_folder.append(data)
                self.current_item = {}
            elif self.current_item.get('type') == 'bookmark':
                self.current_item['title'] = data
                self.bookmarks.append(self.current_item.copy())
                self.current_item = {}


class TakeoutImporter:
    """Import tất cả dữ liệu từ Google Takeout"""
    
    def __init__(self, chrome_user_data_path, profile_name, takeout_path, output_path=None):
        self.chrome_user_data = Path(chrome_user_data_path)
        self.profile_name = profile_name
        self.takeout_path = Path(takeout_path)
        self.output_path = Path(output_path) if output_path else Path.cwd() / "imported_data"
        self.output_path.mkdir(exist_ok=True)
        self.profiles = {}
        
        self.stats = {
            'bookmarks': 0,
            'notes': 0,
            'contacts': 0,
            'tasks': 0,
            'calendar': 0,
            'mail': 0
        }
    
    def get_profiles(self):
        """Lấy danh sách profiles"""
        local_state = self.chrome_user_data / 'Local State'
        if not local_state.exists():
            raise Exception("Không tìm thấy Chrome. Kiểm tra đường dẫn Chrome User Data.")
        
        with open(local_state, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        info_cache = data.get('profile', {}).get('info_cache', {})
        for profile_id, info in info_cache.items():
            self.profiles[profile_id] = {
                'name': info.get('name', ''),
                'email': info.get('user_name', ''),
                'path': self.chrome_user_data / profile_id
            }
        return self.profiles
    
    def find_profile(self):
        """Tìm profile theo tên"""
        self.get_profiles()
        for pid, info in self.profiles.items():
            if self.profile_name.lower() in info['name'].lower():
                return pid, info
        return None, None
    
    def parse_takeout_bookmarks(self):
        """Parse bookmarks từ Takeout"""
        # Thử nhiều tên file có thể
        possible_files = [
            self.takeout_path / "Chrome" / "Dấu trang.html",
            self.takeout_path / "Chrome" / "Bookmarks.html",
            self.takeout_path / "Chrome" / "bookmarks.html",
        ]
        
        bookmark_file = None
        for file in possible_files:
            if file.exists():
                bookmark_file = file
                break
        
        if not bookmark_file:
            # Liệt kê các file trong Chrome folder
            chrome_folder = self.takeout_path / "Chrome"
            if chrome_folder.exists():
                files = list(chrome_folder.glob("*.html"))
                if files:
                    raise Exception(
                        f"Không tìm thấy file bookmarks chuẩn.\n"
                        f"Tìm thấy: {', '.join(f.name for f in files)}\n"
                        f"Vui lòng đổi tên file thành 'Dấu trang.html' hoặc 'Bookmarks.html'"
                    )
                else:
                    raise Exception(
                        f"Thư mục Chrome trống!\n"
                        f"Vui lòng kiểm tra:\n"
                        f"1. Đã chọn 'Chrome' khi export Google Takeout?\n"
                        f"2. Đã giải nén đầy đủ file Takeout?\n"
                        f"3. Đường dẫn đúng: {chrome_folder}"
                    )
            else:
                raise Exception(
                    f"Không tìm thấy thư mục Chrome trong Takeout!\n"
                    f"Đường dẫn: {self.takeout_path}"
                )
        
        with open(bookmark_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        parser = BookmarkParser()
        parser.feed(content)
        return parser.bookmarks
    
    def convert_to_chrome_format(self, bookmarks):
        """Convert sang Chrome JSON format"""
        chrome_bookmarks = {
            "checksum": "",
            "roots": {
                "bookmark_bar": {
                    "children": [],
                    "date_added": str(int(datetime.now().timestamp() * 1000000)),
                    "date_modified": str(int(datetime.now().timestamp() * 1000000)),
                    "id": "1",
                    "name": "Bookmark Bar",
                    "type": "folder"
                },
                "other": {
                    "children": [],
                    "date_added": str(int(datetime.now().timestamp() * 1000000)),
                    "date_modified": str(int(datetime.now().timestamp() * 1000000)),
                    "id": "2",
                    "name": "Other Bookmarks",
                    "type": "folder"
                },
                "synced": {
                    "children": [],
                    "date_added": str(int(datetime.now().timestamp() * 1000000)),
                    "date_modified": str(int(datetime.now().timestamp() * 1000000)),
                    "id": "3",
                    "name": "Mobile Bookmarks",
                    "type": "folder"
                }
            },
            "version": 1
        }
        
        # Group by folder
        folders = {}
        for bm in bookmarks:
            folder_path = bm.get('folder_path', 'Root')
            if folder_path not in folders:
                folders[folder_path] = []
            folders[folder_path].append(bm)
        
        bookmark_id = 4
        folder_map = {}
        
        for folder_path, items in sorted(folders.items()):
            parts = folder_path.split(' > ')
            
            if parts[0] == 'Bookmark Bar':
                root = chrome_bookmarks['roots']['bookmark_bar']
                parts = parts[1:]
            else:
                root = chrome_bookmarks['roots']['other']
                if parts[0] == 'Other Bookmarks':
                    parts = parts[1:]
            
            current = root
            for part in parts:
                folder_key = f"{current['id']}_{part}"
                if folder_key not in folder_map:
                    new_folder = {
                        "children": [],
                        "date_added": str(int(datetime.now().timestamp() * 1000000)),
                        "date_modified": str(int(datetime.now().timestamp() * 1000000)),
                        "id": str(bookmark_id),
                        "name": part,
                        "type": "folder"
                    }
                    bookmark_id += 1
                    current['children'].append(new_folder)
                    folder_map[folder_key] = new_folder
                    current = new_folder
                else:
                    current = folder_map[folder_key]
            
            for item in items:
                bookmark_node = {
                    "date_added": item.get('add_date', str(int(datetime.now().timestamp()))),
                    "id": str(bookmark_id),
                    "name": item.get('title', 'Untitled'),
                    "type": "url",
                    "url": item.get('href', '')
                }
                bookmark_id += 1
                current['children'].append(bookmark_node)
        
        return chrome_bookmarks
    
    def import_bookmarks(self, close_chrome=True):
        """Import bookmarks vào Chrome profile"""
        # Tìm profile
        profile_id, profile_info = self.find_profile()
        if not profile_id:
            raise Exception(f"Không tìm thấy profile: '{self.profile_name}'")
        
        profile_path = profile_info['path']
        
        # Backup
        bookmarks_file = profile_path / 'Bookmarks'
        if bookmarks_file.exists():
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = profile_path / f'Bookmarks.backup.{timestamp}'
            shutil.copy2(bookmarks_file, backup_file)
        
        # Đóng Chrome nếu cần
        if close_chrome:
            try:
                subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], 
                             capture_output=True, check=False)
            except:
                pass
        
        # Parse và convert
        bookmarks = self.parse_takeout_bookmarks()
        chrome_format = self.convert_to_chrome_format(bookmarks)
        
        # Ghi file
        with open(bookmarks_file, 'w', encoding='utf-8') as f:
            json.dump(chrome_format, f, ensure_ascii=False, indent=3)
        
        return len(bookmarks), profile_info
    
    def import_keep_notes(self):
        """Import Google Keep notes"""
        keep_path = self.takeout_path / "Keep"
        if not keep_path.exists():
            return 0
        
        notes = []
        json_files = list(keep_path.glob("*.json"))
        
        for json_file in json_files:
            if json_file.name == 'Keep.json':
                continue
            
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    note_data = json.load(f)
                    notes.append(note_data)
            except:
                continue
        
        if notes:
            # Export JSON
            output_file = self.output_path / "keep_notes.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(notes, f, ensure_ascii=False, indent=2)
            
            # Export Markdown
            md_dir = self.output_path / "keep_notes_markdown"
            md_dir.mkdir(exist_ok=True)
            
            for note in notes:
                title = note.get('title', 'Untitled')
                safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()[:50]
                
                content = note.get('textContent', '')
                timestamp = note.get('userEditedTimestampUsec', 0)
                
                md_file = md_dir / f"{safe_title}_{timestamp}.md"
                with open(md_file, 'w', encoding='utf-8') as f:
                    f.write(f"# {title}\n\n")
                    f.write(content)
            
            self.stats['notes'] = len(notes)
        
        return len(notes)
    
    def import_contacts(self):
        """Import Google Contacts"""
        contacts_path = self.takeout_path / "Danh bạ"
        if not contacts_path.exists():
            contacts_path = self.takeout_path / "Contacts"
        
        if not contacts_path.exists():
            return 0
        
        all_vcf_files = list(contacts_path.rglob("*.vcf"))
        if not all_vcf_files:
            return 0
        
        contacts = []
        for vcf_file in all_vcf_files:
            try:
                with open(vcf_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # Simple VCF parsing
                    lines = content.split('\n')
                    contact = {}
                    
                    for line in lines:
                        if line.startswith('FN:'):
                            contact['name'] = line[3:].strip()
                        elif line.startswith('TEL'):
                            if 'phones' not in contact:
                                contact['phones'] = []
                            contact['phones'].append(line.split(':')[-1].strip())
                        elif line.startswith('EMAIL'):
                            if 'emails' not in contact:
                                contact['emails'] = []
                            contact['emails'].append(line.split(':')[-1].strip())
                    
                    if contact:
                        contacts.append(contact)
            except:
                continue
        
        if contacts:
            # Export JSON
            output_file = self.output_path / "contacts.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(contacts, f, ensure_ascii=False, indent=2)
            
            # Export CSV
            csv_file = self.output_path / "contacts.csv"
            with open(csv_file, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=['name', 'phones', 'emails'])
                writer.writeheader()
                for contact in contacts:
                    writer.writerow({
                        'name': contact.get('name', ''),
                        'phones': '; '.join(contact.get('phones', [])),
                        'emails': '; '.join(contact.get('emails', []))
                    })
            
            self.stats['contacts'] = len(contacts)
        
        return len(contacts)
    
    def import_tasks(self):
        """Import Google Tasks"""
        tasks_file = self.takeout_path / "Tasks" / "Tasks.json"
        if not tasks_file.exists():
            return 0
        
        try:
            with open(tasks_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            all_tasks = []
            for task_list in data.get('items', []):
                tasks = task_list.get('tasks', [])
                all_tasks.extend(tasks)
            
            if all_tasks:
                # Export JSON
                output_file = self.output_path / "tasks.json"
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(all_tasks, f, ensure_ascii=False, indent=2)
                
                # Export CSV
                csv_file = self.output_path / "tasks.csv"
                with open(csv_file, 'w', encoding='utf-8', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=['title', 'status', 'due', 'notes'])
                    writer.writeheader()
                    for task in all_tasks:
                        writer.writerow({
                            'title': task.get('title', ''),
                            'status': task.get('status', ''),
                            'due': task.get('due', ''),
                            'notes': task.get('notes', '')
                        })
                
                self.stats['tasks'] = len(all_tasks)
                return len(all_tasks)
        except:
            pass
        
        return 0
    
    def import_calendar(self):
        """Import Calendar events"""
        calendar_path = self.takeout_path / "Lịch"
        if not calendar_path.exists():
            calendar_path = self.takeout_path / "Calendar"
        
        if not calendar_path.exists():
            return 0
        
        ics_files = list(calendar_path.rglob("*.ics"))
        if not ics_files:
            return 0
        
        # Copy ICS files
        ics_dir = self.output_path / "calendar_ics"
        ics_dir.mkdir(exist_ok=True)
        
        count = 0
        for ics_file in ics_files:
            shutil.copy2(ics_file, ics_dir / ics_file.name)
            count += 1
        
        self.stats['calendar'] = count
        return count
    
    def import_mail(self):
        """Import Mail (MBOX format)"""
        mail_path = self.takeout_path / "Mail"
        if not mail_path.exists():
            return 0
        
        mbox_files = list(mail_path.rglob("*.mbox"))
        if not mbox_files:
            return 0
        
        # Copy MBOX files
        mbox_dir = self.output_path / "mail_mbox"
        mbox_dir.mkdir(exist_ok=True)
        
        count = 0
        for mbox_file in mbox_files:
            shutil.copy2(mbox_file, mbox_dir / mbox_file.name)
            count += 1
        
        self.stats['mail'] = count
        return count
    
    def import_all(self):
        """Import tất cả dữ liệu"""
        results = {
            'bookmarks': 0,
            'notes': 0,
            'contacts': 0,
            'tasks': 0,
            'calendar': 0,
            'mail': 0,
            'profile_info': None
        }
        
        # Import bookmarks vào Chrome
        try:
            count, profile_info = self.import_bookmarks()
            results['bookmarks'] = count
            results['profile_info'] = profile_info
        except Exception as e:
            results['bookmarks_error'] = str(e)
        
        # Import các dữ liệu khác
        results['notes'] = self.import_keep_notes()
        results['contacts'] = self.import_contacts()
        results['tasks'] = self.import_tasks()
        results['calendar'] = self.import_calendar()
        results['mail'] = self.import_mail()
        
        return results


def main():
    """CLI version"""
    import sys
    
    if len(sys.argv) < 4:
        print("Usage: python takeout_to_chrome.py <chrome_path> <profile_name> <takeout_path>")
        print("Example: python takeout_to_chrome.py")
        print('  "C:\\Users\\Admin\\AppData\\Local\\Google\\Chrome\\User Data"')
        print('  "1. anh"')
        print('  "C:\\Downloads\\Takeout"')
        sys.exit(1)
    
    chrome_path = sys.argv[1]
    profile_name = sys.argv[2]
    takeout_path = sys.argv[3]
    
    try:
        importer = ChromeImporter(chrome_path, profile_name, takeout_path)
        count, profile_info = importer.import_bookmarks()
        
        print(f"✅ Đã import {count} bookmarks vào profile '{profile_info['name']}'")
        print(f"   Email: {profile_info['email']}")
        print("\n📋 Bước tiếp theo:")
        print("1. Mở Chrome")
        print("2. Chuyển sang profile đã import")
        print("3. Bật đồng bộ (Settings → Sync)")
        
    except Exception as e:
        print(f"❌ Lỗi: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
