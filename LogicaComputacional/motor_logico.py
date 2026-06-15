"""
Modulos:
  A - Interpretador de Expressoes (AST + Parser recursivo descendente)
  B - Provador de Equivalencia por Tabela-Verdade
  C - Motor de Inferencia (Validador de Argumentos)
"""

import itertools
import re
from abc import ABC, abstractmethod
from typing import Dict, List, Set, Tuple


# ================================================================
# MODULO A: Interpretador de Expressoes (Arvore de Sintaxe Abstrata)
# ================================================================

class Expr(ABC):
    @abstractmethod
    def evaluate(self, env: Dict[str, bool]) -> bool:
        pass

    @abstractmethod
    def variables(self) -> Set[str]:
        pass

    @abstractmethod
    def __str__(self) -> str:
        pass


class Var(Expr):
    def __init__(self, name: str):
        self.name = name

    def evaluate(self, env):
        if self.name not in env:
            raise ValueError(f"Variavel '{self.name}' nao definida no ambiente.")
        return env[self.name]

    def variables(self):
        return {self.name}

    def __str__(self):
        return self.name


class Not(Expr):
    def __init__(self, operand: Expr):
        self.operand = operand

    def evaluate(self, env):
        return not self.operand.evaluate(env)

    def variables(self):
        return self.operand.variables()

    def __str__(self):
        inner = str(self.operand)
        if isinstance(self.operand, Var):
            return f"~{inner}"
        return f"~({inner})"


class And(Expr):
    def __init__(self, left: Expr, right: Expr):
        self.left = left
        self.right = right

    def evaluate(self, env):
        return self.left.evaluate(env) and self.right.evaluate(env)

    def variables(self):
        return self.left.variables() | self.right.variables()

    def __str__(self):
        return f"({self.left} & {self.right})"


class Or(Expr):
    def __init__(self, left: Expr, right: Expr):
        self.left = left
        self.right = right

    def evaluate(self, env):
        return self.left.evaluate(env) or self.right.evaluate(env)

    def variables(self):
        return self.left.variables() | self.right.variables()

    def __str__(self):
        return f"({self.left} | {self.right})"


class Implies(Expr):
    """P -> Q  eh equivalente a  ~P | Q"""
    def __init__(self, left: Expr, right: Expr):
        self.left = left
        self.right = right

    def evaluate(self, env):
        return (not self.left.evaluate(env)) or self.right.evaluate(env)

    def variables(self):
        return self.left.variables() | self.right.variables()

    def __str__(self):
        return f"({self.left} -> {self.right})"


class Biconditional(Expr):
    """P <-> Q  eh equivalente a  (P -> Q) & (Q -> P)"""
    def __init__(self, left: Expr, right: Expr):
        self.left = left
        self.right = right

    def evaluate(self, env):
        return self.left.evaluate(env) == self.right.evaluate(env)

    def variables(self):
        return self.left.variables() | self.right.variables()

    def __str__(self):
        return f"({self.left} <-> {self.right})"


# ----------------------------------------------------------------
# Tokenizador
# ----------------------------------------------------------------

_TOKEN_PATTERNS = [
    ("BICONDITIONAL", r"<->"),
    ("IMPLIES",       r"->"),
    ("NOT",           r"~|not\b"),
    ("AND",           r"&|and\b"),
    ("OR",            r"\||or\b"),
    ("LPAREN",        r"\("),
    ("RPAREN",        r"\)"),
    ("VAR",           r"[A-Za-z]\w*"),
    ("SKIP",          r"\s+"),
]

def _tokenize(text: str) -> List[Tuple[str, str]]:
    tokens = []
    pos = 0
    while pos < len(text):
        matched = False
        for token_type, pattern in _TOKEN_PATTERNS:
            m = re.match(pattern, text[pos:], re.IGNORECASE)
            if m:
                if token_type != "SKIP":
                    tokens.append((token_type, m.group()))
                pos += len(m.group())
                matched = True
                break
        if not matched:
            raise ValueError(f"Caractere invalido: '{text[pos]}' na posicao {pos}")
    return tokens


# ----------------------------------------------------------------
# Parser Recursivo Descendente
# Gramatica (precedencia crescente):
#   expr          ::= biconditional
#   biconditional ::= implication ('<->' implication)*
#   implication   ::= disjunction ('->' disjunction)*   [assoc. direita]
#   disjunction   ::= conjunction ('|' conjunction)*
#   conjunction   ::= negation ('&' negation)*
#   negation      ::= '~' negation | atom
#   atom          ::= '(' expr ')' | VAR
# ----------------------------------------------------------------

class _Parser:
    def __init__(self, tokens: List[Tuple[str, str]]):
        self.tokens = tokens
        self.pos = 0

    def _peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def _consume(self, expected: str = None):
        if self.pos >= len(self.tokens):
            raise SyntaxError("Expressao incompleta.")
        tok = self.tokens[self.pos]
        if expected and tok[0] != expected:
            raise SyntaxError(f"Esperado '{expected}', obtido '{tok[1]}'.")
        self.pos += 1
        return tok

    def parse(self) -> Expr:
        expr = self._parse_biconditional()
        if self.pos < len(self.tokens):
            raise SyntaxError(f"Token inesperado: '{self.tokens[self.pos][1]}'")
        return expr

    def _parse_biconditional(self) -> Expr:
        left = self._parse_implies()
        while self._peek() and self._peek()[0] == "BICONDITIONAL":
            self._consume("BICONDITIONAL")
            right = self._parse_implies()
            left = Biconditional(left, right)
        return left

    def _parse_implies(self) -> Expr:
        left = self._parse_or()
        if self._peek() and self._peek()[0] == "IMPLIES":
            self._consume("IMPLIES")
            right = self._parse_implies()   # associatividade direita
            return Implies(left, right)
        return left

    def _parse_or(self) -> Expr:
        left = self._parse_and()
        while self._peek() and self._peek()[0] == "OR":
            self._consume("OR")
            right = self._parse_and()
            left = Or(left, right)
        return left

    def _parse_and(self) -> Expr:
        left = self._parse_not()
        while self._peek() and self._peek()[0] == "AND":
            self._consume("AND")
            right = self._parse_not()
            left = And(left, right)
        return left

    def _parse_not(self) -> Expr:
        if self._peek() and self._peek()[0] == "NOT":
            self._consume("NOT")
            operand = self._parse_not()
            return Not(operand)
        return self._parse_atom()

    def _parse_atom(self) -> Expr:
        tok = self._peek()
        if tok is None:
            raise SyntaxError("Expressao incompleta: esperado valor ou '('.")
        if tok[0] == "VAR":
            self._consume("VAR")
            return Var(tok[1])
        if tok[0] == "LPAREN":
            self._consume("LPAREN")
            expr = self._parse_biconditional()
            self._consume("RPAREN")
            return expr
        raise SyntaxError(f"Token inesperado: '{tok[1]}' (esperado variavel ou '(').")


def parse_expression(text: str) -> Expr:
    """Converte string logica em arvore AST. Lanca ValueError em caso de erro."""
    try:
        tokens = _tokenize(text.strip())
        if not tokens:
            raise ValueError("Expressao vazia.")
        parser = _Parser(tokens)
        return parser.parse()
    except (ValueError, SyntaxError, IndexError) as e:
        raise ValueError(f"Erro de sintaxe em '{text}': {e}")


# ================================================================
# MODULO B: Provador de Equivalencia por Tabela-Verdade
# ================================================================

def _fmt(val: bool) -> str:
    return "V" if val else "F"


def print_truth_table(expr_str: str) -> None:
    """Gera e exibe a tabela-verdade de uma expressao."""
    expr = parse_expression(expr_str)
    vars_sorted = sorted(expr.variables())
    n = len(vars_sorted)

    COL = 5
    result_label = expr_str
    result_width = max(len(result_label), COL)

    sep = "-+-".join("-" * COL for _ in vars_sorted)
    sep += "-+-" + "-" * result_width

    print(f"\n{'=' * (len(sep))}")
    print("TABELA-VERDADE")
    print(f"Expressao: {expr_str}")
    print("=" * len(sep))

    header = " | ".join(v.center(COL) for v in vars_sorted)
    header += " | " + result_label.center(result_width)
    print(header)
    print(sep)

    for combo in itertools.product([True, False], repeat=n):
        env = dict(zip(vars_sorted, combo))
        result = expr.evaluate(env)
        row = " | ".join(_fmt(v).center(COL) for v in combo)
        row += " | " + _fmt(result).center(result_width)
        print(row)

    print(sep)


def check_equivalence(expr1_str: str, expr2_str: str) -> bool:
    """
    Compara duas expressoes por tabela-verdade.
    Exibe a tabela formatada e retorna True se equivalentes.
    """
    expr1 = parse_expression(expr1_str)
    expr2 = parse_expression(expr2_str)

    all_vars = sorted(expr1.variables() | expr2.variables())
    n = len(all_vars)

    COL = 5
    w1 = max(len(expr1_str), COL)
    w2 = max(len(expr2_str), COL)

    sep_parts = ["-" * COL] * n + ["-" * w1, "-" * w2]
    sep = "-+-".join(sep_parts)

    print(f"\n{'=' * len(sep)}")
    print("VERIFICADOR DE EQUIVALENCIA LOGICA")
    print(f"Expressao 1 : {expr1_str}")
    print(f"Expressao 2 : {expr2_str}")
    print("=" * len(sep))

    header = " | ".join(v.center(COL) for v in all_vars)
    header += " | " + expr1_str.center(w1) + " | " + expr2_str.center(w2)
    print(header)
    print(sep)

    equivalent = True
    for combo in itertools.product([True, False], repeat=n):
        env = dict(zip(all_vars, combo))
        r1 = expr1.evaluate(env)
        r2 = expr2.evaluate(env)
        if r1 != r2:
            equivalent = False

        row = " | ".join(_fmt(v).center(COL) for v in combo)
        row += " | " + _fmt(r1).center(w1) + " | " + _fmt(r2).center(w2)
        print(row)

    print(sep)

    if equivalent:
        print("\n>>> As expressoes sao LOGICAMENTE EQUIVALENTES. <<<")
    else:
        print("\n>>> As expressoes NAO sao logicamente equivalentes. <<<")

    return equivalent


# ================================================================
# MODULO C: Motor de Inferencia (Validador de Argumentos)
# ================================================================

def check_argument(premises_str: List[str], conclusion_str: str) -> bool:
    """
    Verifica se o argumento (premissas => conclusao) eh valido.
    Argumento valido: toda linha onde TODAS premissas sao V => conclusao tambem eh V.
    """
    premises = [parse_expression(p) for p in premises_str]
    conclusion = parse_expression(conclusion_str)

    all_vars: Set[str] = set()
    for p in premises:
        all_vars |= p.variables()
    all_vars |= conclusion.variables()
    all_vars_sorted = sorted(all_vars)
    n = len(all_vars_sorted)

    COL = 5
    prem_labels = [f"P{i+1}: {s}" for i, s in enumerate(premises_str)]
    conc_label  = f"C: {conclusion_str}"
    prem_widths = [max(len(lbl), COL) for lbl in prem_labels]
    conc_width  = max(len(conc_label), COL)

    all_labels  = list(all_vars_sorted) + prem_labels + [conc_label]
    all_widths  = [COL] * n + prem_widths + [conc_width]

    sep = "-+-".join("-" * w for w in all_widths)

    print(f"\n{'=' * len(sep)}")
    print("MOTOR DE INFERENCIA")
    print("Premissas:")
    for i, s in enumerate(premises_str, 1):
        print(f"  P{i}: {s}")
    print(f"Conclusao: {conclusion_str}")
    print("=" * len(sep))

    header = " | ".join(lbl.center(w) for lbl, w in zip(all_labels, all_widths))
    print(header)
    print(sep)

    valid = True
    for combo in itertools.product([True, False], repeat=n):
        env = dict(zip(all_vars_sorted, combo))
        prem_vals = [p.evaluate(env) for p in premises]
        conc_val  = conclusion.evaluate(env)

        if all(prem_vals) and not conc_val:
            valid = False

        vals = list(combo) + prem_vals + [conc_val]
        row = " | ".join(_fmt(v).center(w) for v, w in zip(vals, all_widths))
        print(row)

    print(sep)

    if valid:
        print("\n>>> Argumento VALIDO (deducao legitima). <<<")
    else:
        print("\n>>> Argumento INVALIDO (falacia logica). <<<")

    return valid


# ================================================================
# DEMONSTRACOES: 10 exercicios classicos
# ================================================================

def run_demos() -> None:
    print("\n" + "#" * 65)
    print("#  DEMONSTRACOES: 10 EXERCICIOS CLASSICOS                       #")
    print("#" * 65)

    # ---- Equivalencias ----
    equivalencias = [
        ("De Morgan (conjuncao)",   "~(P & Q)",      "~P | ~Q"),
        ("De Morgan (disjuncao)",   "~(P | Q)",      "~P & ~Q"),
        ("Contrapositiva",          "P -> Q",         "~Q -> ~P"),
        ("Absorcao (disjuncao)",    "P | (P & Q)",   "P"),
        ("Absorcao (conjuncao)",    "P & (P | Q)",   "P"),
        ("Dupla negacao",           "~~P",            "P"),
        ("Implicacao como disjuncao", "P -> Q",      "~P | Q"),
        ("Bicondicional",           "P <-> Q",        "(P -> Q) & (Q -> P)"),
    ]

    for nome, e1, e2 in equivalencias:
        print(f"\n--- {nome} ---")
        check_equivalence(e1, e2)
        input("Pressione ENTER para continuar...")

    # ---- Inferencias ----
    inferencias = [
        ("Modus Ponens",
         ["P", "P -> Q"],
         "Q"),
        ("Modus Tollens",
         ["~Q", "P -> Q"],
         "~P"),
        ("Silogismo Hipotetico",
         ["P -> Q", "Q -> R"],
         "P -> R"),
        ("Silogismo Disjuntivo",
         ["P | Q", "~P"],
         "Q"),
        ("Adicao",
         ["P"],
         "P | Q"),
        ("Simplificacao",
         ["P & Q"],
         "P"),
        ("Conjuncao",
         ["P", "Q"],
         "P & Q"),
    ]

    for nome, premissas, conclusao in inferencias:
        print(f"\n--- {nome} ---")
        check_argument(premissas, conclusao)
        input("Pressione ENTER para continuar...")


# ================================================================
# INTERFACE INTERATIVA
# ================================================================

def _menu_tabela():
    expr = input("\nDigite a expressao logica: ").strip()
    try:
        print_truth_table(expr)
    except ValueError as e:
        print(f"\n[ERRO] {e}")


def _menu_equivalencia():
    e1 = input("\nExpressao 1: ").strip()
    e2 = input("Expressao 2: ").strip()
    try:
        check_equivalence(e1, e2)
    except ValueError as e:
        print(f"\n[ERRO] {e}")


def _menu_inferencia():
    print("\nDigite as premissas (linha vazia para finalizar):")
    premissas = []
    while True:
        p = input(f"  Premissa {len(premissas) + 1}: ").strip()
        if not p:
            break
        premissas.append(p)
    if not premissas:
        print("[ERRO] Nenhuma premissa informada.")
        return
    conclusao = input("Conclusao: ").strip()
    try:
        check_argument(premissas, conclusao)
    except ValueError as e:
        print(f"\n[ERRO] {e}")


def main():
    print("=" * 60)
    print("   MOTOR LOGICO EM PYTHON")
    print("   Logica para Computacao - UFN")
    print("=" * 60)
    print("""
Conectivos suportados:
  ~  ou  not    Negacao        (ex: ~P)
  &  ou  and    Conjuncao      (ex: P & Q)
  |  ou  or     Disjuncao      (ex: P | Q)
  ->            Condicional    (ex: P -> Q)
  <->           Bicondicional  (ex: P <-> Q)
  ( )           Parenteses para agrupamento
""")

    opcoes = {
        "1": ("Gerar tabela-verdade",       _menu_tabela),
        "2": ("Verificar equivalencia",     _menu_equivalencia),
        "3": ("Motor de inferencia",        _menu_inferencia),
        "4": ("Rodar 10 exercicios demo",   run_demos),
        "0": ("Sair",                       None),
    }

    while True:
        print("\n" + "-" * 40)
        for k, (desc, _) in opcoes.items():
            print(f"  {k}. {desc}")
        print("-" * 40)
        escolha = input("Opcao: ").strip()

        if escolha == "0":
            print("Encerrando motor logico.")
            break
        if escolha in opcoes:
            _, fn = opcoes[escolha]
            if fn:
                fn()
        else:
            print("[ERRO] Opcao invalida.")


if __name__ == "__main__":
    main()
