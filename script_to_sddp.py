import psr.factory 
import os
from pathlib import Path


class ScriptInterpreter:
    def __init__(self,study):
        """
        Inicializa o interpretador com o objeto study da API
        
        Args:
            study: Objeto da API que contém os métodos create(), save(), etc.
        """
        self.study = study
        self.study_path = None
        self.current_object = None
        self.current_prop = None
        self.current_operation = None
        self.objects_registry = {}  # Name : objtype
        
    def parse_and_execute(self, script):
        """
        Processa o script completo linha por linha
        
        Args:
            script: String contendo o script completo
        """
        lines = script.strip().split('\n')
        print(lines)
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):  # Ignora linhas vazias e comentários
                continue
            print(f"Executing line {line}")
            self._execute_line(line)
    
    def _execute_line(self, line):
        """Executa uma linha individual do script"""
        parts = line.split(None, 1)  # Divide no primeiro espaço
        if not parts:
            return
        
        command = parts[0].upper()
        args = parts[1] if len(parts) > 1 else ""
        
        if command == "LOAD_STUDY":
            self._load_study(args)
        elif command == "CREATE":
            self._create_object(args)
        elif command == "FIND_BY_NAME":
            self._find_by_name(args)
        elif command == "FIND_BY_CODE":
            self._find_by_code(args)
        elif command == "NAME":
            self._set_name(args)
        elif command == "CODE":
            self._set_code(args)
        elif command == "ID":
            self._set_id(args)
        elif command == "SET":
            self._set_property(args)
        elif command == "GET":
            self._get_property(args)
        elif command == "REF":
            self._set_reference(args)
        elif command == "ADD":
            self._add_object(args)
        elif command == "REMOVE":
            self._remove_object(args)
        elif command == "SAVE_STUDY":
            self._save_study()
        else:
            print(f"Comando desconhecido: {command}")
    
    def _load_study(self,path_str):
        """Executa CREATE_STUDY"""
        path  = Path(path_str) 
        self.study=psr.factory.load_study(path)
        self.study_path = path
        print("Loading Study...")
       
    
    def _create_object(self, object_type):
        """
        Executa CREATE <ObjectType>
        Exemplo: CREATE System -> study.create("System")
        """
        self.current_object = self.study.create(str(object_type))
        print(f"Objeto criado: {object_type}")
        self.current_operation = "Create"

    def _find_by_name(self, args):
        """
        Executa FIND_BY_NAME <ObjectType> <NAME> 
        Exemplo FIND_BY_NAME System Sistema1 -> study.find_by_name("System", "Sistema1")[0]
        """
        parts = args.split()
        if len(parts) != 2:
            print(f"Erro: Formato inválido para FIND_BY_NAME: {args}")
            return
        
        objtype = parts[0].strip()
        name = parts[1].strip()

        self.current_object = self.study.find_by_name(objtype,name)[0]
        self.current_operation = "Edit"
    
    def _find_by_code(self, args):
        """
        Executa FIND_BY_CODE <ObjectType> <CODE> 
        Exemplo FIND_BY_CODE System Sistema1 -> study.find_by_code("System", 1)[0]
        """
        parts = args.split()
        if len(parts) != 2:
            print(f"Erro: Formato inválido para FIND_BY_NAME: {args}")
            return
        
        objtype = parts[0].strip()
        code = parts[1].strip()
        
        self.current_object = self.study.find_by_code(objtype,int(code))[0]
        self.current_operation = "Edit"

    def _set_name(self,name):
        """
        Add name to the object if required 
        """
        try:
            self.current_object.name = str(name)
        except:
            pass

    def _set_code(self,code):
        """
        Add code to the object if required 
        """
        try:
            self.current_object.code = int(code)
        except: 
            pass

    def _set_id(self,id):
        """
        Add id to the object if required 
        """
        try:
            self.current_object.id = str(id)
        except:
            pass

    def _set_property(self, args):
        """
        Executa SET property : value
        Exemplo: SET name : System1 -> current_object.set("name", "System1")
        """
        if not self.current_object:
            print("Erro: Nenhum objeto atual para SET")
            return
        
        # Parse "property  value"
        parts = args.split(3)
        
        if len(parts) == 2:         
            prop_name = parts[0].strip()
            prop_value = parts[1].strip()
        
            self.current_object.set(prop_name, prop_value)
            print(f"  SET {prop_name} = {prop_value}")

        if len(parts) == 3: 
            prop_name = parts[0].strip()
            prop_value = parts[1].strip()
            prop_date = parts[2].strip()
        
            self.current_object.set_at(prop_name, prop_date, prop_value)
            print(f"  SET {prop_name} = {prop_value} at {prop_value}")
        
        else: 
            print(f"Erro: Formato inválido para SET: {args}")
            return 

         
    def _get_property(self,args):
        """
        Executa GET property : value
        Exemplo: GET name : System1 -> current_object.Get("name", "System1")
        """
        if not self.current_object:
            print("Erro: Nenhum objeto atual para SET")
            return
        
        # Parse "property  value"
        parts = args.split(3)
        
        if len(parts) == 2:         
            prop_name = parts[0].strip()
            prop_value = parts[1].strip()
        
            prop = self.current_object.get(prop_name, prop_value)
            print(f"  GET {prop_name} = {prop_value}")

        if len(parts) == 3: 
            prop_name = parts[0].strip()
            prop_value = parts[1].strip()
            prop_date = parts[2].strip()
        
            prop = self.current_object.get_at(prop_name, prop_date, prop_value)
            print(f"  GET {prop_name} = {prop_value} at {prop_value}")
        
        else: 
            print(f"Erro: Formato inválido para GET: {args}")
            return 

        self.actual_prop = prop 


    def _set_reference(self, args):
        """
        Executa REF RefProperty : ReferencedObjectName
        Exemplo: REF RefSystem : System1 -> current_object.set("RefSystem", system1_object)
        """
        if not self.current_object:
            print("Erro: Nenhum objeto atual para REF")
            return
        
        # Parse "RefProperty : ObjectName"
        parts = args.split(':', 1)
        if len(parts) != 2:
            print(f"Erro: Formato inválido para REF: {args}")
            return
        
        ref_name = parts[0].strip()
        target_name = parts[1].strip()
        
        # Busca o objeto referenciado no registro
        referenced_object = self.study.find_by_name(self.objects_registry[target_name],target_name)[0]
        print(referenced_object)
        try: 
            self.current_object.set(ref_name, referenced_object)
            print(f"  REF {ref_name} -> {target_name}")
        except: 
            ref_list = self.current_object.get(ref_name)
            if ref_list:
                ref_list.append(referenced_object)
            else: 
                ref_list = [referenced_object]
            self.current_object.set(ref_name, ref_list)

        else:
            print(f"Erro: Objeto '{target_name}' não encontrado no registro")
    
    def _add_object(self, object_type):
        """
        Executa ADD <ObjectType>
        Finaliza a edição do objeto atual
        """
        if not self.current_object:
            print("Erro: Nenhum objeto atual para ADD")
            return
        
        if self.current_operation=="Create":
            self.study.add(self.current_object)
            print(f"Objeto {object_type} adicionado ao estudo")
            self.objects_registry[self.current_object.name]=(object_type, "add") 

        elif self.current_operation=="Edit":
            self.objects_registry[self.current_object.name]=(object_type, "edit") 

        self.current_object = None  # Limpa o objeto atual
    
    def _remove_object(self, object_type):
        """
        Executa REMOVE <ObjectType>
        Finaliza a edição do objeto atual
        """
        if not self.current_object:
            print("Erro: Nenhum objeto atual para ADD")
            return
        
        self.study.add(self.current_object)
        print(f"Objeto {object_type} adicionado ao estudo")

        self.objects_registry[self.current_object.name]=(object_type, "remove") 

        self.current_object = None  # Limpa o objeto atual

    def _save_study(self):
        """Executa SAVE_STUDY"""
        path = "CaseExample"
        os.makedirs(path, exist_ok=path)
        self.study.save(path)
        print(self.objects_registry)
        print("Estudo salvo com sucesso!")



# Exemplo de uso
if __name__ == "__main__":
    
    with open('script.txt', 'r', encoding='utf-8') as script_txt:
        script = script_txt.read()

    study = None

    print(script)
    
    # Execute o script
    interpreter = ScriptInterpreter(study)
    interpreter.parse_and_execute(script)