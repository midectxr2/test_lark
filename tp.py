from lark import Lark, Transformer
import math



grammar = r"""
start : statement+
statement : print_stmt
            |assign_stmt
print_stmt : "print" "(" expr ")"
            |"print" "(" ESCAPED_STRING ")" -> print_str

assign_stmt : NAME "=" expr

?expr : expr "+" term -> add
        |expr "-" term -> sub
        | term
?term : term "*" factor -> mul
        |term "/" factor -> div
        | factor

?factor : atom "**" factor -> exp
        |"-" factor -> neg
        |atom


?atom : NUMBER -> number
        | NAME -> var
        | "(" expr ")"



NAME : /[a-zA-Z_][a-zA-Z0-9_]*/

#STRING : "\"" /[^"]*/ "\""
#COMMENT : /#[^\n]*/
#NUMBER : /[0-9]+(\.[0-9]+)?/ -> modifier number pour les négatifs ne marche pas car par exemple: quand on a un - devant une paranthèse ca renvoie une erreur

%import common.NUMBER
%import common.WS
%import common.ESCAPED_STRING

%ignore WS

#%ignore COMMENT
#%ignore /\s+/
"""

class Evaluator(Transformer):
    def __init__(self):
        super().__init__()
        self.memory = {}
    
    def var(self, args):
        return self.memory[str(args[0])]
    
    def assign_stmt(self, args):
        name = str(args[0])
        value = args[1]
        self.memory[name] = value

    def print_str(self, args):
        print(str(args[0])[1:-1])   # enlève les guillemets

    def ESCAPED_STRING(self, token):
        return str(token)
    
    
    def number(self, args):
        return float(args[0])
    def add(self, args):
        return args[0] + args[1]
    def mul(self, args):
        return args[0] * args[1]
    def sub(self, args):
        return args[0] - args[1]
    def div(self,args):
        return args[0] / args[1]
    def exp(self,args):
        return math.pow(args[0], args[1])
    def neg(self,args):
        return -args[0]
    def print_stmt(self, args):
        print(args[0])
    def statement(self, args):
        pass
    def start(self, args):
        pass








source = """
print((10 - 3) / 7)
print(100 / 4 - 5 * 3)
print(3 + 4 * 2)
print( 2 ** 3 ** 2)
print(3 + -1)
print(-(3 + -1))


x = 10
y = 3 + x
print(y)
print(x * y - 1)


print("fin")
"""
#lorsque l'on utilise une variable avant de la définir on a cette erreur: lark.exceptions.VisitError: Error trying to process rule "var": x

parser = Lark(grammar, parser="lalr")
tree = parser.parse(source)
evaluator = Evaluator()
evaluator.transform(tree)

