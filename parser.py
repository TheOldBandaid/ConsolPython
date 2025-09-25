class CommandParser:
    @staticmethod
    def parse(input_string):
        if not input_string.strip():
            return None, []
        
        parts = input_string.strip().split()
        command = parts[0]
        args = parts[1:] if len(parts) > 1 else []
        
        return command, args