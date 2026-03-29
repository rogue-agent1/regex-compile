#!/usr/bin/env python3
"""Regex to NFA/DFA Compiler - Thompson's construction + subset construction."""
import sys

class State:
    _id = 0
    def __init__(self):
        self.id = State._id; State._id += 1
        self.transitions = {}; self.epsilon = []

class NFA:
    def __init__(self, start, accept):
        self.start = start; self.accept = accept

def char_nfa(c):
    s, a = State(), State()
    s.transitions[c] = [a]
    return NFA(s, a)

def concat(a, b):
    a.accept.epsilon.append(b.start)
    return NFA(a.start, b.accept)

def union(a, b):
    s, f = State(), State()
    s.epsilon = [a.start, b.start]
    a.accept.epsilon.append(f); b.accept.epsilon.append(f)
    return NFA(s, f)

def star(a):
    s, f = State(), State()
    s.epsilon = [a.start, f]
    a.accept.epsilon = [a.start, f]
    return NFA(s, f)

def parse_regex(pattern):
    pos = [0]
    def expr():
        t = term()
        while pos[0] < len(pattern) and pattern[pos[0]] == "|":
            pos[0] += 1; t = union(t, term())
        return t
    def term():
        f = factor()
        while pos[0] < len(pattern) and pattern[pos[0]] not in "|)":
            f = concat(f, factor())
        return f
    def factor():
        b = base()
        while pos[0] < len(pattern) and pattern[pos[0]] == "*":
            pos[0] += 1; b = star(b)
        return b
    def base():
        if pos[0] < len(pattern) and pattern[pos[0]] == "(":
            pos[0] += 1; e = expr(); pos[0] += 1; return e
        c = pattern[pos[0]]; pos[0] += 1; return char_nfa(c)
    return expr()

def epsilon_closure(states):
    stack = list(states); result = set(states)
    while stack:
        s = stack.pop()
        for e in s.epsilon:
            if e not in result: result.add(e); stack.append(e)
    return frozenset(result)

def nfa_to_dfa(nfa):
    start = epsilon_closure({nfa.start})
    states = {start: 0}; queue = [start]; trans = {}
    alphabet = set()
    def collect(s, visited=None):
        if visited is None: visited = set()
        if s in visited: return
        visited.add(s)
        for c in s.transitions: alphabet.add(c)
        for e in s.epsilon: collect(e, visited)
        for targets in s.transitions.values():
            for t in targets: collect(t, visited)
    collect(nfa.start)
    while queue:
        current = queue.pop(0)
        for c in alphabet:
            next_states = set()
            for s in current:
                for t in s.transitions.get(c, []):
                    next_states.add(t)
            if next_states:
                closure = epsilon_closure(next_states)
                if closure not in states:
                    states[closure] = len(states); queue.append(closure)
                trans[(states[current], c)] = states[closure]
    accept = {states[s] for s in states if nfa.accept in s}
    return states, trans, accept

def main():
    if len(sys.argv) < 2:
        print("Usage: regex_compile.py <pattern> [test-string]"); sys.exit(1)
    pattern = sys.argv[1]
    State._id = 0
    nfa = parse_regex(pattern)
    states, trans, accept = nfa_to_dfa(nfa)
    print(f"Pattern: {pattern}")
    print(f"DFA states: {len(states)}, Accept: {accept}")
    for (s, c), t in sorted(trans.items()):
        print(f"  δ({s}, {c}) = {t}")
    if len(sys.argv) > 2:
        test = sys.argv[2]; state = 0
        for c in test:
            state = trans.get((state, c), -1)
            if state == -1: break
        print(f"\nTest '{test}': {'✓ Match' if state in accept else '✗ No match'}")

if __name__ == "__main__":
    main()
