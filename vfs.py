import json
import base64
import os
from pathlib import Path

class VFSNode:
    def __init__(self, name, is_file=False, content=None, parent=None):
        self.name = name
        self.is_file = is_file
        self.content = content if content else b""
        self.parent = parent
        self.children = {}
    
    def add_child(self, node):
        if node.name in self.children:
            raise ValueError(f"Узел с именем '{node.name}' уже существует")
        node.parent = self
        self.children[node.name] = node
    
    def get_path(self):
        path_parts = []
        current = self
        while current and current.name:
            path_parts.append(current.name)
            current = current.parent
        return "/" + "/".join(reversed(path_parts)) if path_parts else "/"
    
    def find_node(self, path):
        if path == "/" or path == "":
            return self
        
        # Нормализация пути
        parts = [p for p in path.split("/") if p]
        current = self
        
        for part in parts:
            if part == "..":
                current = current.parent if current.parent else current
            elif part == ".":
                continue
            elif part in current.children:
                current = current.children[part]
            else:
                return None
        return current

class VFS:
    def __init__(self):
        self.root = VFSNode("", is_file=False)
        self.current_dir = self.root
        self.name = "VFS"
    
    def load_from_json(self, json_path):
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.name = data.get('name', 'VFS')
            self.root = VFSNode("", is_file=False)
            self.current_dir = self.root
            self._build_tree_from_json(data.get('structure', {}), self.root)
            print(f"VFS '{self.name}' успешно загружена из {json_path}")
            return True
            
        except Exception as e:
            print(f"Ошибка загрузки VFS: {e}")
            return False
    
    def _build_tree_from_json(self, structure, parent_node):
        for name, node_data in structure.items():
            if isinstance(node_data, dict) and node_data.get('type') == 'file':
                content_b64 = node_data.get('content', '')
                try:
                    content = base64.b64decode(content_b64) if content_b64 else b""
                except Exception as e:
                    print(f"Ошибка декодирования файла {name}: {e}")
                    content = b""
                new_node = VFSNode(name, is_file=True, content=content)
                parent_node.add_child(new_node)
            else:
                new_node = VFSNode(name, is_file=False)
                parent_node.add_child(new_node)
                if isinstance(node_data, dict):
                    self._build_tree_from_json(node_data, new_node)
    
    def get_current_path(self):
        return self.current_dir.get_path()
    
    def list_directory(self, path=None):
        try:
            target_dir = self.current_dir
            if path:
                target_dir = self.find_node(path)
                if not target_dir:
                    return f"Ошибка: директория '{path}' не найдена"
            
            if target_dir.is_file:
                return f"Ошибка: '{path}' является файлом"
            
            items = []
            for name, node in target_dir.children.items():
                if node.is_file:
                    items.append(f"{name} (файл, {len(node.content)} байт)")
                else:
                    items.append(f"{name}/ (директория)")
            
            return "\n".join(items) if items else "Директория пуста"
        except Exception as e:
            return f"Ошибка при выполнении ls: {e}"
    
    def change_directory(self, path):
        try:
            if not path:
                self.current_dir = self.root
                return True
            
            target_dir = self.find_node(path)
            if not target_dir:
                print(f"Ошибка: директория '{path}' не найдена")
                return False
            
            if target_dir.is_file:
                print(f"Ошибка: '{path}' является файлом")
                return False
            
            self.current_dir = target_dir
            return True
        except Exception as e:
            print(f"Ошибка при смене директории: {e}")
            return False
    
    def find_node(self, path):
        try:
            if path.startswith("/"):
                return self.root.find_node(path)
            else:
                return self.current_dir.find_node(path)
        except Exception as e:
            print(f"Ошибка поиска узла: {e}")
            return None
    
    def get_file_content(self, path):
        try:
            node = self.find_node(path)
            if node and node.is_file:
                try:
                    return node.content.decode('utf-8')
                except UnicodeDecodeError:
                    return f"Бинарный файл, размер: {len(node.content)} байт"
            return None
        except Exception as e:
            print(f"Ошибка чтения файла: {e}")
            return None
    
    def tree(self, path=None, level=0, prefix=""):
        try:
            target_dir = self.current_dir
            if path:
                target_dir = self.find_node(path)
                if not target_dir:
                    return f"Ошибка: директория '{path}' не найдена"
            
            if target_dir.is_file:
                return f"Ошибка: '{path}' является файлом"
            
            result = []
            if level == 0:
                result.append(f"{target_dir.get_path()}")
            
            children = sorted(target_dir.children.keys())
            for i, name in enumerate(children):
                node = target_dir.children[name]
                is_last = i == len(children) - 1
                
                current_prefix = "└── " if is_last else "├── "
                result.append(f"{prefix}{current_prefix}{name}")
                
                if not node.is_file:
                    new_prefix = prefix + ("    " if is_last else "│   ")
                    result.extend(self.tree(node.get_path(), level + 1, new_prefix))
            
            return "\n".join(result) if level == 0 else result
        except Exception as e:
            return f"Ошибка при выполнении tree: {e}"
    

    def remove_node(self, path):
        try:
            node = self.find_node(path)
            if not node:
                print(f"Ошибка: '{path}' не найден")
                return False
            
            if node == self.root:
                print("Ошибка: нельзя удалить корневую директорию")
                return False
            
            if node == self.current_dir:
                print("Ошибка: нельзя удалить текущую директорию")
                return False
            
            parent = node.parent
            if parent and node.name in parent.children:
                del parent.children[node.name]
                return True
            else:
                print(f"Ошибка: не удалось удалить '{path}'")
                return False
                
        except Exception as e:
            print(f"Ошибка при удалении: {e}")
            return False
    
    def move_node(self, source_path, destination_path):
        try:
            source_node = self.find_node(source_path)
            if not source_node:
                print(f"Ошибка: источник '{source_path}' не найден")
                return False
            
            if source_node == self.root:
                print("Ошибка: нельзя переместить корневую директорию")
                return False
            
            if destination_path.endswith('/'):
                destination_path = destination_path[:-1]
            
            dest_parts = destination_path.split('/')
            new_name = dest_parts[-1]
            dest_parent_path = '/'.join(dest_parts[:-1]) if len(dest_parts) > 1 else ""
            
            dest_parent = self.find_node(dest_parent_path) if dest_parent_path else self.current_dir
            if not dest_parent:
                print(f"Ошибка: целевая директория '{dest_parent_path}' не найдена")
                return False
            
            if dest_parent.is_file:
                print(f"Ошибка: '{dest_parent_path}' является файлом")
                return False
            
            if new_name in dest_parent.children:
                print(f"Ошибка: '{new_name}' уже существует в целевой директории")
                return False
            
            old_parent = source_node.parent
            if old_parent and source_node.name in old_parent.children:
                del old_parent.children[source_node.name]
            
            source_node.name = new_name
            dest_parent.add_child(source_node)
            
            return True
            
        except Exception as e:
            print(f"Ошибка при перемещении: {e}")
            return False