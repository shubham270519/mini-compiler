from lexer import tokenize
from my_parser import Parser
from my_interpreter import Interpreter

def run_code(code):
    try:
        tokens = tokenize(code)
        
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.eval(ast)
    except Exception as e:
        print(f"[Error] {e}")

def run_file(filename):
    with open(filename) as f:
        code = f.read()
    run_code(code)

if __name__ == "__main__":
    code = '''
    fn greet(name) {
        print name;
    }

    let x = 10;
    let y = 20;
    let sum = x + y;
    print sum;

    greet("Hello");

    let count = 3;
    while (count > 0) {
        print count;
        count = count - 1;   
    }

    if (sum > 25) {
        print sum;
    } else {
        print 0;
    }
    '''
    run_code(code)
