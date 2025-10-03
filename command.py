from abc import ABC, abstractmethod
import os

class Command(ABC):
    @abstractmethod
    def execute(self, args, vfs=None):
        pass

class ExitCommand(Command):
    def execute(self, args, vfs=None):
        print(f"Команда 'exit' вызвана с аргументами: {args}")
        return True 
    
    def __str__(self):
        return "exit - завершение работы эмулятора"

class LsCommand(Command):
    def execute(self, args, vfs=None):
        try:
            if vfs:
                path = args[0] if args else None
                result = vfs.list_directory(path)
                print(result)
            else:
                print(f"Команда 'ls' вызвана с аргументами: {args}")
            return False
        except Exception as e:
            print(f"Ошибка выполнения ls: {e}")
            return False
    
    def __str__(self):
        return "ls [путь] - список файлов и директорий"

class CdCommand(Command):
    def execute(self, args, vfs=None):
        try:
            if vfs:
                path = args[0] if args else "/"
                success = vfs.change_directory(path)
                if not success:
                    print(f"Не удалось перейти в директорию: {path}")
            else:
                print(f"Команда 'cd' вызвана с аргументами: {args}")
            return False
        except Exception as e:
            print(f"Ошибка выполнения cd: {e}")
            return False
    
    def __str__(self):
        return "cd [путь] - смена текущей директории"

class CatCommand(Command):
    def execute(self, args, vfs=None):
        try:
            if vfs and args:
                content = vfs.get_file_content(args[0])
                if content is not None:
                    print(content)
                else:
                    print(f"Файл '{args[0]}' не найден или не является файлом")
            else:
                print("Использование: cat <file>")
            return False
        except Exception as e:
            print(f"Ошибка выполнения cat: {e}")
            return False
    
    def __str__(self):
        return "cat <файл> - вывод содержимого файла"

class PwdCommand(Command):
    def execute(self, args, vfs=None):
        try:
            if vfs:
                print(vfs.get_current_path())
            else:
                print("/")
            return False
        except Exception as e:
            print(f"Ошибка выполнения pwd: {e}")
            return False
    
    def __str__(self):
        return "pwd - вывод текущей директории"

class TreeCommand(Command):
    def execute(self, args, vfs=None):
        try:
            if vfs:
                path = args[0] if args else None
                result = vfs.tree(path)
                print(result)
            else:
                print("Дерево файловой системы недоступно")
            return False
        except Exception as e:
            print(f"Ошибка выполнения tree: {e}")
            return False
    
    def __str__(self):
        return "tree [путь] - вывод дерева каталогов"

class UniqCommand(Command):
    def execute(self, args, vfs=None):
        try:
            if vfs and args:
                content = vfs.get_file_content(args[0])
                if content is not None:
                    lines = content.split('\n')
                    unique_lines = []
                    last_line = None
                    for line in lines:
                        if line != last_line:
                            unique_lines.append(line)
                            last_line = line
                    print('\n'.join(unique_lines))
                else:
                    print(f"Файл '{args[0]}' не найден")
            else:
                print("Использование: uniq <file>")
            return False
        except Exception as e:
            print(f"Ошибка выполнения uniq: {e}")
            return False
    
    def __str__(self):
        return "uniq <файл> - удаление повторяющихся строк"

class VfsInfoCommand(Command):
    def __init__(self, config):
        self.config = config
    
    def execute(self, args, vfs=None):
        try:
            if not self.config.vfs:
                print("VFS не загружена")
            else:
                size = 0
                if self.config.vfs_path and os.path.exists(self.config.vfs_path):
                    size = os.path.getsize(self.config.vfs_path)
                print(f"VFS информация:")
                print(f"  Имя: {self.config.vfs.name}")
                print(f"  Путь: {self.config.vfs_path or 'по умолчанию'}")
                print(f"  Размер файла: {size} байт")
                print(f"  Текущая директория: {self.config.vfs.get_current_path()}")
            return False
        except Exception as e:
            print(f"Ошибка выполнения vfs-info: {e}")
            return False
    
    def __str__(self):
        return "vfs-info - информация о виртуальной файловой системе"

class RmCommand(Command):
    def execute(self, args, vfs=None):
        try:
            if vfs and args:
                path = args[0]
                success = vfs.remove_node(path)
                if not success:
                    print(f"Не удалось удалить: {path}")
            else:
                print("Использование: rm <путь>")
            return False
        except Exception as e:
            print(f"Ошибка выполнения rm: {e}")
            return False
    
    def __str__(self):
        return "rm <путь> - удаление файла или директории"

class MvCommand(Command):
    def execute(self, args, vfs=None):
        try:
            if vfs and len(args) == 2:
                source = args[0]
                destination = args[1]
                success = vfs.move_node(source, destination)
                if not success:
                    print(f"Не удалось переместить {source} в {destination}")
            else:
                print("Использование: mv <источник> <назначение>")
            return False
        except Exception as e:
            print(f"Ошибка выполнения mv: {e}")
            return False
    
    def __str__(self):
        return "mv <источник> <назначение> - перемещение/переименование файла или директории"

class CommandInvoker:
    def __init__(self, config=None):
        self.commands = {
            'exit': ExitCommand(),
            'ls': LsCommand(),
            'cd': CdCommand(),
            'pwd': PwdCommand(),
            'cat': CatCommand(),
            'tree': TreeCommand(),
            'uniq': UniqCommand(),
            'rm': RmCommand(),
            'mv': MvCommand(),
        }
        if config:
            self.commands['vfs-info'] = VfsInfoCommand(config)
    
    def execute_command(self, command_name, args, vfs=None):
        try:
            if command_name in self.commands:
                return self.commands[command_name].execute(args, vfs)
            else:
                print(f"Ошибка: неизвестная команда '{command_name}'")
                return False
        except Exception as e:
            print(f"Ошибка выполнения команды: {e}")
            return False
    
    def get_available_commands(self):
        return list(self.commands.keys())
    
    def print_help(self):
        print("Доступные команды:")
        for cmd_name, cmd_obj in self.commands.items():
            print(f"  {cmd_name}: {cmd_obj}")