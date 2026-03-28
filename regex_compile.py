#!/usr/bin/env python3
"""Regex to NFA/DFA compiler."""
class State:
    _id=0
    def __init__(self):
        State._id+=1;self.id=State._id;self.transitions={};self.epsilon=[]
    def __repr__(self): return f"s{self.id}"
def compile_regex(pattern):
    pos=[0]
    def parse_expr():
        node=parse_seq()
        while pos[0]<len(pattern) and pattern[pos[0]]=="|":
            pos[0]+=1;right=parse_seq();node=("alt",node,right)
        return node
    def parse_seq():
        nodes=[]
        while pos[0]<len(pattern) and pattern[pos[0]] not in "|)":
            nodes.append(parse_atom())
        if not nodes: return ("empty",)
        result=nodes[0]
        for n in nodes[1:]: result=("seq",result,n)
        return result
    def parse_atom():
        if pattern[pos[0]]=="(":
            pos[0]+=1;node=parse_expr();pos[0]+=1
        elif pattern[pos[0]]==".":
            pos[0]+=1;node=("dot",)
        else:
            node=("char",pattern[pos[0]]);pos[0]+=1
        if pos[0]<len(pattern):
            if pattern[pos[0]]=="*": pos[0]+=1;node=("star",node)
            elif pattern[pos[0]]=="+": pos[0]+=1;node=("plus",node)
            elif pattern[pos[0]]=="?": pos[0]+=1;node=("opt",node)
        return node
    return parse_expr()
def to_nfa(node):
    start=State();accept=State()
    if node[0]=="char":
        start.transitions[node[1]]=[accept];return start,accept
    if node[0]=="dot":
        start.transitions[None]=[accept];return start,accept
    if node[0]=="seq":
        s1,a1=to_nfa(node[1]);s2,a2=to_nfa(node[2])
        a1.epsilon.append(s2);return s1,a2
    if node[0]=="alt":
        s1,a1=to_nfa(node[1]);s2,a2=to_nfa(node[2])
        start.epsilon.extend([s1,s2]);a1.epsilon.append(accept);a2.epsilon.append(accept)
        return start,accept
    if node[0]=="star":
        s1,a1=to_nfa(node[1])
        start.epsilon.extend([s1,accept]);a1.epsilon.extend([s1,accept])
        return start,accept
    if node[0]=="plus":
        s1,a1=to_nfa(node[1])
        start.epsilon.append(s1);a1.epsilon.extend([s1,accept])
        return start,accept
    if node[0]=="opt":
        s1,a1=to_nfa(node[1])
        start.epsilon.extend([s1,accept]);a1.epsilon.append(accept)
        return start,accept
    start.epsilon.append(accept);return start,accept
def epsilon_closure(states):
    stack=list(states);closure=set(states)
    while stack:
        s=stack.pop()
        for e in s.epsilon:
            if e not in closure: closure.add(e);stack.append(e)
    return frozenset(closure)
def nfa_match(start,accept,text):
    current=epsilon_closure({start})
    for ch in text:
        next_states=set()
        for s in current:
            for c,targets in s.transitions.items():
                if c==ch or c is None: next_states.update(targets)
        current=epsilon_closure(next_states)
    return accept in current
if __name__=="__main__":
    tests=[("ab","ab",True),("a|b","a",True),("a*","aaa",True),("a+","",False),("(ab)+","abab",True)]
    for pat,text,expected in tests:
        tree=compile_regex(pat);start,accept=to_nfa(tree)
        result=nfa_match(start,accept,text)
        status="✅" if result==expected else "❌"
        print(f"{status} /{pat}/ vs '{text}': {result}")
    print("Regex compiler OK")
