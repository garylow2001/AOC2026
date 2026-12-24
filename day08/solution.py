import sys
from pathlib import Path
import math


def part1(lines: list[str]):
    """
    thoughts:
    is there some pattern we can make use of? seems like no (without much analysis)
    we have to simply follow the algo to extend the seed until we have at least start+length characters
    how many iterations?
    let n = num iterations, k = start+length
    n(n+1)/2 > k -> n^2 + n - 2k > 0 -> n > -1 + sqroot(1+8k) /2 > sqroot(2k) - 1
    we can take a lower bound of n = sqroot(2k) - 1

    time complexity: O(password_start+length) -- always copying 1...k letters
    space complexity: O(password_start+length)
    """
    seed = lines[0].split("Seed: ")[1]
    password_start = int(lines[1].split("Password start: ")[1])
    password_len = int(lines[2].split("Password length: ")[1])
    print(seed,password_start,password_len)
    # find num iterations
    k = password_start + password_len
    n = math.ceil(math.sqrt(2 * k) - 1)
    # print(n)
    seed_ls = list(seed) # faster array manipulation than str copy and replace
    for i in range(n):
        # execute algo
        # print("taking", i, i+i+1)
        # tocopy = seed_ls[i:i+i+1][::-1]
        seed_ls.extend(seed_ls[i:i+i+1][::-1])
        # print(i, "".join(tocopy), "".join(seed_ls))
    return "".join(seed_ls[password_start-1:password_start+password_len-1]) # 0-indexed so need to -1

def part2(lines: list[str]):
        """
        thoughts:
        OBVIOUSLY we cant brute force it, the num iterations went from 51 in part1 to 14142135 here.
        What if we map index of S to a previous index of S ... all the way down to an index in the seed.
        e.g. after the 9th and 10th step of the algo (1-indexed)
        10 acbedeaccd abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccde,acbedeaccd
        11 ceacbedeacc abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccde,acbedeaccd,ceacbedeacc
        total additional chars after last step is 11(12)/2 = 66, +5 for seed, we get 71 total chars (last pos is 70)
        For start=60, len=8, the last pos which is 67th position S[66] is 'd' (5th from right)
        which is generated from 7th letter of 11th step -> taken from S[10:21] [note the 0-indexing for array]
        how does the math work here: n*(n+1)/2 + 4 = k -> n=10 k=59, n=11 k=70, 11th iteration (1-indexed) -> i=10 in the for loop
        how do we calculate which index? since reverse it is 11-7=4, 4th from the 11th element so S[10+4=14]
        so S[66] -> S[14]
        what does S[14] map to? n*(n+1)/2 + 4 = k   -- [+4 indexes for the seed abcde at the start]
        n=3 k=10, n=4 k=14, so it has to be from step 4, taken from S[3:7]
        specifically at n=4, k=6 so it is from step 6 [5+1] position 2 [17-15]
        so S[66] -> S[14] -> S[4] which is within bounds

        In essence:
        from S[i] -> S[j], so take n(n+1)/2 + len_seed = i -> find ceil(n) = step
        offset = step*(step+1)/2 + len_seed - i # position from end
        j = step + offset
        """
        seed = lines[0].split("Seed: ")[1]
        seed_len = len(seed)
        ADD = True # for testing
        password_start = int(lines[1].split("Password start: ")[1])
        if ADD:
            password_start += 100000000000000 
        password_len = int(lines[2].split("Password length: ")[1])
        print(seed,password_start,password_len)
        res = []
        for i in range(password_start-1, password_start+password_len-1):
            curr_index = i
            while curr_index >= seed_len:
                # n(n+1)/2 + seed_len = i + 1-> n^2 + n + (2 seed_len - 2i - 2) = 0     --[note the i+1 because we turn 0 to 1-indexed]
                step = math.ceil((-1 + math.sqrt(1 - 4*1*2*(seed_len-curr_index-1))) / 2) # step is 1-indexed
                # find offset from end of step
                last_index_of_step = (step * (step+1))/2 + seed_len - 1 # index is 0-indexed
                offset = last_index_of_step - curr_index
                # print(step, last_index_of_step, offset)
                # find next index
                next_index = step + offset - 1 #  index is 0-indexed, step i 1-indexed
                # print(i, curr_index, next_index)
                curr_index = next_index
            char_to_add = seed[int(curr_index)]
            # print("char to add at ", i, "is", char_to_add)
            res.append(char_to_add)
        # print(res)
        return "".join(res)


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
