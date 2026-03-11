#!/usr/bin/env python3
"""Regex to NFA compiler (Thompson's construction) — zero deps."""
class State:
    def __init__(self,label=None):self.label=label;self.out=[];self.out2=[]
def compile_regex(pattern):
    """Compile regex to NFA using Thompson's construction."""
    stack=[]
    for c in pattern:
        if c=='|':
            b=stack.pop();a=stack.pop()
            s=State();e=State()
            s.out=[a[0]];s.out2=[b[0]]
            a[1].out=[e];b[1].out=[e]
            stack.append((s,e))
        elif c=='*':
            a=stack.pop();s=State();e=State()
            s.out=[a[0]];s.out2=[e]
            a[1].out=[a[0]];a[1].out2=[e]
            stack.append((s,e))
        elif c=='.':
            b=stack.pop();a=stack.pop()
            a[1].out=[b[0]]
            stack.append((a[0],b[1]))
        else:
            s=State(c);e=State()
            s.out=[e]
            stack.append((s,e))
    return stack[0] if stack else None
def match(nfa,text):
    if not nfa:return False
    start,accept=nfa
    def epsilon_close(states):
        stack=list(states);visited=set(stack)
        while stack:
            s=stack.pop()
            for n in s.out+s.out2:
                if n not in visited and n.label is None:visited.add(n);stack.append(n)
        return visited
    current=epsilon_close({start})
    for c in text:
        next_s=set()
        for s in current:
            if s.label==c:next_s.update(s.out)
        current=epsilon_close(next_s)
    return accept in current
def test():
    # "ab.c." matches "abc"
    nfa=compile_regex("ab.c.")
    assert match(nfa,"abc")
    # "ab|" matches "a" or "b"
    nfa2=compile_regex("ab|")
    assert match(nfa2,"a");assert match(nfa2,"b");assert not match(nfa2,"c")
    print("Regex compiler tests passed!")
if __name__=="__main__":test()
