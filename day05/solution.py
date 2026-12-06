"""Day 05 solution. Run: python solution.py [sample|input]"""

import sys
from pathlib import Path

# extra import
import math


def part1(lines: list[str]):
    """
    we have n*n*n combinations -> just look through them and after each operation keep a running set of results
    e.g. after the first n ops we have (1,2,3,4,5) -> we use this for the next n operations to add to the running set.
    """
    # just parsing
    line = lines[0]
    ops = []
    in_bracket = False
    curr = ""
    for char in line:
        if char == "[":
            in_bracket = True
        elif char == "]":
            in_bracket = False
            ops.append(curr)
            curr = ""
        else:
            if in_bracket:
                curr += char
    # print(ops)
    # keep a running set of results and go through each operator to add to the set of result each time
    res = set()
    res.add(0) # start from 0
    # execute operation map
    def execute(op:str, input:int):
        res = 0
        if op == "oct":
            # had to look up: https://www.w3schools.com/python/ref_func_oct.asp
            # oct() turns int into octal string e.g. 12 -> "0o14"
            # we can take everything after 0o and turn into int
            res = int(oct(input)[2:])
        elif op == "bksp":
            # quick way is to //10 -> any edge cases?
            # if one digit any number goes to 0 so it should be fine
            res = input // 10
        elif len(op) == 1:
            # we can just * 10 + op
            # when 0 it would just be 0*10+op = op so it works
            res = input * 10 + int(op)
        elif len(op) == 2 and op[0] == "*":
            res = input * int(op[1])
        elif len(op) == 2 and op[0] == "/":
            res = input // int(op[1])
        elif len(op) == 4 and op[1] == "-" and op[2] == ">":
            # turn into str and do str replacement then res = int result
            str_input = str(input)
            replacee = op[0]
            replacer = op[3]
            res = int(str_input.replace(replacee,replacer))
        else:
            # should not happen
            raise Exception(f"unknown operation: {op}")
        # print(op, input, res)
        return res

    for _ in range(3):
        # set is immutable so we need do a set replacement
        new_set = res.copy()
        for ele in (res):
            for op in ops:
                new_set.add(execute(op, ele))
        res = new_set
        print("running set now:", res)
    return sum(res)


def part2(lines: list[str]):
        """
        initial thoughts:
        we could use the length of the running set as our invariant, if it doesn't grow we know that nothing more can be done.
        this just naively/brute-forcely looks at all solutions, with the constraint we don't add if res > 9999
        worst case time complexity:  ??? O(n^w) where w is the number of loops, upper bound of w i can think of is log2(9999)
        where we *2 all the way from 1 to >9999.
        space complexity is O(1) lol since the max number of eleemnts in our running set is just 10000 (all nums up to 9999)

        Can we do better? find ways to prune i guess?
        like if we know that from 143 we pass through all ops, the answers are results all in running set we can prune 143
        and we only look at fresh/new values that result from ops?
        """
        # just parsing
        line = lines[0]
        ops = []
        in_bracket = False
        curr = ""
        for char in line:
            if char == "[":
                in_bracket = True
            elif char == "]":
                in_bracket = False
                ops.append(curr)
                curr = ""
            else:
                if in_bracket:
                    curr += char
        # print(ops)
        
        # execute operation map
        # CHANGE HERE: we only allow digits up to 4 for result if not return input
        def execute(op:str, input:int):
            res = 0
            if op == "oct":
                # had to look up: https://www.w3schools.com/python/ref_func_oct.asp
                # oct() turns int into octal string e.g. 12 -> "0o14"
                # we can take everything after 0o and turn into int
                res = int(oct(input)[2:])
            elif op == "bksp":
                # quick way is to //10 -> any edge cases?
                # if one digit any number goes to 0 so it should be fine
                res = input // 10
            elif len(op) == 1:
                # we can just * 10 + op
                # when 0 it would just be 0*10+op = op so it works
                res = input * 10 + int(op)
            elif len(op) == 2 and op[0] == "*":
                res = input * int(op[1])
            elif len(op) == 2 and op[0] == "/":
                res = input // int(op[1])
            elif len(op) == 4 and op[1] == "-" and op[2] == ">":
                # turn into str and do str replacement then res = int result
                str_input = str(input)
                replacee = op[0]
                replacer = op[3]
                res = int(str_input.replace(replacee,replacer))
            else:
                # should not happen
                raise Exception(f"unknown operation: {op}")
            # print(op, input, res)
            # NEW: check if 4 digits or less, if not we return input
            if res > 9999:
                return input
            else:
                return res

        # main logic loop
        # keep a running set of results and go through each operator to add to the set of result each time
        res = set()
        frontier = set() # keeps set of new values we see after each iter of passing all values thru all ops
        frontier.add(0) # start from 0
        prev_res_len = 0
        curr_res_len = 1
        while prev_res_len < curr_res_len:
            # set is immutable so we need do a set replacement
            prev_res_len = curr_res_len # new prev is curr
            new_set = frontier.copy() # start from all new vals from prev iter
            for ele in (frontier):
                for op in ops:
                    new_set.add(execute(op, ele))
            # at this pt we MAY have some new values, some repeat values in res
            frontier = new_set.difference(res) # all new values not seen in res before
            res = res.union(new_set) # update res
            curr_res_len = len(res) # update curr_res_len
            print("prev res len:", prev_res_len, "new res len:", curr_res_len)
        return sum(res)


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "input"
    path = Path(__file__).parent / ("sample.txt" if mode.startswith("s") else "input.txt")
    lines = path.read_text().strip().splitlines()

    try:
        print(f"part1 ({path.name}):", part1(lines))
    except NotImplementedError as e:
        print(f"part1 skipped: {e}")
    try:
        print(f"part2 ({path.name}):", part2(lines))
    except NotImplementedError as e:
        print(f"part2 skipped: {e}")


def test_octal():
    print(oct(445))
    print(oct(445)[2:])

if __name__ == "__main__":
    # test_octal()
    main()
