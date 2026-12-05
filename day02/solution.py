"""Day 02 solution. Run: python solution.py [sample|input]"""

import sys
from pathlib import Path


def part1(lines: list[str]):
    """
    Thoughts:
    Keep a static list "roygbv", we find the current position the robot is on by the index
    so if it is "y", the curr_index at index 2.
    We find the next index to move to (index of next_index) and there is 2 possible scenarios here:
    1. if next_index > curr_index: we simply move curr_index - next_index
    2. if next_index <= curr_index: we move one round to the next_index meaning to say
    we loop to the start (6-curr_index) and then go to next_index from start (next_index-0)
    which works out to be 6 - curr_index + next_index
    Repeat and sum up the number of steps

    Update after first iteration:
    instead of keeping track of what char we are on, we can just track the index we are on.
    """
    static_list = list("roygbv")
    curr_index = 0
    num_steps = 0
    # only have 1 line
    for char in lines[0]:
        next_index = static_list.index(char)
        # count steps
        if next_index > curr_index:
            num_steps += next_index - curr_index
        else:
            num_steps += 6 - curr_index + next_index
        # update position
        curr_index = next_index
    return num_steps


def part2(lines: list[str]):
    """
    Thoughts:
    Can we just greedy this? put all the "r" in front and then the next biggest step is "v"
    so we chain all the "r" -> "v" -> "b" -> "g" ...
    then calculation is:
    - same char: +6
    - switch char: count diff in switch (see part 1 for 2 scenarios: either curr_index - next_index or 6 - curr_index + next_index)
    greedily sum it up.
    """
    freq_map = dict()
    for char in lines[0]:
        # one-liner freq_map fill
        freq_map[char] = freq_map[char] + 1 if char in freq_map else 1
    # starting from r -> v -> b -> g we count and add
    curr_pos = "r"
    count = 0
    recc_list = list("roygbv")
    for curr_step in "rvbgyo":
        if curr_step not in freq_map.keys():
            continue
        if curr_pos == curr_step:
            # take all
            count += 6 * freq_map[curr_step]
        else:
            # take one and add dist, from then on we can take all 
            curr_pos_index = recc_list.index(curr_pos)
            curr_step_index = recc_list.index(curr_step)
            if curr_step_index > curr_pos_index:
                incr =  curr_step_index - curr_pos_index
            else:
                incr = 6 - curr_pos_index + curr_step_index
            count += incr
            if freq_map[curr_step] > 1:
                count += 6 * (freq_map[curr_step] - 1)
            curr_pos = curr_step
    return count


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
