"""
Exercicios da Avaliacao 2 - Motor Logico
Logica para Computacao - UFN
Prof.: Leandro Ribeiro Fontoura
"""

import sys
sys.path.insert(0, r"C:\Users\arthu\OneDrive\Desktop\Logica")

from motor_logico import check_equivalence, check_argument

SEP = "=" * 70

def titulo(n, descricao):
    print(f"\n{SEP}")
    print(f"  EXERCICIO {n:02d}: {descricao}")
    print(SEP)

# ------------------------------------------------------------------
# Q1 - De Morgan: ~(A & ~B) == ~A | B
# ------------------------------------------------------------------
titulo(1, "De Morgan - nao(A e nao B)")
print("Regra:  ~(A & ~B)  equivale a qual expressao?")
print("Gabarito esperado: ~A | B  (nao A ou B)")
check_equivalence("~(A & ~B)", "~A | B")

# ------------------------------------------------------------------
# Q2 - Contrapositiva: O -> V  ==  ~V -> ~O
# ------------------------------------------------------------------
titulo(2, "Contrapositiva - Modelo sobreajustado")
print("Regra:  O -> V  (sobreajustado implica variancia alta)")
print("Contrapositiva: ~V -> ~O  (variancia nao alta => nao sobreajustado)")
check_equivalence("O -> V", "~V -> ~O")

# ------------------------------------------------------------------
# Q3 - Modus Tollens: G -> D, ~D  |=  ~G
# ------------------------------------------------------------------
titulo(3, "Modus Tollens - Diagnostico medico")
print("P1: G -> D  (alta glicose => diabetes)")
print("P2: ~D      (paciente NAO tem diabetes)")
print("Conclusao: ~G  (exame NAO aponta alta glicose)")
check_argument(["G -> D", "~D"], "~G")

# ------------------------------------------------------------------
# Q4 - Condicional como disjuncao: A -> B  ==  ~A | B
# ------------------------------------------------------------------
titulo(4, "Condicional reescrita com disjuncao e negacao")
print("Regra:  A -> B  equivale a  ~A | B")
check_equivalence("A -> B", "~A | B")

# ------------------------------------------------------------------
# Q5 - Modus Ponens: B -> R, B  |=  R
# ------------------------------------------------------------------
titulo(5, "Modus Ponens - Pipeline de Machine Learning")
print("P1: B -> R  (acuracia baixa => modelo refinado)")
print("P2: B       (acuracia eh baixa)")
print("Conclusao: R  (modelo eh refinado)")
check_argument(["B -> R", "B"], "R")

# ------------------------------------------------------------------
# Q6 - Silogismo Disjuntivo: F | S, ~F  |=  S
# ------------------------------------------------------------------
titulo(6, "Silogismo Disjuntivo - Infraestrutura de nuvem")
print("P1: F | S  (servidor falhou OU banco sobrecarregado)")
print("P2: ~F     (servidor NAO falhou)")
print("Conclusao: S  (banco de dados sobrecarregado)")
check_argument(["F | S", "~F"], "S")

# ------------------------------------------------------------------
# Q7 - Silogismo Hipotetico: N -> V, V -> T  |=  N -> T
# ------------------------------------------------------------------
titulo(7, "Silogismo Hipotetico - Veiculo autonomo")
print("P1: N -> V  (neblina => velocidade reduzida)")
print("P2: V -> T  (velocidade reduzida => tempo aumenta)")
print("Conclusao: N -> T  (neblina => tempo aumenta)")
check_argument(["N -> V", "V -> T"], "N -> T")

# ------------------------------------------------------------------
# Q8 - Distributividade: (P | Q) & (P | R)  ==  P | (Q & R)
# ------------------------------------------------------------------
titulo(8, "Distributividade - Otimizacao de consulta")
print("Simplificando:  (P | Q) & (P | R)  =>  P | (Q & R)")
check_equivalence("(P | Q) & (P | R)", "P | (Q & R)")

# ------------------------------------------------------------------
# Q9 - Exportacao: A -> (B -> C)  ==  (A & B) -> C
# ------------------------------------------------------------------
titulo(9, "Lei de Exportacao/Importacao - Condicoes aninhadas")
print("Regra:  A -> (B -> C)  equivale a  (A & B) -> C")
check_equivalence("A -> (B -> C)", "(A & B) -> C")

# ------------------------------------------------------------------
# Q10 - Absorcao: P | (P & Q)  ==  P
# ------------------------------------------------------------------
titulo(10, "Lei de Absorcao - Regra redundante no chatbot")
print("Simplificando:  P | (P & Q)  =>  P")
check_equivalence("P | (P & Q)", "P")

print(f"\n{SEP}")
print("  FIM DOS 10 EXERCICIOS")
print(SEP)
