from lark import Lark, Transformer
import math



grammar = r"""
start : statement+
statement : print_stmt
print_stmt : "print" "(" expr ")"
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
        | "(" expr ")"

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




parser = Lark(grammar, parser="lalr")



source = """
print((10 - 3) / 7)
print(100 / 4 - 5 * 3)
print(3 + 4 * 2)
print( 2 ** 3 ** 2)
print(3 + -1)
print(-(3 + -1))
"""
evaluator = Evaluator()
tree = parser.parse(source)
evaluator.transform(tree)

