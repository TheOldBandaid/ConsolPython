from command import CommandInvoker
from parser import CommandParser
from config import Config
import os

class REPL:
    def __init__(self):
        self.config = Config()
        self.parser = CommandParser()
        self.invoker = CommandInvoker(self.config)
        self.running = True
    
    def load_vfs(self):
        """Загрузка VFS из файла - теперь всегда успешна, так как файл проверен"""
        if not self.config.vfs_path:
            print("VFS путь не указан")
            return False
            
        try:
            print(f"VFS загружен из {self.config.vfs_path}")      
            with open(self.config.vfs_path, 'r', encoding='utf-8') as f:
                vfs_content = f.read()
                print(f"Прочитано {len(vfs_content)} байт из VFS файла")
            return True
        except Exception as e:
            print(f"Ошибка загрузки VFS: {e}")
            return False
    
    def run_script(self, script_path):
        try:
            with open(script_path, 'r', encoding='utf-8') as file:
                lines = file.readlines()
            
            print(f"Выполнение скрипта: {script_path}")
            print("-" * 40)
            
            for line_num, line in enumerate(lines, 1):
                line = line.strip()
                
                if not line or line.startswith('#'):
                    continue
                
                prompt = self.config.get_prompt()
                print(f"{prompt}{line}")
                
                command, args = self.parser.parse(line)
                
                if command is None:
                    continue
                
                should_exit = self.invoker.execute_command(command, args)
                
                if should_exit:
                    print("Завершение работы по команде exit в скрипте")
                    return True
                    
            print("-" * 40)
            print("Скрипт выполнен успешно")
            return False
            
        except Exception as e:
            print(f"Ошибка выполнения скрипта: {e}")
            return False
    
    def run(self):
        if not self.config.parse_arguments():
            print("Не удалось инициализировать конфигурацию")
            return
        
        if self.config.vfs_path:
            self.load_vfs()
        
        print("Эмулятор командной строки UNIX-подобной ОС")
        print("Доступные команды:", ", ".join(self.invoker.get_available_commands()))
        print("-" * 50)
        
        if self.config.script_path:
            if self.run_script(self.config.script_path):
                return
        
        while self.running:
            try:
                prompt = self.config.get_prompt()
                user_input = input(prompt)
                
                command, args = self.parser.parse(user_input)
                
                if command is None:
                    continue
                
                should_exit = self.invoker.execute_command(command, args)
                
                if should_exit:
                    self.running = False
                    print("Завершение работы эмулятора")
                    
            except KeyboardInterrupt:
                print("\nЗавершение работы эмулятора (Ctrl+C)")
                self.running = False
            except EOFError:
                print("\nЗавершение работы эмулятора (Ctrl+D)")
                self.running = False
            except Exception as e:
                print(f"Ошибка: {e}")