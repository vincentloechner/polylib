""" Various input/output functions for PyPolyLib.

The four functions [LBL | Transfo] + [Read | Repr] are defined
"""

import re

from . import _core as pl


def LBLRead(s):
    """
    Parse a symbolic string and constructs the internal LBL.

    Args:
        s (str): String in the format “{(expr1, ...) | constraints}”
                    Variables are lowercase letters (i, j, k, ...).
                    Supported constraints: <=, >=, =, <, >, double inequalities.

    Returns:
        pypolylib_core.LBL: The corresponding C LBL object
    """
    for i, c in enumerate(s):
        if ord(c) > 127:
            raise ValueError(f"non ASCII char {c!r} at position {i} "
                    f"(U+{ord(c):04X})\n")

    s = s.strip()
    if (s.startswith('{') and not s.endswith('}')):
        raise ValueError("The string must begin with ‘{’ and end with '}'")
    if (s.startswith('{')):
        s = s[1:-1]

    if '|' not in s:
        raise ValueError("The separator ‘|’ is missing")
    lhs_str, rhs_str = s.split('|', 1)
    lhs_str = lhs_str.strip()
    rhs_str = rhs_str.strip()

    # multi-character constraints variables
    variables = re.findall(r'[a-zA-Z_][a-zA-Z0-9_]*(?![a-zA-Z0-9_])', s)
    # remove duplicates (but keep order)
    variables = list(dict.fromkeys(variables))
    n = len(variables)

    # Lattice matrix
    lhs_coefficients = _parse_lhs(lhs_str, variables)

    lat_matrix = []
    for coefficients in lhs_coefficients:
        row = [coefficients[v] for v in variables] + [coefficients['cst']]
        lat_matrix.append(row)
    # homogeneous dimension
    lat_matrix.append([0] * n + [1])

    # lat_str = _matrix_to_polylib_string(lat_matrix)
    # lat = pl.matrix_read_from_string(lat_str) # type: ignore
    lat = pl.matrix_read_from_array(lat_matrix) # type: ignore

    # right hand side
    if rhs_str == "<empty>":
        return pl.LBLAlloc(lat, None) # type: ignore

    # Constraints Matrix
    constraints = _parse_constraints(rhs_str, variables)

    # constraints_str = _matrix_to_polylib_string(constraints)
    # cons_mat = pl.matrix_read_from_string(constraints_str) # type: ignore
    cons_mat = pl.matrix_read_from_array(constraints) # type: ignore

    poly = pl.constraints2polyhedron(cons_mat) # type: ignore
    return pl.LBLAlloc(lat, poly) # type: ignore


def LBLRepr(lbl):
    """
    Constructs a string representation of an LBL.
    Ex: {(3i) | 0 <= i <= 5}

    Args:
        node: LBL node (pypolylib_core.LBL)
    """
    parts = []
    node = lbl
    while node is not None:
        P = node.P
        if P is None:
            return(_single_lbl_repr(node.Lat, P))
        while P:
            parts.append(_single_lbl_repr(node.Lat, P))
            P = P.next
        node = node.next
    return " + \\\n" .join(parts)


def _single_lbl_repr(lat, poly):
    """
    Constructs the string representation of a single LBL node.

    Args:
        lat: lattice function (pypolylib_core.Matrix)
        poly: polyhedron (pypolylib_core.Polyhedron)

    Returns:
        str: Symbolic representation, e.g., “{(3i) | i >= 0, i <= 5}”
    """
    nb_out = lat.nbrows - 1      # number of outputs (excluding the homogeneous line)
    nb_vars = lat.nbcolumns - 1  # number of input variables

    # Variable Names : i, j, k, l, ...
    var_names = [chr(ord('i') + v) for v in range(nb_vars)]

    # ── Left side: output expressions ──
    out_exprs = []
    for r in range(nb_out):
        terms = []
        for c in range(nb_vars):
            coef = lat[r, c]
            if coef == 0:
                continue
            v_name = var_names[c]
            if coef == 1:
                terms.append(v_name)
            elif coef == -1:
                terms.append(f"-{v_name}")
            else:
                terms.append(f"{coef}{v_name}")
        cst = lat[r, nb_vars]
        if cst != 0:
            terms.append(str(cst))
        if not terms:
            out_exprs.append("0")
        else:
            expr = terms[0]
            for t in terms[1:]:
                if t.startswith('-'):
                    expr += t
                else:
                    expr += "+" + t
            out_exprs.append(expr)

    lhs = ", ".join(out_exprs)
    # if len(out_exprs) > 1 or True:
    lhs = f"({lhs})"

    # ── Right side: constraints ──
    if poly is None:
        # special string for empty LBLs: "{(_, _) | <empty>}" (2D example)
        return 'LBL("{(' + ', '.join("_" for _ in range(nb_out)) + \
            ') | <empty>}")'

    nb_constraints = poly.nbconstraints
    dim = poly.dimension
    c_mat = poly.constraint

    # Names of the polyhedron's variables
    poly_vars = [chr(ord('i') + v) for v in range(dim)]

    constraints = []
    for r in range(nb_constraints):
        eq_type = c_mat[r, 0]  # 0 = equality, 1 = inequality
        coefficients = [c_mat[r, c+1] for c in range(dim)]
        cst = c_mat[r, dim+1]

        if coefficients == [0]*dim and cst == 1:
            # positivity constraint, don't print.
            continue

        # Construire l'expression : sum(coefficient*var) + cst >= 0
        terms = []
        for c, coef in enumerate(coefficients):
            if coef == 0:
                continue
            v_name = poly_vars[c]
            if coef == 1:
                terms.append(v_name)
            elif coef == -1:
                terms.append(f"-{v_name}")
            else:
                terms.append(f"{coef}{v_name}")

        if eq_type == 0:
            # Equality : expr + cst = 0
            expr = _terms_to_str(terms)
            if cst != 0:
                constraints.append(f"{expr} = {-cst}")
            else:
                constraints.append(f"{expr} = 0")
        else:
            # Inequality: expr + cst >= 0
            # We want to write this in the form a <= var <= b if possible
            non_zero = [(c, coefficients[c]) \
                        for c in range(dim) if coefficients[c] != 0]
            if len(non_zero) == 1:
                c, coef = non_zero[0]
                v_name = poly_vars[c]
                if coef > 0:
                    # coef*var + cst >= 0 -> var >= -cst/coef
                    bound = -cst // coef
                    constraints.append(f"{v_name} >= {bound}")
                else:
                    # coef*var + cst >= 0 -> var <= cst/(-coef)
                    bound = cst // (-coef)
                    constraints.append(f"{v_name} <= {bound}")
            else:
                expr = _terms_to_str(terms)
                if cst > 0:
                    constraints.append(f"{expr} + {cst} >= 0")
                elif cst < 0:
                    constraints.append(f"{expr} - {-cst} >= 0")
                else:
                    constraints.append(f"{expr} >= 0")

    rhs = ", ".join(constraints)
    return 'LBL("{' + lhs + ' | ' + rhs + '}")'


def _terms_to_str(terms):
    """
    Converts a list of terms into a linear expression.

    Args:
        terms (list): List of strings, e.g., [“2i”, “-3j”, “1”]

    Returns:
        str: Linear expression, e.g., “2i-3j+1”
    """
    if not terms:
        return "0"
    expr = terms[0]
    for t in terms[1:]:
        if t.startswith('-'):
            expr += t
        else:
            expr += "+" + t
    return expr


# ──────────────────────────────────────────────────────────────
# Internal parsing functions
# ──────────────────────────────────────────────────────────────

def _parse_linear(expr, variables):
    """
    Parse a linear expression in terms of the given variables.

    Args:
        expr (str): Linear expression, e.g.: “2i+3j-1”
        variables (list): List of variable names, e.g.: [‘i’, ‘j’]

    Returns:
        dict: Coefficients per variable + constant, e.g.:
            {‘i’:2, ‘j’:3, ‘cst’:-1}
    """
    coefficients = {v: 0 for v in variables}
    coefficients['cst'] = 0
    expr = expr.replace(' ', '').replace('-', '+-')
    terms = [t for t in expr.split('+') if t != '']
    for term in terms:
        if term == '' or term == '-':
            continue
        matched = False
        for v in variables:
            m = re.fullmatch(r'([+-]?\d*)' + re.escape(v), term)
            if m:
                c = m.group(1)
                if c in ('', '+'):   c = 1
                elif c == '-':       c = -1
                else:                c = int(c)
                coefficients[v] += c
                matched = True
                break
        if not matched:
            try:
                coefficients['cst'] += int(term)
            except ValueError:
                raise ValueError(f"Misunderstood Term : '{term}' in '{expr}'")
    return coefficients


def _parse_lhs(lhs_str, variables):
    """
    Parses the left-hand side of an LBL: “(expr1, expr2, ...)”.

    Args:
        lhs_str (str): Left-hand side, e.g.: “(i+j)” or “(2i, j+1)”
        variables (list): List of variable names

    Returns:
        list: List of dictionaries containing coefficients, one per output
            expression
    """
    lhs_str = lhs_str.strip()
    if lhs_str.startswith('(') and lhs_str.endswith(')'):
        lhs_str = lhs_str[1:-1]
    lhs_str = lhs_str.strip()
    exprs = [e.strip() for e in lhs_str.split(',')] if lhs_str else []

    return [_parse_linear(e, variables) for e in exprs]


# regex matching the available operators:
OP_PATTERN = re.compile(r"(<=|>=|=|<|>)")

def _parse_constraints(constraints, variables):
    """
    Parse the constraints of an LBL into lines in PolyLib format.

    Supports: >=, <=, =, >, <, multiple constraints (e.g., 0 <= i < 10).
    Each returned row has the form [type, c_v1, ..., c_vn, constant]
    where type=0 for equality and type=1 for inequality (>= 0).

    Args:
        constraints (str): comma separated list of constraints, e.g.,
            “0 <= i <= 10, i = 2j”
        variables (list): List of variable names

    Returns:
        list: List of lists of integers representing the PolyLib constraints
    """
    # at least one row: positivity constraint
    rows = [[1] + [0 for _ in range(len(variables))] + [1]]

    # A user is allowed to write any expression
    # including <>= separators, for example "0 <= i = j < N <= k".
    for c in constraints.split(','):
        if not c:
            # ignore empty constraint
            continue

        parts = [p.strip() for p in OP_PATTERN.split(c)]
        # parts looks like: ['0', '<=', 'x', '<', '10']

        # parts should have at least 3 terms and odd number of terms:
        if len(parts) == 1 or len(parts) % 2 != 1:
            raise ValueError("Invalid constraint: " + c)

        # First term:
        lhs = _parse_linear(parts[0], variables)
        for i in range(1, len(parts), 2):
            # operator and next term:
            op = parts[i]
            rhs = _parse_linear(parts[i+1], variables)

            if "<" in op:
                # "<="
                row = [1] + [rhs[v] - lhs[v] for v in variables] + \
                    [rhs['cst'] - lhs['cst']]
                if op == '<':
                    row[-1] -= 1
                rows.append(row)
            elif ">" in op:
                # ">="
                row = [1] + [lhs[v] - rhs[v] for v in variables] + \
                    [lhs['cst'] - rhs['cst']]
                if op == '>':
                    row[-1] -= 1
                rows.append(row)
            elif op == "=":
                row = [0] + [lhs[v] - rhs[v] for v in variables] + \
                    [lhs['cst'] - rhs['cst']]
                rows.append(row)

            # then to handle the next operator, new lhs = current rhs
            lhs = rhs

    return rows


# # not used anymore, replaced by a clean read from an array.
# def _matrix_to_polylib_string(m):
#     """
#     Constructs a string in PolyLib format for Matrix_Read.

#     Args:
#         # nb_rows (int): Number of rows
#         # nb_cols (int): Number of columns
#         m (list of list of integers): Matrix values, row by row

#     Returns:
#         str: String in PolyLib format, e.g., “2 3\n1 0 0\n0 1 0\n”
#     """
#     if len(m) == 0:
#         return "0 2\n"
#     s = f"{len(m)} {len(m[0])}\n"
#     for row in m:
#         s += " ".join(str(x) for x in row) + "\n"
#     return s

def TransfoRead(s):
    """
    Parse the symbolic string and constructs the internal matrix.

    Args:
        s (str): String in the format “(i,j -> 3i+1, 2i+5j)”

    Returns:
        pypolylib_core.Matrix: The PolyLib transformation matrix
    """
    s = s.strip()
    if s.startswith('(') and s.endswith(')'):
        s = s[1:-1]
    if '->' not in s:
        raise ValueError("'->' is missing from the transformation")

    lhs_str, rhs_str = map(str.strip, s.split('->', 1))

    # Input variables : i, j, k, ...
    variables = [v.strip() for v in lhs_str.split(',')] if lhs_str else []
    n = len(variables)

    # Output expressions
    out_exprs = [e.strip() for e in rhs_str.split(',')] if rhs_str else []

    matrix = []
    for expr in out_exprs:
        coefficients = _parse_linear(expr, variables)

        row = [coefficients[v] for v in variables] + [coefficients['cst']]
        matrix.append(row)
    # homogeneous dimension
    matrix.append([0] * n + [1])

    # mat_str = _matrix_to_polylib_string(matrix)
    # return pl.matrix_read_from_string(mat_str) # type: ignore
    return pl.matrix_read_from_array(matrix) # type: ignore

def TransfoRepr(mat):

    nb_out = mat.nbrows - 1
    nb_vars = mat.nbcolumns - 1
    var_names = [chr(ord('i') + v) for v in range(nb_vars)]

    lhs = ", ".join(var_names)

    out_exprs = []
    for r in range(nb_out):
        terms = []
        for c in range(nb_vars):
            coef = mat[r, c]
            if coef == 0:
                continue
            v_name = var_names[c]
            if coef == 1:    terms.append(v_name)
            elif coef == -1: terms.append(f"-{v_name}")
            else:            terms.append(f"{coef}{v_name}")
        cst = mat[r, nb_vars]
        if cst != 0:
            terms.append(str(cst))
        out_exprs.append(_terms_to_str(terms) if terms else "0")

    rhs = ", ".join(out_exprs)
    return 'Transfo("' + lhs + ' -> ' + rhs + '")'
