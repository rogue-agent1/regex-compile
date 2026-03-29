#!/usr/bin/env python3
"""Regex compiler to NFA. Zero dependencies."""
import sys

class State:
    def __init__(self, label=None):
        self.label = label
        self.transitions = {}  # char -> [State]
        self.epsilon = []      # epsilon transitions
        self.accepting = False

class NFA:
    def __init__(self, start, end):
        self.start = start; self.end = end; end.accepting = True

    def match(self, text):
        current = self._epsilon_closure({self.start})
        for ch in text:
            next_states = set()
            for state in current:
                for s in state.transitions.get(ch, []):
                    next_states.add(s)
                for s in state.transitions.get(".", []):
                    next_states.add(s)
            current = self._epsilon_closure(next_states)
        return any(s.accepting for s in current)

    def _epsilon_closure(self, states):
        stack = list(states)
        closure = set(states)
        while stack:
            s = stack.pop()
            for next_s in s.epsilon:
                if next_s not in closure:
                    closure.add(next_s)
                    stack.append(next_s)
        return closure

def compile(pattern):
    tokens = _tokenize(pattern)
    pos = [0]
    nfa = _parse_expr(tokens, pos)
    return nfa

def _tokenize(pattern):
    tokens = []
    i = 0
    while i < len(pattern):
        if pattern[i] == '\\' and i+1 < len(pattern):
            tokens.append(("CHAR", pattern[i+1])); i += 2
        elif pattern[i] in "()|*+?.":
            tokens.append(("META", pattern[i])); i += 1
        else:
            tokens.append(("CHAR", pattern[i])); i += 1
    return tokens

def _parse_expr(tokens, pos):
    left = _parse_seq(tokens, pos)
    while pos[0] < len(tokens) and tokens[pos[0]] == ("META", "|"):
        pos[0] += 1
        right = _parse_seq(tokens, pos)
        left = _alt(left, right)
    return left

def _parse_seq(tokens, pos):
    parts = []
    while pos[0] < len(tokens) and tokens[pos[0]] not in [("META","|"),("META",")")]:
        parts.append(_parse_atom(tokens, pos))
    if not parts:
        s = State(); return NFA(s, s)
    result = parts[0]
    for p in parts[1:]:
        result = _concat(result, p)
    return result

def _parse_atom(tokens, pos):
    if pos[0] >= len(tokens):
        s = State(); return NFA(s, s)
    tok = tokens[pos[0]]
    if tok == ("META", "("):
        pos[0] += 1
        nfa = _parse_expr(tokens, pos)
        if pos[0] < len(tokens) and tokens[pos[0]] == ("META", ")"):
            pos[0] += 1
    elif tok == ("META", "."):
        pos[0] += 1
        s, e = State(), State()
        s.transitions["."] = [e]
        nfa = NFA(s, e)
    elif tok[0] == "CHAR":
        pos[0] += 1
        s, e = State(), State()
        s.transitions[tok[1]] = [e]
        nfa = NFA(s, e)
    else:
        pos[0] += 1
        s = State(); return NFA(s, s)
    # Quantifiers
    while pos[0] < len(tokens):
        if tokens[pos[0]] == ("META", "*"):
            pos[0] += 1; nfa = _star(nfa)
        elif tokens[pos[0]] == ("META", "+"):
            pos[0] += 1; nfa = _plus(nfa)
        elif tokens[pos[0]] == ("META", "?"):
            pos[0] += 1; nfa = _optional(nfa)
        else: break
    return nfa

def _concat(a, b):
    a.end.accepting = False
    a.end.epsilon.append(b.start)
    return NFA(a.start, b.end)

def _alt(a, b):
    s, e = State(), State()
    s.epsilon.extend([a.start, b.start])
    a.end.accepting = False; a.end.epsilon.append(e)
    b.end.accepting = False; b.end.epsilon.append(e)
    return NFA(s, e)

def _star(a):
    s, e = State(), State()
    s.epsilon.extend([a.start, e])
    a.end.accepting = False
    a.end.epsilon.extend([a.start, e])
    return NFA(s, e)

def _plus(a):
    s, e = State(), State()
    s.epsilon.append(a.start)
    a.end.accepting = False
    a.end.epsilon.extend([a.start, e])
    return NFA(s, e)

def _optional(a):
    s, e = State(), State()
    s.epsilon.extend([a.start, e])
    a.end.accepting = False; a.end.epsilon.append(e)
    return NFA(s, e)

def match(pattern, text):
    return compile(pattern).match(text)

if __name__ == "__main__":
    pattern = sys.argv[1] if len(sys.argv) > 1 else "ab*c"
    text = sys.argv[2] if len(sys.argv) > 2 else "abbc"
    print(f"/{pattern}/ matches \"{text}\": {match(pattern, text)}")
