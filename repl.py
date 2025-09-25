from command import CommandInvoker
from parser import CommandParser
from config import Config

class REPL:
    def __init__(self):
        self.config = Config()
        self.parser = CommandParser()
        self.invoker = CommandInvoker()
        self.running = True
    
    def run(self):
        print("Эмулятор командной строки UNIX-подобной ОС")
        print("Введите 'exit' для выхода")
        print("Доступные команды:", ", ".join(self.invoker.get_available_commands()))
        print("-" * 50)
        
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