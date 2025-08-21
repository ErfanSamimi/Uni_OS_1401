import traceback
import math

def boarder(text: str , b1="-", b2="|"):
    t = text.split('\n')
    for i in range(len(t)):
        t[i] = f"{b2}   " + t[i]

    s = math.ceil((max([len(x) + x.count('\t')*7 for x in t]) +3) / len(b1))

    print(b1*s)
    for i in t :
        spaces = ' '*((s*len(b1))-(len(i))-len(b2))
        print(f"{i}{spaces}{b2}")

    print(b1*s)

class Process:

    VALID_STATES = {'ready', 'running', 'blocked'}
    VALID_INSTRUCTIONS = {'load', 'sub', 'add', 'mul'}

    def __init__(self, process_id, instruction_file_path):
        self.process_id = process_id
        self.load_instructions(instruction_file_path)
        self.set_state('ready')
        self.temp_register = None
        self.ir_register = (None, None)
        self.accumulator_register = None
        self.pc = 0

    def load_instructions(self, instruction_file_path):
        file = open(instruction_file_path, 'r')
        self.instructions = [line.strip() for line in file]
        file.close()
        return self.instructions

    def set_state(self, state):
        if state not in Process.VALID_STATES:
            raise ValueError("Invalid state value")

        self.state = state
        return self.state

    def fetch_instraction(self, instructure):
        inst, value = instructure.split()
        if inst not in Process.VALID_INSTRUCTIONS:
            raise ValueError("Invalid Instruction")
        self.ir_register = (inst, int(value))
        return self.ir_register
    

    def load(self, value):
        self.temp_register = value
        self.accumulator_register = self.temp_register
        return self.accumulator_register
    
    def sub(self, value):
        self.temp_register = value
        self.accumulator_register -= self.temp_register
        return self.accumulator_register
    
    def add(self, value):
        self.temp_register = value
        self.accumulator_register += self.temp_register
        return self.accumulator_register

    def mul(self, value):
        self.temp_register = value
        self.accumulator_register = self.accumulator_register * self.temp_register
        return self.accumulator_register
    

    def run_instruction(self):
        self.fetch_instraction(self.instructions[self.pc])
        instruction, value = self.ir_register
        
        if instruction == 'load':
            self.load(value)
        
        elif instruction == 'sub':
            self.sub(value)
        
        elif instruction == 'add':
            self.add(value)
        
        else:
            self.mul(value)
        
        self.pc += 1
        return self.pc
    
    def __str__(self):
        text = f"\nProcess ID : {self.process_id}\n"+\
            f"Instruction Register : {self.ir_register[0]} {self.ir_register[1]}\n"+\
            f"Accumulator : {self.accumulator_register}      Temp : {self.temp_register}\n"+\
            f"Program Counter : {self.pc}        State : {self.state}\n"
        return text


class Signals:
    VALID_SIGNALS = {
        'create_process', "run_process",'block_process', 'unblock_process', 'kill_process',
        'show_context'
        }

    @staticmethod
    def check_permission(func):
        def wrapper(*args, **kwargs):
            try:
                if isinstance(args[0], Process):
                    process = args[0]
                elif isinstance(kwargs['process'], Process):
                    process = kwargs['process']
            
            except:
                print("\n\n An Error Occurred \n\n")

            if process.state != 'blocked':
                func(*args, **kwargs)
            else:
                print(f"Process {process.process_id} is blocked !!!")
        
        return wrapper
        
        
    
    @staticmethod
    def create_process(process_id, instruction_file_path):
        p = Process(process_id, instruction_file_path)
        return p

    
    @staticmethod
    @check_permission 
    def run_process(process: Process):
        process.run_instruction()
        process.set_state('ready')
    
    @staticmethod
    @check_permission   
    def block_process(process: Process):
        process.set_state('blocked')
    

    @staticmethod    
    def unblock_process(process: Process):
        process.set_state('ready')

    @staticmethod
    @check_permission    
    def show_context(process: Process):
        # print(process)
        text = str(process)
        print()
        boarder(text, b1="~", b2="|")
        print()

    @staticmethod
    @check_permission
    def kill_process(process: Process):
        del process







if __name__=="__main__":
    processes = dict()
    counter = 0
    try :
        while True:
            signal = input("-> ").split()
            if signal[0] not in Signals.VALID_SIGNALS:
                print(signal)
                print('Invalid signal')
                break
            
            print("------------------------------------------------------------------------")
            print(f'loop : {counter}')
            print(*signal)
            counter += 1


            if signal[0] == "create_process":
                s = Signals.create_process(signal[1], signal[2])
                processes[s.process_id] = s
                continue

            try:
                p = processes[signal[1]]
            except:
                print("No process exist with this id")
                continue

            if signal[0] == 'run_process':
                Signals.run_process(p)
            
            elif signal[0] == 'block_process':
                Signals.block_process(p)
            
            elif signal[0] == 'unblock_process':
                Signals.unblock_process(p)
            
            elif signal[0] == 'kill_process':
                Signals.kill_process(p)
                del processes[signal[1]]
            
            else:
                Signals.show_context(p)
            
    except:
        for i,x in enumerate(signal, 1):
            print('\n\n\n')
            print(i, x)
            print('\n\n\n')
            traceback.print_exc()

