import sys

# Token Types
NUMERIC, IF, DEC_INTEGER, DEC_DOUBLE, OUTPUT, ID, DELIM, LPAREN, RPAREN, ASSIGN, COLON, PLUS, MINUS, OSTREAM, LTHAN, GTHAN, EQUAL, NOTEQUAL, STRINGLIT, EOF = 'NUMERIC', "IF", "DEC_INTEGER", "DEC_DOUBLE", "OUTPUT", "ID", "DELIM", "LPAREN", "RPAREN", "ASSIGN", "COLON", "PLUS", "MINUS", "OSTREAM", "LTHAN", "GTHAN", "EQUAL", "NOTEQUAL", "STRINGLIT", "EOF"

class AST(object):
    pass

class BinOpNode(AST):
    def __init__(self, left, op, right):
        self.left = left
        self.token = op
        self.right = right

class BindingNode(AST):
    def __init__(self, left, op, right):
        self.left = left
        self.token = op
        self.right = right

class NumNode(AST):
    def __init__(self, token):
        self.token = token
        self.value = self.token.value

class VariableNode(AST):
    def __init__(self, token):
        self.token = token
        self.value = self.token.value

class StringLiteralNode(AST):
    def __init__(self, token):
        self.token = token
        self.value = self.token.value

class OutputNode(AST):
    def __init__(self, token, child):
        self.token = token
        self.child = child

class ControlNode(AST):
    def __init__(self, token, condition, child):
        self.token = token
        self.condition = condition
        self.child = child

class StatementListNode(AST):
    def __init__(self, statements):
        self.statements = statements

class ProgramNode(AST):
    def __init__(self, start):
        self.start = start

class Token(object):
    def __init__(self, type, value):
        self.type = type
        self.value = value
    
    def __str__(self):
        return '{type}, {value}'.format(
            type = self.type,
            value = repr(self.value)
        )

    def __repr__(self):
        return self.__str__()


################################################################################
############################  TOKENIZER  #######################################
################################################################################

class Tokenizer(object):

    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.current_char = self.text[self.pos]
        self.RESERVED_WORDS = {
            "if" : Token(IF, "if"),
            "integer" : Token(DEC_INTEGER, "integer"),
            "double" : Token(DEC_DOUBLE, "double"),
            "output" : Token(OUTPUT, "output") 
        }
        self.no_spaces_file = open("NOSPACES.TXT", "w")
        self.res_sym_file = open("RES_SYM.TXT", "w")       

    def error(self):
        raise Exception('Invalid character at position {pos}'.format(pos = self.pos))

    def write_token(self, token):
        self.no_spaces_file.write(token.value)  

        if token.type in (IF, DEC_INTEGER, DEC_DOUBLE, OUTPUT, DELIM, LPAREN, RPAREN, ASSIGN, COLON, PLUS, MINUS, OSTREAM, LTHAN, GTHAN, EQUAL, NOTEQUAL):
            self.res_sym_file.write(token.value + "\n")

    def advance(self):
        self.pos += 1
        if self.pos > len(self.text) - 1:
            self.current_char = None
        else:
            self.current_char = self.text[self.pos]
    
    def skip_whitespace(self):
        while self.current_char is not None and self.current_char.isspace():
            self.advance()

    def peek(self):
        next_pos = self.pos + 1
        if (next_pos > len(self.text)-1):
            return None
        else:
            return self.text[next_pos]

    def numeric(self):
        result = ''
        result += self.current_char
        self.advance()

        if self.current_char != ".":
            if (self.current_char is None or not self.current_char.isdigit()):
                return result
            elif self.current_char.isdigit():
                self.error()

        result += self.current_char
        self.advance()
        
        if (self.current_char is None or not self.current_char.isdigit()):
            self.error()
        else:
            result += self.current_char
            self.advance()
            if self.current_char.isdigit():
                result += self.current_char
                self.advance()

                if (self.current_char is None or not self.current_char.isdigit()):
                    return result
                elif self.current_char.isdigit():
                    self.error()
            else:
                return result

    def alpha(self):
        result = ''
        while (not self.current_char is None and self.current_char.isalpha()):
            result += self.current_char
            self.advance()

        return result

    def string_literal(self):
        result = ''
        result += self.current_char

        self.advance()
        while (self.current_char != '"'):
            if self.current_char is None:
                self.error()
            result += self.current_char
            self.advance()
        
        result += '"'
        self.advance()
        return result
        
    def get_next_token(self):
        
        while self.current_char is not None:
            token = None

            if self.current_char.isspace():
                self.skip_whitespace()
                continue
            
            elif self.current_char.isdigit():
                token = Token(NUMERIC, self.numeric())

            elif self.current_char.isalpha():
                result = self.alpha()
                token = self.RESERVED_WORDS.get(result, Token(ID, result))

            elif self.current_char == ";":
                self.advance()
                token = Token(DELIM, ";")

            elif self.current_char == "(":
                self.advance()
                token = Token(LPAREN, "(")

            elif self.current_char == ")":
                self.advance()
                token = Token(RPAREN, ")")

            elif self.current_char == "+":
                self.advance()
                token = Token(PLUS, "+")

            elif self.current_char == "-":
                self.advance()
                token = Token(MINUS, "-")

            elif self.current_char == ":":
                if (self.peek() == "="):
                    self.advance()
                    self.advance()
                    token = Token(ASSIGN, ":=")
                else:
                    self.advance()
                    token = Token(COLON, ":")

            elif self.current_char == "<":
                if (self.peek() == "<"):
                    self.advance()
                    self.advance()
                    token = Token(OSTREAM, "<<")
                else:
                    self.advance()
                    token = Token(LTHAN, "<")

            elif self.current_char == ">":
                self.advance()
                token = Token(GTHAN, ">")
            
            elif self.current_char == "=":
                if (self.peek() != "="):
                    self.error()
                else:
                    self.advance()
                    self.advance()
                    token = Token(EQUAL, "==")

            elif self.current_char == "!":
                if (self.peek() != "="):
                    self.error()
                else:
                    self.advance()
                    self.advance()
                    token = Token(NOTEQUAL, "!=")

            elif self.current_char == '"':
                token = Token(STRINGLIT, self.string_literal())

            if token is None:
                self.error()
            else:
                self.write_token(token)
                return token

        return Token(EOF, None)

    def eat_all(self):
        while self.current_char is not None:
            eaten = self.get_next_token()
            print("eaten: {token}".format(token = eaten.__repr__()))

################################################################################
########################## SYMBOL TABLE  #######################################
################################################################################

class SymbolTable(object):
    def __init__(self):
        self.table = {}

    def declare(self, name, datatype):
        self.table[name] = [None, datatype]

    def assign(self, name, value):
        self.table[name][0] = value

    def get_value(self, name):
        return self.table[name][0]

    def get_type(self, name):
        return self.table[name][1]

    def set_type(self, name, datatype):
        self.table[name][1] == datatype

    def exists(self, name):
        return name in self.table

################################################################################
###############################  PARSER  #######################################
################################################################################

class Parser(object):
    def __init__(self, tokenizer):
        self.tokenizer = tokenizer
        self.current_token = self.tokenizer.get_next_token()
        self.next_token = self.tokenizer.get_next_token()

    def error(self):
        raise Exception("Parsing Error at {pos}".format(pos = self.tokenizer.pos))

    def eat(self, token_type):
        if self.current_token.type == token_type:
            self.current_token = self.next_token
            self.next_token = self.tokenizer.get_next_token()
        else:
            self.error()

    def program(self):
        return ProgramNode(self.statement_list())

    def statement_list(self):
        statements = []

        statements.append(self.statement())
        self.eat(DELIM)

        while self.current_token.type in (ID, IF, OUTPUT):
            statements.append(self.statement())
            self.eat(DELIM)

        return StatementListNode(statements)

    def statement(self):
        if self.current_token.type == OUTPUT:
            return self.output_statement()
        elif self.current_token.type == IF:
            return self.if_statement()
        else:
            if self.next_token.type == ASSIGN:
               return self.assignment_statement()
            else:
               return self.declaration_statement()
            
    def if_statement(self):
        token = self.current_token
        self.eat(IF)
        self.eat(LPAREN)

        condition = self.boolean_expression()
        self.eat(RPAREN)

        child = self.statement()
        return ControlNode(token, condition, child)

    def assignment_statement(self):
        left = VariableNode(self.current_token)
        name = self.current_token.value
        self.eat(ID)

        token = self.current_token
        self.eat(ASSIGN)

        right = self.expr()
        return BindingNode(left, token, right)  

    def declaration_statement(self):
        left = VariableNode(self.current_token)
        self.eat(ID)
        
        token = self.current_token
        self.eat(COLON)

        right = self.current_token
        
        if self.current_token.type == DEC_INTEGER:
            self.eat(DEC_INTEGER)
        else:
            self.eat(DEC_DOUBLE)

        return BindingNode(left, token, right)

    def boolean_expression(self):
        left = self.expr()
        
        token = self.current_token
        if token.type == LTHAN:
            self.eat(LTHAN)
        elif token.type == GTHAN:
            self.eat(GTHAN)
        elif token.type == EQUAL:
            self.eat(EQUAL)
        else:
            self.eat(NOTEQUAL)
        
        right = self.expr()
        return BinOpNode(left=left, op=token, right=right)

    def output_statement(self):
        token = self.current_token
        child = None
        self.eat(OUTPUT)
        self.eat(OSTREAM)

        if self.current_token.type == STRINGLIT:
            child = StringLiteralNode(self.current_token)
            self.eat(STRINGLIT)
        else:
            child = self.expr()

        return OutputNode(token, child)

    def term(self):
        token = self.current_token

        if token.type == NUMERIC:
            self.eat(NUMERIC)
            return NumNode(token)
        else:
            self.eat(ID)
            return VariableNode(token)

    def expr(self):
        node = self.term()

        while self.current_token.type in (PLUS, MINUS):
            token = self.current_token
            if self.current_token.type == PLUS:
                self.eat(PLUS)
            else:
                self.eat(MINUS)
            node = BinOpNode(left = node, op = token, right=self.term())
        
        return node

    def parse(self):
        return self.program()

################################################################################
####################  SEMANTIC ANALYZER  #######################################
################################################################################

class SemanticAnalyzer(object):
    def __init__(self, parser):
        self.symbol_table = SymbolTable()
        self.parser = parser
        self.start = self.parser.parse()

    def error(self):
        raise Exception("Semantic Error")

    def analyze(self):
        self.visit_program_node(self.start)

    def visit_program_node(self, node):
        self.visit_statement_list_node(node.start)

    def visit_statement_list_node(self, node):
        for statement in node.statements:
            self.visit_statement_node(statement)
    
    def visit_statement_node(self, node):
        if isinstance(node, BindingNode):
            self.visit_binding_node(node)
        elif isinstance(node, ControlNode):
            self.visit_control_node(node)
        else:
            self.visit_output_node(node)

    def visit_binding_node(self, node):
        name = node.left.value
        if node.token.type == COLON:
            if self.symbol_table.exists(name):
                self.error()
            
            if node.right.type == DEC_INTEGER:
                self.symbol_table.declare(name, "INTEGER")
            else:
                self.symbol_table.declare(name, "DOUBLE")
        else:
            if not self.symbol_table.exists(name):
                self.error()

            left_type = self.symbol_table.get_type(name)
            right_type = self.visit_expr_node(node.right)
            
            if right_type is None:
                self.error()

            if left_type == "INTEGER" and right_type == "DOUBLE":
                self.error()

            self.symbol_table.set_type(name, right_type)

    def visit_control_node(self, node):
        self.visit_expr_node(node.condition)
        self.visit_statement_node(node.child)

    def visit_output_node(self, node):
        if isinstance(node.child, StringLiteralNode):
            return visit_string_literal_node(node.child)
        else:
            expr_type = self.visit_expr_node(node.child)
            if expr_type is None:
                self.error()
            else:
                return expr_type
            
    def visit_string_literal_node(self, node):
        return STRINGLIT

    def visit_expr_node(self, node):
        if isinstance(node, NumNode):
            return self.visit_num_node(node)
        elif isinstance(node, VariableNode):
            return self.visit_variable_node(node)
        else:
            return self.visit_binary_op_node(node)

    def visit_num_node(self, node):
        if '.' in node.value:
            return "DOUBLE"
        else:
            return NUMERIC

    def visit_variable_node(self, node):
        try:
            return self.symbol_table.get_type(node.value)
        except:
            return None

    def visit_binary_op_node(self, node):
        left_type = self.visit_expr_node(node.left)
        right_type = self.visit_expr_node(node.right)

        if left_type is None or right_type is None:
            self.error()

        if node.token.type in (LTHAN, GTHAN, EQUAL, NOTEQUAL):
            return 'BOOLEAN'
        
        if left_type == right_type:
            return left_type
        else:
            return NUMERIC

################################################################################
##########################  INTERPRETER  #######################################
################################################################################

class Interpreter(object):
    def __init__(self, analyzer):
        self.analyzer = analyzer
        self.analyzer.analyze()

    def error(self):
        raise Exception("Evaluation Error")

    def interpret(self):
        self.visit_program_node(self.analyzer.start)

    def visit_program_node(self, node):
        self.visit_statement_list_node(node.start)

    def visit_statement_list_node(self, node):
        for statement in node.statements:
            self.visit_statement_node(statement)
    
    def visit_statement_node(self, node):
        if isinstance(node, BindingNode):
            self.visit_binding_node(node)
        elif isinstance(node, ControlNode):
            self.visit_control_node(node)
        else:
            self.visit_output_node(node)

    def visit_binding_node(self, node):
        if node.token.type == ASSIGN:
            name = node.left.value
            val = self.visit_expr_node(node.right)
            datatype = self.analyzer.symbol_table.get_type(name)

            if datatype == "INTEGER":
                val = int(val)
            else:
                val = float(val)
            
            self.analyzer.symbol_table.assign(name, val)

    def visit_control_node(self, node):
        if self.visit_expr_node(node.condition):
            self.visit_statement_node(node.child)

    def visit_output_node(self, node):
        if isinstance(node.child, StringLiteralNode):
            return visit_string_literal_node(node.child)
        else:
            return self.visit_expr_node(node.child)
            
    def visit_string_literal_node(self, node):
        return node.value

    def visit_expr_node(self, node):
        if isinstance(node, NumNode):
            return self.visit_num_node(node)
        elif isinstance(node, VariableNode):
            return self.visit_variable_node(node)
        else:
            return self.visit_binary_op_node(node)

    def visit_num_node(self, node):
        if '.' in node.value:
            return float(node.value)
        else:
            return int(node.value)

    def visit_variable_node(self, node):
        value = self.analyzer.symbol_table.get_value(node.value) 
        if value is None:
            return None
        else: 
            if self.analyzer.symbol_table.get_type(node.value) == "INTEGER":
                return int(value)
            else:
                return float(value)

    def visit_binary_op_node(self, node):
        left_val = self.visit_expr_node(node.left)
        right_val = self.visit_expr_node(node.right)

        op = node.token.type
        if op in (LTHAN, GTHAN, EQUAL, NOTEQUAL):
            if op == LTHAN:
                return left_val < right_val
            elif op == GTHAN:
                return left_val > right_val
            elif op == EQUAL:
                return left_val == right_val
            else:
                return left_val != right_val
        
        if op == PLUS:
            return left_val + right_val
        else:
            return left_val - right_val

def main():
    source_code = ""
    if len(sys.argv) != 2:
        source_code = input()
    else:
        filename = sys.argv[1]
        try:
            with open(filename, 'r') as f:
                source_code = f.read()
        except FileNotFoundError:
            print("File not found.")
            sys.exit(1)

    try:
        interpreter = Interpreter(SemanticAnalyzer(Parser(Tokenizer(source_code))))
        interpreter.interpret()
        
        # remove comment to see symbol table
        # print(interpreter.analyzer.symbol_table.table)
    except:
        print("ERROR")
    else:
        print("NO ERROR(S) FOUND")
    
    
if __name__ == '__main__':
    main()    