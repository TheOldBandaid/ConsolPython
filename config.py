class Config:
    def __init__(self):
        self.vfs_name = "VFS"
        self.prompt_format = "{username}@{hostname}:~$ "
        
    def get_prompt(self):
        import getpass
        import socket
        username = getpass.getuser()
        hostname = socket.gethostname()
        return self.prompt_format.format(username=username, hostname=hostname)