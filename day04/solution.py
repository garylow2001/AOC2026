"""Day 04 solution. Run: python solution.py [sample|input]"""

import sys
from pathlib import Path


def part1(lines: list[str]):
    """
    thoughts:
    There doesn't seem to be a way to immediately find the most optimal answer greedily.
    Note that this quesetion DOESN'T require the permutation -> we can get away with just the 
    We can "test" linearly.
    In the test we just need to know whether its solvable or not (T/F).
    How to test if can solve for x (x instructions needed):
    split the barcode up into groups from the start:
    e.g. x=3, barcode=o??v???y, split=["o??","v??","?y"] (an easier way is for last element to pad with "?"s at the end)
    then we check at each position 0,1,2 whether they match up, since at pos 0, "o" and "v" doesn't -> False
    if all can match (i.e. all same char or "?") for all positions -> good

    note: we CANNOT binary search thru can_solve because it is NOT monotonic
    we can have [F,F,T,F,F,T,T,T]

    MISTAKE 1:
    for line in lines:
        for i in range(1, len(line)):  ----> should be len(line) + 1
            if can_solve(i, line):
                print(line, i)
                res += i
                break
    i am ending the range check too early and thus skipping over some where 
    can_solve is False all the way until exact size of array (which is len(line) itself, range iterator last value produces is len(line)-1)
    """
    def can_solve(x, line):
        # O(n) time, O(n) space
        # create split
        split = []
        curr = []
        for i, char in enumerate(line):
            if i % x == 0 and i != 0:
                # add to split and reset
                split.append(curr)
                curr = []
            curr.append(char)
        split.append(curr)
        # pad last with "?" if needed
        len_last_split_element = len(split[-1])
        if len_last_split_element < x:
            for i in range(x-len_last_split_element):
                split[-1].append("?")
        # test split
        for i in range(x):
            s = set()
            for j in range(len(split)):
                # j = split group, i = index within the split we check for
                # all elements must be same or "?" to be True if not we return False
                # we use a set to get all unique elements and then - "?" and check if its 1
                s.add(split[j][i])
            s.discard("?")
            if len(s) > 1:
                # Note: it could be 0 (if all "?") or 1
                return False
        return True

    res = 0     
    for line in lines:
        for i in range(1, len(line)+1):
            if can_solve(i, line):
                res += i
                break
    return res


def part2(lines: list[str]):
    """
    thoughts:
    I can just condense it into one barcode then apply the same can_solve logic and linearly search right?
    time complexity: O(n^2) -> iterating upwards from 0 to N, then can_solve iterates thru all n elements twice
    space complexity: O(n) -> can_solve stores at most n + k elements (k "?s" pad for last element, k < n)
    """
    barcode = ""
    for line in lines:
        barcode += line

    # copy can_solve from p1
    def can_solve(x, line):
            # O(n) time, O(n) space
            # create split
            split = []
            curr = []
            for i, char in enumerate(line):
                if i % x == 0 and i != 0:
                    # add to split and reset
                    split.append(curr)
                    curr = []
                curr.append(char)
            split.append(curr)
            # pad last with "?" if needed
            len_last_split_element = len(split[-1])
            if len_last_split_element < x:
                for i in range(x-len_last_split_element):
                    split[-1].append("?")
            # test split
            for i in range(x):
                s = set()
                for j in range(len(split)):
                    # j = split group, i = index within the split we check for
                    # all elements must be same or "?" to be True if not we return False
                    # we use a set to get all unique elements and then - "?" and check if its 1
                    s.add(split[j][i])
                s.discard("?")
                if len(s) > 1:
                    # Note: it could be 0 (if all "?") or 1
                    return False
            return True
    
    for i in range(1, len(barcode)+1):
        if can_solve(i, barcode):
            return i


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
