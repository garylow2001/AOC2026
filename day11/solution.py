import sys
from pathlib import Path


def part1(lines: list[str]):
    """
    initial thoughts:
    basic evaluator, all of it follow same shape:
    after splitting by space,
    elements 0 and 1 are acc and =
    elements 2,3,4 are the expression A +/- B to evaluate
    if line has more than 5 elements there is an "if" condition
    element 5 is "if" element 6,7,8 is the expression acc >/< C
    order of evaluation:
    1. evaluate if condition first
    2. evaluate expression
    3. store it back to acc
    """
    acc = 2026

    def exp_evaluation(expression):
        if expression == "acc":
            return acc
        elif expression[0] == "-":
            positive_exp = int(expression[1:])
            return -positive_exp
        else:
            return int(expression)
        
    for line in lines:
        l_split = line.split(" ")
        first_exp, op, second_exp = l_split[2], l_split[3], l_split[4]
        is_if_condition = len(l_split) > 5
        if is_if_condition:
            if_condition_evaluation = None
            if_first_exp, if_op, if_second_exp = l_split[6], l_split[7], l_split[8]
            if if_op == "<":
                if_condition_evaluation = exp_evaluation(if_first_exp) < exp_evaluation(if_second_exp)
            elif if_op == ">":
                if_condition_evaluation = exp_evaluation(if_first_exp) > exp_evaluation(if_second_exp)
            else:
                raise Exception("unidentified if op")
            if not if_condition_evaluation:
                continue
        # at this point either no if condition, or if condition is true so we evaluate
        result = None
        if op == "+":
            result = exp_evaluation(first_exp) + exp_evaluation(second_exp)
            acc = result
        elif op == "-":
            result = exp_evaluation(first_exp) - exp_evaluation(second_exp)
            acc = result
        else:
            raise Exception("unidentified if op")

    return acc
        




def part2(lines: list[str]):
    """
    initial thoughts:
    soln1: 
    we can use a tree -> every basic expression without if condition can be flattened into one node
    like x + 4 -> x -3 -> x -1 -> x + 1 == x + 1 node (we should just store the value 1 into the node)
    then if there is an if condition it splits the binary tree into condition T/F
    this will mean WLOG left node will be the T condition: like "A if x < B" and right node is  "C if x >= B" / "C if x > B-1"
    at each step we evaluate all curr leaf nodes and what will happen is:
    x will be bounded by a lower and upper bound eventually like "A if L < x < U"
    and if we can have a valid bound after next evaluation of node we can branch off from that node.
    we cant branch if like 2023 < x < 2024 and the next condition expects x < 2022.

    once we reach the end then we expand out all the leaf nodes and we get the range of solutions.

    soln2:
    we can create an "inverse mapping" for each line.
    we start with 2026 and a result set {2026}
    for every line we grow the result set
    if there is no if condition the result set will be same length: e.g. x=x-3 -> acc=2026+3 = 2029
    if there is an if condition: like acc = 4769 - acc if acc < 2385 with res {2385}
    2 scenarios:
    acc (2385) = 4769 - x where x < 2385    ->  x = 2384 (which is <2385 so TRUE)
    OR
    acc (2385) = x, !(x < 2385)== x >= 2385       [skip the initial expression but we check if IF cond]
    both statements can be true and thats how we expand result set

    i favour solution 2 as i dont have to handle a complicated tree logic


    after first iteration:
    it evaluates 80+ lines in minutes, then each subsequent line after takes minutes long, painfully slow. we need to optimise.
    alot of elements end up forming a sequence anyways and we can perform operations (+/- and </>) over a sequence,
    so what if we consider using an interval [start,end] instead?
    1. if unconditional: I -> f-1(I) exactly one-to-one, f-1 is the inverse function we use (evaluate_expression_inverse)
    2. conditional true: I -> f-1(I) ^ true_region (less than, greater than X), this may eliminate/shrink the interval
    3. conditional false: I -> I ^ false_region, this may also eliminate/shrink the interval
    then we can merge intervals as we go to make it compact
    """
    res = [[2026,2026]] # inclusive interval

    def expression_to_int(exp):
        if isinstance(exp, int):
            return exp
        if exp[0] == "-":
            return -int(exp[1:])
        else:
            return int(exp)
        
    def evaluate_expression_inverse(exp1, op, exp2, curr: list[int]) -> list[int]:
        # this is done BEFORE if condition, if condition then tells us if we accept this into current res set
        # generally: curr = exp1 op exp2    e.g. acc (2026) = acc + 3 -> acc = 2026 - 3 = 2023
        # if its curr = exp1 + exp2 -> exp1/exp2 = curr - exp2/exp1 (depending which is acc)
        # if its curr = exp1 - exp2 -> exp1=acc: acc = curr + exp2, exp2=acc: acc = exp1 - curr
        if op == "+":
            lo, hi = curr
            lo_map = expression_to_int(lo) - expression_to_int(exp2) if exp1 == "acc" else expression_to_int(lo) - expression_to_int(exp1)
            hi_map = expression_to_int(hi) - expression_to_int(exp2) if exp1 == "acc" else expression_to_int(hi) - expression_to_int(exp1)
            # print("EVALUATION", exp1, op, exp2, curr, res)
            return [lo_map, hi_map] if lo_map < hi_map else [hi_map, lo_map]
        elif op == "-":
            lo, hi = curr
            lo_map = expression_to_int(lo) + expression_to_int(exp2) if exp1 == "acc" else expression_to_int(exp1) - expression_to_int(lo)
            hi_map = expression_to_int(hi) + expression_to_int(exp2) if exp1 == "acc" else expression_to_int(exp1) - expression_to_int(hi)
            # print("EVALUATION", exp1, op, exp2, curr, res)
            return [lo_map, hi_map] if lo_map < hi_map else [hi_map, lo_map]
        else:
            raise Exception(f"invalid operator {op}")

    def evaluate_true_condition(exp1, op, exp2, evaluated: list[int]) -> list[int]:
        # acc (evaluated) = x, if acc op exp2
        # we just need to replace acc and see if the expression holds up
        # NOTE: with the interval changes, we take evaluated_interval ^ true_region
        if exp1 == "acc":
            if op == "<":
                lo, hi = evaluated
                # (1) lo < X and hi < X, (2) lo < X but hi > X, (3) X < lo
                # [2000,3000], 2500 -> [2000,2499]
                x = expression_to_int(exp2)
                if lo < x and hi < x:
                    return [lo, hi]
                elif lo < x:
                    return [lo, x-1]
                else:
                    return []
            if op == ">":
                lo, hi = evaluated
                # (1) lo > X and hi > X, (2) hi > X but X > lo, (3) X > hi
                # [2000,3000], 2500 -> [2501,3000]
                x = expression_to_int(exp2)
                if lo > x and hi > x:
                    return [lo, hi]
                elif hi > x:
                    return [x+1, hi]
                else:
                    return []
            else:
                raise Exception(f"invalid op {op}")
        else:
            raise Exception("expected exp1 to be acc")


    def evaluate_false_condition(exp1, op, exp2, curr: list[int]) -> list[int]:
        # if its acc(curr) < exp2: we need check that thats FALSE
        # e.g. acc = 4769 - acc if acc < 2385   -> skip the "4769 - acc", just evaluate acc(curr) < 2385 not TRUE
        # NOTE: with the interval changes, we take curr_interval ^ true_region
        if exp1 == "acc":
            if op == "<":
                lo, hi = curr
                # acc < exp2    -> we need acc >= exp2
                # (1) lo >= X and hi >= X, (2) hi >= X but X > lo, (3) X > hi
                x = expression_to_int(exp2)
                if lo >= x and hi >= x:
                    return [lo, hi]
                elif hi >= x:
                    return [x, hi]
                else:
                    return []
            if op == ">":
                lo, hi = curr
                # acc > exp2    -> we need acc <= exp2
                x = expression_to_int(exp2)
                if lo <= x and hi <= x:
                    return [lo, hi]
                elif lo <= x:
                    return [lo, x]
                else:
                    return []
            else:
                raise Exception(f"invalid op {op}")
        else:
            raise Exception("expected exp1 to be acc")
        
    for idx, line in enumerate(lines[::-1]):
        print(idx)
        if not res:
            print("FAILED")
            return res
        new_res = []
        l_split = line.split(" ")
        first_exp, op, second_exp = l_split[2], l_split[3], l_split[4]
        is_if_condition = len(l_split) > 5
        # we check the evaluation of the expression first then check if it can be valid in the range that is given
        for curr in res:
            evaluated = evaluate_expression_inverse(first_exp, op, second_exp, curr)
            if is_if_condition:
                if_first_exp, if_op, if_second_exp = l_split[6], l_split[7], l_split[8]
                # evaluate if TRUE and FALSE
                true_range = evaluate_true_condition(if_first_exp, if_op, if_second_exp, evaluated)
                false_range = evaluate_false_condition(if_first_exp, if_op, if_second_exp, curr) # use curr not evaluated
                if true_range:
                    new_res.append(true_range)
                if false_range:
                    new_res.append(false_range)
            else:
                # if no if condition we simply just add it back to new res set
                new_res.append(evaluated)
        # merge intervals
        # print(f"{new_res = }")
        new_res.sort(key=lambda x: x[0])
        total = len(new_res)
        curr = new_res[0]
        another_new_res = []
        for i in range(1,total):
            if curr[1] + 1 >= new_res[i][0]:
                curr[1] = max(curr[1], new_res[i][1])
            else:
                another_new_res.append(curr)
                curr = new_res[i]
        if curr:
            another_new_res.append(curr)
        res = another_new_res
    # print(res)
    # print(len(res))
    return sum(hi - lo + 1 for lo, hi in res)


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


if __name__ == "__main__":
    main()
