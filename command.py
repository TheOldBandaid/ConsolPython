from abc import ABC, abstractmethod
import os

class Command(ABC):
    @abstractmethod
    def execute(self, args):
        pass

class ExitCommand(Command):
    def execute(self, args):
        print(f"Команда 'exit' вызвана с аргументами: {args}")
        return True 
    
    def __str__(self):
        return "exit - завершение работы эмулятора"

class LsCommand(Command):
    def execute(self, args):
        print(f"Команда 'ls' вызвана с аргументами: {args}")
        return False
    
    def __str__(self):
        return "ls - список файлов и директорий"

class CdCommand(Command):
    def execute(self, args):
        print(f"Команда 'cd' вызвана с аргументами: {args}")
        return False
    
    def __str__(self):
        return "cd - смена текущей директории"

class VfsInfoCommand(Command):
    def __init__(self, config):
        self.config = config
    
    def execute(self, args):
        if not self.config.vfs_path:
            print("VFS путь не указан")
        else:
            size = os.path.getsize(self.config.vfs_path)
            print(f"VFS информация:")
            print(f"  Путь: {self.config.vfs_path}")
            print(f"  Размер: {size} байт")
            print(f"  Статус: ✓ загружен")
        return False

class CommandInvoker:
    def __init__(self, config=None):
        self.commands = {
            'exit': ExitCommand(),
            'ls': LsCommand(),
            'cd': CdCommand(),
        }
        if config:
            self.commands['vfs-info'] = VfsInfoCommand(config)
    
    def execute_command(self, command_name, args):
        if command_name in self.commands:
            return self.commands[command_name].execute(args)
        else:
            print(f"Ошибка: неизвестная команда '{command_name}'")
            return False
    
    def get_available_commands(self):
        return list(self.commands.keys())