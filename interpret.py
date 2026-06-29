#############################################################################################################################
#                                                                                                                           #
#                                                                                                                           #
#  Principy programovacich jayzku a OOP - IPP                                                                               #    
#  Projekt c. 2                                                                                                             #
#                                                                                                                           #
#  Autor: Oliver Golec, xgolec00@stud.fit.vutbr.cz                                                                          #
#  Datum: 12. 4. 2021                                                                                                       #
#  Nazov suboru: interpret.py                                                                                               #
#                                                                                                                           #
#  Popis: Interpret jazyka IPPcode21                                                                                        #
#                                                                                                                           #
#############################################################################################################################

import xml.etree.ElementTree as ET
import re
import argparse
import sys

# Kontrola argumentov
class arg_check:

    def __init__(self):


        try:
            parser = argparse.ArgumentParser(add_help=False)
            parser.add_argument('--source', type=str)
            parser.add_argument('--input', type=str)
            parser.add_argument('--help', action='store_true', default=argparse.SUPPRESS)

        except:
            sys.exit(10)

        try:
            args = parser.parse_args()
        except:
            sys.exit(10)

        if len(sys.argv) > 3 : sys.exit(10)
        if len(sys.argv) > 2:
            [sys.exit(10) for arg in sys.argv if arg == '--help']
        if not args.input and not args.source:
            if not args.help:
                sys.exit(10)
            self.print_help()
            sys.exit(0)

        # Ak jeden z input/source chyba, nahradi sa stdin
        try:
            self.input, self.source = args.input, args.source

            if self.input:
                sys.stdin = open(self.input, "r")

            if not self.input:
                self.input = sys.stdin
            if not self.source:
                self.source = sys.stdin

        except:
            sys.exit(10)

    def print_help(self):

        print("Skript nacita XML reprezentaciu programu, interpretuje a generuje vystup.\n")
        print("Spustenie je mozne s nasledujucimi argumentami:\n\t")
        print("--source=[file]\tCesta ku XML suboru\n\t")
        print("--input=[file]\tCesta k suboru s vstupmi\n\t")
        print("--help\tVypise napovedu ku skriptu\n\n")
        print("V pripade chybajuceho argumentu --source, alebo --input sa namiesto daneho suboru cita stdin")


## Parsovanie vstupneho xml suboru a kontrola jeho struktury
class XML_parser:
    
    def __init__(self, file_name):
        
        try:
            dom = ET.parse(file_name)
            root = dom.getroot()

        except:
            sys.exit(31)

        self.check_header(root)
        self.instructions = []

        for instruction in root:
            
            if instruction.tag != 'instruction': sys.exit(32)

            try:
                inst = []
                inst.append(instruction.attrib["opcode"])
                inst.append(instruction.attrib["order"])

                if list(instruction.attrib.keys())[0] != 'order': raise Exception
                if list(instruction.attrib.keys())[1] != 'opcode': raise Exception
                    

                arg1 = arg2 = arg3 = None
                for argument in instruction:
                    
                    if argument.tag != 'arg1' and argument.tag != 'arg2' and argument.tag != 'arg3': sys.exit(32)

                    if argument.tag == 'arg1':
                        arg1 = { 'type' : argument.attrib['type'], 'content' : argument.text}

                    elif argument.tag == 'arg2':
                        arg2 = { 'type' : argument.attrib['type'], 'content' : argument.text}

                    elif argument.tag == 'arg3':
                        arg3 = { 'type' : argument.attrib['type'], 'content' : argument.text}
                        
                    else:
                        raise Exception
                
                inst.append(arg1)
                inst.append(arg2)
                inst.append(arg3)

                for item in inst[2:]:
                    if item:    
                        flag = None
                        if item['type'] == 'bool': flag = self.check_bool(item)
                        elif item['type'] == 'string': flag = self.check_string(item)
                        elif item['type'] == 'var': flag = self.check_var(item)
                        elif item['type'] == 'int': flag = self.check_int(item)
                        elif item['type'] == 'nil': flag = self.check_nil(item)
                        elif item['type'] == 'label': flag = self.check_label(item)
                        elif item['type'] == 'type': flag = self.check_type(item)
                        if flag == False:
                            sys.exit(32)

                self.instructions.append(inst)

            except:
                sys.exit(32)
            
        self.sort_instructions()

            
    # Kontrola hlavicky
    def check_header(self,root):

        keys = list(root.attrib.keys())
        if keys[0] != 'language' or root.attrib['language'].upper() != "IPPCODE21":
            sys.exit(32)

    # Kontrola premennej
    def check_var(self, var) -> bool:
        
        if var['type'] != 'var' or not re.match(r"^(GF|LF|TF)@[-a-zA-Z_\$&%*!?][-0-9a-zA-Z_\\$&%*!?]*$", var['content']):
            return False

        return True

    # Kontrola typu string
    def check_string(self, string) -> bool:
        
        if string['content'] == None : 
            string['content'] = ''
            return True

        if string['type'] != 'string' or not re.match(r"^(([^\s\#\\]|\\[0-9]{3})*)$", string['content']):
                return False

        # Prevod escape sekvencii
        pattern = re.search(r"\\[0-9]{3}", string['content'])
        while pattern:
            num = re.sub(r"\\", '', pattern.group(0))
            num = int(num)
            string['content'] = string['content'][:pattern.span(0)[0]] + chr(num) + string['content'][pattern.span(0)[1]:]
            pattern = re.search(r"\\[0-9]{3}", string['content'])

        return True

    # Kontrola typu type
    def check_type(self, _type) -> bool:

        if _type['type'] != 'type' or not re.match(r"^(int|bool|string)$", _type['content']):
            return False

        return True


    # Kontrola typu label
    def check_label(self, _string) -> bool:

        if _string['type'] != 'label' or not re.match(r"^[-a-zA-Z_\\$&%*!?][-0-9a-zA-Z_\\$&%*!?]*$", _string['content']):
                return False

        return True


    # Kontrola typu bool
    def check_bool(self, _bool) -> bool:

        if _bool['type'] != 'bool' or not re.match(r"^(true|false)$", _bool['content']):
                return False

        if _bool['content'] == 'true': _bool['content'] = True
        else: _bool['content'] = False

        return True

    # Kontrola typu nil
    def check_nil(self, nil) -> bool:
        
        if nil['type'] != 'nil' or not re.match(r"^nil$", nil['content']):
                return False

        nil['content'] = None

        return True


     # Kontrola typu int
    def check_int(self, _int) -> bool:

        if _int['type'] != 'int' or not re.match(r"^[-+]?[0-9]+$", _int['content']):
            return False

        _int['content'] = int(_int['content'])

        return True

    # Zoradenie instrukcii vzostupne
    def sort_instructions(self):
        
        try:
            nums = []
            for inst in self.instructions:

                if int(inst[1]) <= 0: raise Exception
                nums.append(inst[1])

            if len(nums) != len(set(nums)): raise Exception
            self.instructions = sorted(self.instructions,key=lambda x: (int(x[1])))

        except:
            sys.exit(32)


# Samotna interpretacia programu
class interpret:
    
    def __init__(self, instructions):
        self.labels = {}
        self.gf = []
        self.tf = []
        self.lf = []
        self.tf_created = False
        self.frame_stack = []
        self.data_stack = []
        self.call_stack = []
        self.instructions = instructions
        self.program()

    def program(self):
        self.first_passage()
        self.second_passage()

    def first_passage(self):

        counter = 0
        while counter < len(self.instructions):
            inst = self.instructions[counter]

            if inst[0] == "LABEL":

                if not inst[2]["content"] in list(self.labels.keys()) :

                    self.labels[inst[2]["content"]] = counter

                else:

                    sys.exit(52)

            counter += 1



    def createframe(self):

        self.tf_created = True
        if self.tf:
            self.tf.clear()

    def rewrite_vars_tf(self):

        for var in self.tf:
            var['name'] = re.sub(r'LF@',  'TF@', var["name"])

    def rewrite_vars_lf(self):

        for var in self.frame_stack[len(self.frame_stack) - 1]:
            var['name'] = re.sub(r'TF@',  'LF@', var["name"])

    def pushframe(self):

        if self.tf_created == False: sys.exit(55)
        self.frame_stack.append(self.tf)
        self.rewrite_vars_lf()
        self.tf = []
        self.tf_created = False



    def popframe(self):

        if self.frame_stack:
            if len(self.frame_stack) > 0:
                self.tf = self.frame_stack.pop()
            self.rewrite_vars_tf()
            self.tf_created = True

        else:
            sys.exit(55)


    def check_duplicates_in_stack(self, frame_name):
        arr = []

        if frame_name == 'lf':
            for item in self.frame_stack[len(self.frame_stack) - 1]:
                arr.append(item['name'])
        
        elif frame_name == 'tf':
            if self.tf_created == False: sys.exit(55)
            for item in self.tf:
                arr.append(item['name'])

        elif frame_name == 'gf':
            for item in self.gf:
                arr.append(item['name'])

        if len(arr) != len(set(arr)):
            sys.exit(52)

    def defvar(self, var):

        if var['type'] != 'var':
            sys.exit(53)
        
        if re.match(r"^GF@[-a-zA-Z_\$&%*!?][-0-9a-zA-Z_\\$&%*!?]*$", var['content']):
            self.gf.append({ 'name': var['content'], 'value' : None, 'type' : None})
            self.check_duplicates_in_stack('gf')

        elif re.match(r"^LF@[-a-zA-Z_\$&%*!?][-0-9a-zA-Z_\\$&%*!?]*$", var['content']):
            if len(self.frame_stack) < 1 : sys.exit(55)
            self.frame_stack[len(self.frame_stack) - 1].append({ 'name': var['content'], 'value' : None, 'type' : None})
            self.check_duplicates_in_stack('lf')

        elif re.match(r"^TF@[-a-zA-Z_\$&%*!?][-0-9a-zA-Z_\\$&%*!?]*$", var['content']):
            if self.tf_created == False: sys.exit(55)
            self.tf.append({ 'name': var['content'], 'value' : None, 'type' : None})
            self.check_duplicates_in_stack('tf')

        else: sys.exit(32)
        


    def var_in_tf(self, var) -> bool:
        if re.match(r"^TF@[-a-zA-Z_\$&%*!?][-0-9a-zA-Z_\\$&%*!?]*$", var['content']): return True
        return False
            


    def var_in_gf(self, var) -> bool:
        if re.match(r"^GF@[-a-zA-Z_\$&%*!?][-0-9a-zA-Z_\\$&%*!?]*$", var['content']): return True
        return False



    def var_in_lf(self, var) -> bool:
        if re.match(r"^LF@[-a-zA-Z_\$&%*!?][-0-9a-zA-Z_\\$&%*!?]*$", var['content']): return True
        return False



    def get_var_from_frame(self, frame, var_name):

        var = None
        if frame == 'gf':
            if not self.gf: sys.exit(54)
            key = [item for item in self.gf if item['name'] == var_name]
            if key: 
                var = key[0]
        
        if frame == 'lf':
            if not self.frame_stack and len(self.frame_stack) < 1: sys.exit(55)
            if not self.frame_stack[len(self.frame_stack) - 1]: sys.exit(54)
            key = [item for item in self.frame_stack[len(self.frame_stack) - 1] if item['name'] == var_name]
            if key: 
                var = key[0]
        
        if frame == 'tf':
            if self.tf_created == False: sys.exit(55)
            if not self.tf: sys.exit(54)
            key = [item for item in self.tf if item['name'] == var_name]
            if key: 
                var = key[0]

        return var


    def get_var(self, var):

        var_to_receive = None

        if self.var_in_lf(var) :
                if not self.frame_stack: sys.exit(55)
                var_to_receive = self.get_var_from_frame("lf", var['content'])

        elif self.var_in_gf(var):
            var_to_receive = self.get_var_from_frame("gf", var['content'])

        elif self.var_in_tf(var) :
            var_to_receive = self.get_var_from_frame("tf", var['content'])

        return var_to_receive



    def move(self,var,symb):

        valid_typs = ['bool', 'var', 'int', 'nil', 'string']
        if var['type'] != 'var' or symb['type'] not in valid_typs:
            sys.exit(53)

        var_to_receive = self.get_var(var)
        if var_to_receive == None: sys.exit(54)

        if symb['type'] == 'nil':
            var_to_receive['type'] = 'nil'
            var_to_receive['value'] = None

        elif symb['type'] == 'var':
            
            var_to_copy = self.get_var(symb)

            if var_to_copy == None :sys.exit(54)
            if var_to_copy['type'] == None: sys.exit(56)

            if var_to_receive['type'] == None: var_to_receive['type'] = var_to_copy['type']
            elif var_to_copy == None: sys.exit(56)
            var_to_receive['type'] = var_to_copy['type']
            var_to_receive['value'] = var_to_copy['value']

        else:
            
            var_to_receive['type'] = symb['type']
            var_to_receive['value'] = symb['content']


    def get_symb_val(self,symb,valid_types):
        
        if symb['type'] == 'var':
            tmp = self.get_var(symb)

            if tmp == None:
                exit(54)

            type_match = False
            for item in valid_types:
                if tmp['type'] == item:
                     type_match = True

            if tmp['type'] == None: type_match = True

            if not type_match:
                exit(53)
            return tmp['value'], tmp['type']

        else:
            type_match = False
            for item in valid_types:
                if symb['type'] == item:
                    type_match = True

            if not type_match:
                exit(53)
            return symb['content'], symb['type']
                
    def pushs(self, symb):
        
        val ,_type = self.get_symb_val(symb,valid_types = ['type', 'string', 'bool', 'int', 'nil'])

        if _type == None: sys.exit(56)
        self.data_stack.append(val)



    def pops(self,var):
        
        var_in_stack = self.get_var(var)
        if var_in_stack == None: sys.exit(54)

        if len(self.data_stack) > 0:
            tmp = self.data_stack.pop()
            if type(tmp) == str : var_in_stack['type'] = 'string'
            if type(tmp) == None : var_in_stack['type'] = 'nil'
            if type(tmp) == bool : var_in_stack['type'] = 'bool'
            if type(tmp) == int : var_in_stack['type'] = 'int'
            if tmp == 'type' : var_in_stack['type'] = 'type'
            var_in_stack['value'] = tmp


        else:
            sys.exit(56)

    def add(self, var, symb1, symb2):

        var_in_stack = self.get_var(var)
        if var_in_stack == None: sys.exit(54)

        num1 ,type1 = self.get_symb_val(symb1,valid_types = ['int'])
        num2, type2 = self.get_symb_val(symb2,valid_types = ['int'])

        if not type1 or not type2: sys.exit(56)
        if type1 != type2:
            sys.exit(53)

        var_in_stack['type'] = 'int'
        var_in_stack['value'] = num1 + num2


    def sub(self,var,symb1,symb2):

        var_in_stack = self.get_var(var)
        if var_in_stack == None: sys.exit(54)

        num1 ,type1 = self.get_symb_val(symb1,valid_types = ['int'])
        num2, type2 = self.get_symb_val(symb2,valid_types = ['int'])
        
        if not type1 or not type2: sys.exit(56)
        if type1 != type2:
            sys.exit(53)

        var_in_stack['type'] = 'int'
        var_in_stack['value'] = num1 - num2



    def mul(self, var, symb1, symb2):

        var_in_stack = self.get_var(var)
        if var_in_stack == None: sys.exit(54)

        num1 ,type1 = self.get_symb_val(symb1,valid_types = ['int'])
        num2, type2 = self.get_symb_val(symb2,valid_types = ['int'])
        
        if not type1 or not type2: sys.exit(56)
        if type1 != type2:
            sys.exit(53)

        var_in_stack['type'] = 'int'
        var_in_stack['value'] = num1 * num2

    def idiv(self, var, symb1, symb2):

        var_in_stack = self.get_var(var)
        if var_in_stack == None: sys.exit(54)

        num1 ,type1 = self.get_symb_val(symb1,valid_types = ['int'])
        num2, type2 = self.get_symb_val(symb2,valid_types = ['int'])
   
        if not type1 or not type2: sys.exit(56)
        if type1 != type2:
            sys.exit(53)

        var_in_stack['type'] = 'int'

        if num2 == 0: sys.exit(57)
        var_in_stack['value'] = int(num1 / num2)

    def lt(self, var, symb1, symb2):

        var_in_stack = self.get_var(var)
        if var_in_stack == None: sys.exit(54)

        val1 ,type1 = self.get_symb_val(symb1,valid_types = ['int', 'bool', 'string'])
        val2, type2 = self.get_symb_val(symb2,valid_types = ['int', 'bool', 'string'])
        
        if not type1 or not type2: sys.exit(56)
        if type1 != type2:
            sys.exit(53)

        var_in_stack['type'] = 'bool'

        if type1 == 'int':
            var_in_stack['value'] = (val1 < val2)

        if type1 == 'bool':
            var_in_stack['value'] = (val1 == False and val2 == True)

        if type1 == 'string':
            var_in_stack['value'] = val1 < val2



    def gt(self, var, symb1, symb2):

        var_in_stack = self.get_var(var)
        if var_in_stack == None: sys.exit(54)

        val1 ,type1 = self.get_symb_val(symb1,valid_types = ['int', 'bool', 'string'])
        val2, type2 = self.get_symb_val(symb2,valid_types = ['int', 'bool', 'string'])
        
        if not type1 or not type2: sys.exit(56)
        if type1 != type2:
            sys.exit(53)

        var_in_stack['type'] = 'bool'

        if type1 == 'int':
            var_in_stack['value'] = (val1 > val2)

        if type1 == 'bool':
            var_in_stack['value'] = (val1 == True and val2 == False)

        if type1 == 'string':
            var_in_stack['value'] = (val1 > val2)


    def eq(self, var, symb1, symb2):

        var_in_stack = self.get_var(var)
        if var_in_stack == None: sys.exit(54)

        val1 ,type1 = self.get_symb_val(symb1,valid_types = ['int', 'bool', 'string', 'nil'])
        val2, type2 = self.get_symb_val(symb2,valid_types = ['int', 'bool', 'string', 'nil'])
        
        if not type1 or not type2: sys.exit(56)
        if type1 != type2 and type1 != 'nil' and type2 != 'nil':
            sys.exit(53)

        var_in_stack['type'] = 'bool'

        if type1 == 'int' or type1 == 'bool' or type1 == 'nil' or type2 == 'nil':
            var_in_stack['value'] = (val1 == val2)

        elif type1 == 'string':
            var_in_stack['value'] = (len(val1) == len(val2))


    def _and(self, var, symb1, symb2):
        
        var_in_stack = self.get_var(var)
        if var_in_stack == None: sys.exit(54)

        val1 ,type1 = self.get_symb_val(symb1,valid_types = ['bool'])
        val2, type2 = self.get_symb_val(symb2,valid_types = ['bool'])        
        
        if not type1 or not type2: sys.exit(56)
        if type1 != type2:
            sys.exit(53)

        var_in_stack['type'] = 'bool'
        var_in_stack['value'] = (val1 and val2)


    def _or(self, var, symb1, symb2):
        var_in_stack = self.get_var(var)
        if var_in_stack == None: sys.exit(54)

        val1 ,type1 = self.get_symb_val(symb1,valid_types = ['bool'])
        val2, type2 = self.get_symb_val(symb2,valid_types = ['bool'])        
        
        if not type1 or not type2: sys.exit(56)
        if type1 != type2:
            sys.exit(53)

        var_in_stack['type'] = 'bool'
        var_in_stack['value'] = (val1 or val2)


    def _not(self,var,symb):

        var_in_stack = self.get_var(var)
        if var_in_stack == None: sys.exit(54)

        val1 , _type = self.get_symb_val(symb,valid_types = ['bool'])
        if not _type: sys.exit(56)        

        var_in_stack['type'] = 'bool'
        var_in_stack['value'] = not val1

    def int2char(self, var, symb):
        
        var_in_stack = self.get_var(var)
        if var_in_stack == None: sys.exit(54)

        val , _type = self.get_symb_val(symb,valid_types = ['int'])
        if val == None or _type == None: sys.exit(56)

        if val >= 0 and val <= 1114111:
            var_in_stack['type'] = 'string'
            var_in_stack['value'] = chr(val)

        else:
            sys.exit(58) 



    def char2int(self, var, symb1, symb2):
        
        var_in_stack = self.get_var(var)
        if var_in_stack == None: sys.exit(54)

        val1 , type1 = self.get_symb_val(symb1,valid_types = ['string'])
        val2 , type2 = self.get_symb_val(symb2,valid_types = ['int'])

        if val2 == None or type1 == None or type2 == None: sys.exit(56)
        if val2 < len(val1) and val2 >= 0:
          var_in_stack['type'] = 'int'
          var_in_stack['value']  = ord(val1[val2])

        else:
            sys.exit(58) 


    def read(self, var, _type):

        var_in_stack = self.get_var(var)
        if not var_in_stack: sys.exit(54)

        if _type['type'] != 'type': sys.exit(53)

        inp = None
        if _type['content'] == 'bool':
            var_in_stack['type'] = 'bool'
            try:
                inp = input()
            except:
                var_in_stack['type'] = 'nil'
                var_in_stack['value'] = None

            if inp:
                if inp.lower() == 'true': var_in_stack['value'] = True
                else: 
                    var_in_stack['type'] = 'bool'
                    var_in_stack['value'] = False
            else:
                var_in_stack['type'] = 'nil'
                var_in_stack['value'] = None
        
        elif _type['content'] == 'int':
            try:
                inp = input()

                if re.match(r"^[-+]?[0-9]+$", inp):
                    var_in_stack['type'] = 'int'
                    var_in_stack['value'] = int(inp)

                else:
                    var_in_stack['type'] = 'nil'
                    var_in_stack['value'] = None
            except:
                var_in_stack['type'] = 'nil'
                var_in_stack['value'] = None

        elif _type['content'] == 'string':
            try:
                inp = input()
                var_in_stack['type'] = 'string'
                var_in_stack['value'] = inp

                if inp == '':
                    var_in_stack['type'] = 'nil'
                    var_in_stack['value'] = None

            except:
                var_in_stack['type'] = 'nil'
                var_in_stack['value'] = None

        else: sys.exit(57)

    def write(self, symb):

        val ,_type = self.get_symb_val(symb, valid_types = ['bool', 'int', 'string', 'nil', 'type'])

        if val == None and _type != 'nil':
            if _type != 'type' and _type != 'string': 
                sys.exit(56)
        if _type == 'bool':
            if val == True: print('true', end='')
            else: print('false', end='')
        elif _type == 'nil': print('', end='')
        elif _type == 'type' or _type == 'string':
            if val == None:
                print('',end='')
            else:
                print(val,end='')

        else: print(val,end='')



    def concat(self, var, symb1, symb2):

        var_in_stack = self.get_var(var)
        if not var_in_stack: sys.exit(53)

        val1 ,type1 = self.get_symb_val(symb1,valid_types = ['string'])
        val2, type2 = self.get_symb_val(symb2,valid_types = ['string'])

        if not type1 or not type2: sys.exit(56)
        if type1 != type2:
            sys.exit(53)

        if var_in_stack['type'] == None: var_in_stack['type'] = 'string'
        if var_in_stack['type'] != 'string': sys.exit(53)

        var_in_stack['value'] = val1 + val2



    def strlen(self, var, symb):

        var_in_stack = self.get_var(var)
        if not var_in_stack: sys.exit(54)

        val ,_type = self.get_symb_val(symb,valid_types = ['string'])
        if not val and not _type: sys.exit(56)

        var_in_stack['type'] = 'int'
        var_in_stack['value'] = len(val)


    def getchar(self, var, symb1, symb2):
        
        var_in_stack = self.get_var(var)
        if not var_in_stack: sys.exit(54)

        val1 ,type1 = self.get_symb_val(symb1,valid_types = ['string'])
        val2, type2 = self.get_symb_val(symb2,valid_types = ['int'])
        if not type1 or not type2 or not val1: sys.exit(56)

        if val2 >= len(val1) or val2 < 0:
            sys.exit(58)

        else:
            var_in_stack['type'] = 'string'
            var_in_stack['value'] = val1[val2]

    def setchar(self, var, symb1, symb2):

        var_in_stack = self.get_var(var)
        if not var_in_stack: sys.exit(54)
        if not var_in_stack['value'] and var_in_stack['type'] != 'nil': sys.exit(56)
        if not var_in_stack or var_in_stack['type'] != 'string': sys.exit(53)

        val1 ,type1 = self.get_symb_val(symb1,valid_types = ['int'])
        val2, type2 = self.get_symb_val(symb2,valid_types = ['string'])

        if not type1 or not type2: sys.exit(56)
        if not val2: sys.exit(58)
        if val1 >= len(var_in_stack['value']) or val1 < 0:
            sys.exit(58)
        else:
            var_in_stack['value'] = var_in_stack['value'][:val1] + val2[0] + var_in_stack['value'][val1 + 1:]



    def _type(self,var,symb):
        
        var_in_stack = self.get_var(var)
        if not var_in_stack: sys.exit(54)

        _ , _type = self.get_symb_val(symb,valid_types = ['int', 'bool', 'string', 'nil', 'type', ''])

        var_in_stack['type'] = 'string'
        var_in_stack['value'] = _type


    def jump_eq(self, symb1, symb2) -> bool:

        val1 ,type1 = self.get_symb_val(symb1,valid_types = ['int', 'bool', 'string', 'nil'])
        val2, type2 = self.get_symb_val(symb2,valid_types = ['int', 'bool', 'string', 'nil'])


        if val1 == None and type1 != 'nil': sys.exit(56)
        if val2 == None and type2 != 'nil': sys.exit(56)

        if type1 != type2 and type1 != 'nil' and type2 != 'nil':
            sys.exit(53)
    
        return (val1 == val2)


    def _exit(self, symb):

        val , _ = self.get_symb_val(symb,valid_types = ['int'])

        if not val and val != 0:
            sys.exit(56)
        if val < 0 or val > 49: sys.exit(57)
        else: sys.exit(val)


    def dprint(self, symb):

        val ,_type = self.get_symb_val(symb,valid_types = ['bool', 'int', 'string', 'nil', 'type'])

        if _type == 'bool':
            if val == True: sys.stderr.write('true')
            else: sys.stderr.write('false')
        if _type == 'nil': sys.stderr.write('')
        else: sys.stderr.write(val)


    def _break(self):
        sys.stderr.write("pocet vykonanych instrukci\n")

    # Citac instrukcii, automat
    def second_passage(self):

        cnt = 0
        while cnt < len(self.instructions):
            
            inst = self.instructions[cnt]
            inst[0] = inst[0].upper() 

            if inst[2] == None:

                if inst[0] == "CREATEFRAME":
                    self.createframe()

                elif inst[0] == "PUSHFRAME":
                    self.pushframe()

                elif inst[0] == "POPFRAME": 
                    self.popframe()
                
                elif inst[0] == "RETURN":
                    if len(self.call_stack) > 0:
                        position = self.call_stack.pop()
                        cnt = position
                    else:
                        sys.exit(56)

                elif inst[0] ==  "BREAK":
                    self._break()

                else: sys.exit(32)

            
            elif inst[3] == None:

                if inst[0] == "LABEL": 
                    cnt += 1
                    continue

                elif inst[0] == "DEFVAR": 
                    self.defvar(inst[2])
                
                elif inst[0] == "POPS": 
                    self.pops(inst[2])
                
                elif inst[0] == "PUSHS": 
                    self.pushs(inst[2])
                
                elif inst[0] == "WRITE": 
                    self.write(inst[2])
                
                elif inst[0] == "EXIT": 
                    self._exit(inst[2])
                
                elif inst[0] == "DPRINT":
                    self.dprint(inst[2])

                elif inst[0] == "CALL":
                    self.call_stack.append(cnt)

                    if inst[2]['type'] != 'label' or not inst[2]["content"] in list(self.labels.keys()):
                        sys.exit(52)
                    cnt = self.labels[inst[2]['content']] - 1


                elif inst[0] == "JUMP":
                    if inst[2]['type'] != 'label' or not inst[2]["content"] in list(self.labels.keys()):
                        sys.exit(52)
                    cnt = self.labels[inst[2]['content']] - 1

                else: sys.exit(32) 
            
            elif inst[4] == None:

                if inst[0] == "MOVE": 
                    self.move(inst[2], inst[3])
                
                elif inst[0] == "TYPE": 
                    self._type(inst[2], inst[3])
                
                elif inst[0] == "NOT": 
                    self._not(inst[2], inst[3])
                
                elif inst[0] == "INT2CHAR": 
                    self.int2char(inst[2], inst[3])
                
                elif inst[0] == "READ": 
                    self.read(inst[2], inst[3])
                
                elif inst[0] == "STRLEN":
                    self.strlen(inst[2], inst[3])    

                else: sys.exit(32)

            else:

                if inst[0] == "ADD": 
                    self.add(inst[2], inst[3], inst[4])

                elif inst[0] ==  "LT": 
                    self.lt(inst[2], inst[3], inst[4])
                
                elif inst[0] ==  "GT": 
                    self.gt(inst[2], inst[3], inst[4])
                
                elif inst[0] == "EQ": 
                    self.eq(inst[2], inst[3], inst[4])
                
                elif inst[0] == "AND": 
                    self._and(inst[2], inst[3], inst[4])
                
                elif inst[0] == "OR": 
                    self._or(inst[2], inst[3], inst[4])
                
                elif inst[0] == "GETCHAR": 
                    self.getchar(inst[2], inst[3], inst[4])
                
                elif inst[0] == "STRI2INT": 
                    self.char2int(inst[2], inst[3], inst[4])
                
                elif inst[0] == "IDIV": 
                    self.idiv(inst[2], inst[3], inst[4])
                
                elif inst[0] == "SUB": 
                    self.sub(inst[2], inst[3], inst[4])
                
                elif inst[0] == "MUL":
                    self.mul(inst[2], inst[3], inst[4])
                
                elif inst[0] == "CONCAT": 
                    self.concat(inst[2], inst[3], inst[4])
                
                elif inst[0] == "SETCHAR": 
                    self.setchar(inst[2], inst[3], inst[4])
                
                elif inst[0] == "JUMPIFEQ":
                    
                    if inst[2]['type'] != 'label' or not inst[2]["content"] in list(self.labels.keys()):
                        sys.exit(52)

                    inst_num = cnt

                    if self.jump_eq(inst[3], inst[4]):
                        inst_num = self.labels[inst[2]['content']] - 1
                    
                    cnt = inst_num

                elif inst[0] == "JUMPIFNEQ":

                    if inst[2]['type'] != 'label' or not inst[2]["content"] in list(self.labels.keys()):
                        sys.exit(52)

                    inst_num = cnt

                    if not self.jump_eq(inst[3], inst[4]):
                        inst_num = self.labels[inst[2]['content']] - 1
                    
                    cnt = inst_num

                else: sys.exit(32)
            
            cnt += 1


if __name__ == '__main__':
    
    files = arg_check()
    instructions = XML_parser(files.source).instructions
    interpret(instructions)
