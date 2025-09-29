import argparse
import getpass
import socket
import os
import sys

class Config:
    def __init__(self):
        self.vfs_path = None
        self.script_path = None
        self.vfs_name = "VFS"
        self.prompt_format = "{username}@{hostname}:~$ "
        
    def parse_arguments(self):
        parser = argparse.ArgumentParser(description='UNIX-like shell emulator')
        parser.add_argument('--vfs', type=str, help='Path to VFS physical location')
        parser.add_argument('--script', type=str, help='Path to startup script')
        
        args = parser.parse_args()
        
        print("=== Конфигурация эмулятора ===")
        print(f"VFS путь: {args.vfs}")
        print(f"Скрипт: {args.script}")
        
        if args.vfs and not os.path.exists(args.vfs):
            print(f"Ошибка: VFS файл '{args.vfs}' не существует")
            print("Завершение работы программы")
            sys.exit(1) 
        
        if args.script and not os.path.exists(args.script):
            print(f"Ошибка: скрипт '{args.script}' не существует")
            print("Завершение работы программы")
            sys.exit(1)  
            
        if args.vfs:
            print(f"VFS файл '{args.vfs}' найден")
        if args.script:
            print(f"Скрипт '{args.script}' найден")
            
        print("=" * 30)
        
        self.vfs_path = args.vfs
        self.script_path = args.script
        return True
        
    def get_prompt(self):
        username = getpass.getuser()
        hostname = socket.gethostname()
        return self.prompt_format.format(username=username, hostname=hostname)
    
    def vfs_exists(self):
        if not self.vfs_path:
            return False
        return os.path.exists(self.vfs_path)
    
    def get_vfs_info(self):
        if not self.vfs_path:
            return "VFS не указан"
        
        if os.path.exists(self.vfs_path):
            size = os.path.getsize(self.vfs_path)
            return f"VFS: {self.vfs_path} ({size} байт)"
        else:
            return f"VFS: {self.vfs_path} (файл не существует)"