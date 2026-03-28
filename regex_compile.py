#!/usr/bin/env python3
"""Regex to NFA compiler (Thompson's construction)."""
import sys
class State:
    _id=0
    def __init__(self,label=None):
        State._id+=1; self.id=State._id; self.label=label; self.out=[]
    def __repr__(self): return f"S{self.id}"
class NFA:
    def __init__(self,start,accept): self.start=start; self.accept=accept
def char_nfa(c):
    s,a=State(),State(); s.label=c; s.out=[a]; return NFA(s,a)
def concat(a,b):
    a.accept.label=b.start.label; a.accept.out=b.start.out; return NFA(a.start,b.accept)
def union(a,b):
    s=State(); s.out=[a.start,b.start]
    ac=State(); a.accept.out=[ac]; b.accept.out=[ac]
    return NFA(s,ac)
def star(a):
    s=State(); ac=State()
    s.out=[a.start,ac]; a.accept.out=[a.start,ac]
    return NFA(s,ac)
def plus(a):
    s=State(); ac=State()
    s.out=[a.start]; a.accept.out=[a.start,ac]
    return NFA(s,ac)
def question(a):
    s=State(); ac=State()
    s.out=[a.start,ac]; a.accept.out=[ac]
    return NFA(s,ac)
def parse(pattern):
    stack=[]; i=0
    while i<len(pattern):
        c=pattern[i]
        if c=='(': stack.append('(')
        elif c==')':
            group=[]
            while stack and stack[-1]!='(':
                group.append(stack.pop())
            if stack: stack.pop()
            if group:
                result=group[-1]
                for g in reversed(group[:-1]): result=concat(result,g)
                stack.append(result)
        elif c=='|':
            stack.append('|')
        elif c=='*': stack.append(star(stack.pop()))
        elif c=='+': stack.append(plus(stack.pop()))
        elif c=='?': stack.append(question(stack.pop()))
        elif c=='.':
            stack.append(char_nfa('.'))
        else:
            stack.append(char_nfa(c))
        i+=1
    # Resolve remaining unions and concats
    result_stack=[]
    for item in stack:
        if item=='|':
            continue  # simplified
        elif isinstance(item,NFA):
            if result_stack and isinstance(result_stack[-1],NFA):
                result_stack.append(concat(result_stack.pop(),item))
            else:
                result_stack.append(item)
    return result_stack[0] if result_stack else char_nfa('')
def epsilon_closure(states):
    stack=list(states); closure=set(states)
    while stack:
        s=stack.pop()
        if s.label is None:
            for o in s.out:
                if o not in closure: closure.add(o); stack.append(o)
    return closure
def match(nfa,text):
    current=epsilon_closure({nfa.start})
    for c in text:
        next_states=set()
        for s in current:
            if s.label==c or s.label=='.':
                for o in s.out: next_states.add(o)
        current=epsilon_closure(next_states)
    return nfa.accept in current
def main():
    if "--demo" in sys.argv:
        tests=[("ab*c","ac",True),("ab*c","abbc",True),("ab*c","ad",False),
               ("a.c","abc",True),("a.c","adc",True),("ab+c","ac",False),("ab+c","abc",True)]
        for pat,text,expected in tests:
            State._id=0; nfa=parse(pat); result=match(nfa,text)
            print(f"{'✓' if result==expected else '✗'} /{pat}/ ~ '{text}' = {result}")
    elif len(sys.argv)>2:
        nfa=parse(sys.argv[1]); print(match(nfa,sys.argv[2]))
if __name__=="__main__": main()
