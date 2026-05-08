from lark import Lark
from lark.visitors import Interpreter
import math



grammar = r"""
start : statement+
statement : print_stmt
            |assign_stmt
            |if_stmt
            |while_stmt

print_stmt : "print" "(" expr ")"
            |"print" "(" ESCAPED_STRING ")" -> print_str

assign_stmt : NAME "=" expr



?expr : expr "+" term -> add
        |expr "-" term -> sub
        | term
?term : term "*" factor -> mul
        |term "/" factor -> div
        | factor

?factor : "-" factor -> neg
        | power

?power : atom "**" factor -> exp
       | atom

?atom : NUMBER -> number
      | NAME   -> var
      | "(" expr ")"

if_stmt : "if" condition ":" block "else" ":" block "end"
block : statement+
condition : expr COMP expr

while_stmt : "while" condition ":" block "end"

NAME : /[a-zA-Z_][a-zA-Z0-9_]*/
COMP : "==" | "!=" | "<" | "<=" | ">" | ">="


#STRING : "\"" /[^"]*/ "\""
COMMENT : /#[^\n]*/
#NUMBER : /[0-9]+(\.[0-9]+)?/ -> modifier number pour les négatifs ne marche pas car par exemple: quand on a un - devant une paranthèse ca renvoie une erreur

%import common.NUMBER
%import common.WS
%import common.ESCAPED_STRING

%ignore WS

%ignore COMMENT
#%ignore /\s+/
"""

class Evaluator(Interpreter):
    def __init__(self):
        super().__init__()
        self.memory = {}
    
    def var(self, tree):
        return self.memory[str(tree.children[0])]
    
    def assign_stmt(self, tree):
        name = str(tree.children[0])
        value = self.visit(tree.children[1])
        self.memory[name] = value

    def print_str(self, tree):
        print(str(tree.children[0])[1:-1])   # enlève les guillemets

    def ESCAPED_STRING(self, tree):
        return str(self.visit(tree.children[0]))
    
    
    def number(self, tree):
        return float(tree.children[0])
    def add(self, tree):
        return self.visit(tree.children[0]) + self.visit(tree.children[1])
    def mul(self, tree):
        return self.visit(tree.children[0]) * self.visit(tree.children[1])
    def sub(self, tree):
        return self.visit(tree.children[0]) - self.visit(tree.children[1])
    def div(self, tree):
        return self.visit(tree.children[0]) / self.visit(tree.children[1])
    def exp(self, tree):
        return math.pow(self.visit(tree.children[0]), self.visit(tree.children[1]))
    def neg(self, tree):
        return -self.visit(tree.children[0])
    def print_stmt(self, tree):
        print(self.visit(tree.children[0]))
    def statement(self, tree):
        self.visit(tree.children[0])
    def start(self, tree):
        for children in tree.children:
            self.visit(children)

    def condition(self, tree):
        left = self.visit(tree.children[0])
        operateur = str(tree.children[1])
        right = self.visit(tree.children[2])
        if operateur == "==": return left == right
        elif operateur == "!=": return left != right
        elif operateur == "<":  return left < right
        elif operateur == "<=": return left <= right
        elif operateur == ">":  return left > right
        elif operateur == ">=": return left >= right

    def block(self, tree):
        for child in tree.children:
            self.visit(child)

    def if_stmt(self, tree):
        if self.visit(tree.children[0]):
            self.visit(tree.children[1])      
        else:
            self.visit(tree.children[2])  

    def while_stmt(self, tree):
        while self.visit(tree.children[0]):
            self.visit(tree.children[1])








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
print(-(2*2**1**2)) #-4


x = 5
if x > 3:
print(x)
y = x - 1
print(y)
else:
print(0)
end
# Test avec condition fausse
z = 1
if z > 10:
print(999)
else:
print(z)
end

#boucle while
x = 1
while x < 5:
print(x)
x = x + 1
end




print(2**-3)
print("fin")
"""
#lorsque l'on utilise une variable avant de la définir on a cette erreur: lark.exceptions.VisitError: Error trying to process rule "var": x

parser = Lark(grammar, parser="lalr")
tree = parser.parse(source)
evaluator = Evaluator()
evaluator.visit(tree)

