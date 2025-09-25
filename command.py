from abc import ABC, abstractmethod

class Command(ABC):
    @abstractmethod
    def execute(self, args):
        pass

class ExitCommand(Command):
    def execute(self, args):
        print(f"Команда 'exit' вызвана с аргументами: {args}")
        return True  # Флаг для выхода из цикла REPL
    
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

class CommandInvoker:
    def __init__(self):
        self.commands = {
            'exit': ExitCommand(),
            'ls': LsCommand(),
            'cd': CdCommand()
        }
    
    def execute_command(self, command_name, args):
        if command_name in self.commands:
            return self.commands[command_name].execute(args)
        else:
            print(f"Ошибка: неизвестная команда '{command_name}'")
            return False
    
    def get_available_commands(self):
        return list(self.commands.keys())