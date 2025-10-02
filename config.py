import argparse
import getpass
import socket
import os
import sys
from vfs import VFS

class Config:
    def __init__(self):
        self.vfs_path = None
        self.script_path = None
        self.vfs_name = "VFS"
        self.prompt_format = "{username}@{hostname}:{vfs_path}$ "
        self.vfs = VFS()
        
    def create_default_vfs(self):
        """Создает VFS по умолчанию в памяти"""
        print("Создание VFS по умолчанию в памяти")
        self.vfs.name = "DefaultVFS"
        return True
        
    def parse_arguments(self):
        parser = argparse.ArgumentParser(description='UNIX-like shell emulator')
        parser.add_argument('--vfs', type=str, help='Path to VFS physical location')
        parser.add_argument('--script', type=str, help='Path to startup script')
        
        args = parser.parse_args()
        
        print("=== Конфигурация эмулятора ===")
        print(f"VFS путь: {args.vfs}")
        print(f"Скрипт: {args.script}")
        
        if args.vfs:
            if not os.path.exists(args.vfs):
                print(f"Ошибка: VFS файл '{args.vfs}' не существует")
                print("Завершение работы программы")
                sys.exit(1)
            else:
                if not self.vfs.load_from_json(args.vfs):
                    print("Ошибка загрузки VFS")
                    sys.exit(1)
                self.vfs_name = self.vfs.name
        else:
            if not self.create_default_vfs():
                print("Ошибка создания VFS по умолчанию")
                sys.exit(1)
        

        if args.script:
            if not os.path.exists(args.script):
                print(f"Ошибка: скрипт '{args.script}' не существует")
                print("Завершение работы программы")
                sys.exit(1)
            else:
                print(f"Скрипт '{args.script}' найден")
                
        if args.vfs:
            print(f"VFS файл '{args.vfs}' найден")
        else:
            print("Использована VFS по умолчанию")
            
        print("=" * 30)
        
        self.vfs_path = args.vfs
        self.script_path = args.script
        return True
        
        
    def get_prompt(self):
        username = getpass.getuser()
        hostname = socket.gethostname() 
        vfs_path = self.vfs.get_current_path()
        return self.prompt_format.format(
            username=username, 
            hostname=hostname,
            vfs_path=vfs_path
        )
    
    def vfs_exists(self):
        return self.vfs is not None
    
    def get_vfs_info(self):
        if not self.vfs:
            return "VFS не загружена"
        return f"VFS: {self.vfs.name} (путь: {self.vfs_path or 'по умолчанию'})"