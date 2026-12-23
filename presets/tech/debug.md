# Debug: find and fix what is wrong

Written for this project. Every broken version must fail the hidden tests, and every solution must pass.

## debug-01
### messy
[code]

this is supposed to give me the position of the first thing in a sorted list thats >= target. if i have 1,2,2,2,3 and look for 2 it gives me a random one of the 2s not the first. and if everything is smaller it should give len(xs) but it gives one less. list is huge so dont make it slow
### prompt
`first_at_least(xs, target)` should return the position of the first value in a sorted list that is >= target, or len(xs) if there is none. It sometimes gives the wrong position when values repeat, and it can miss the end of the list. Fix it, and keep it fast for long lists.
### broken
```python
def first_at_least(xs, target):
    lo, hi = 0, len(xs) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if xs[mid] == target:
            return mid
        if xs[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo
```
### solution
```python
def first_at_least(xs, target):
    lo, hi = 0, len(xs)
    while lo < hi:
        mid = (lo + hi) // 2
        if xs[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo
```
### tests
```python
f = first_at_least
assert f([1, 2, 2, 2, 3], 2) == 1 and f([1, 2], 5) == 2 and f([], 1) == 0 and f([1, 3], 2) == 1 and f([2, 2], 2) == 0
class L(list):
    n = 0
    def __getitem__(s, i): L.n += 1; return list.__getitem__(s, i)
assert f(L(range(100000)), 70000) == 70000 and L.n < 100
```

## debug-02
### messy
Tags are leaking between my articles!! I make one article, then another one with no tags and it already has "new" in it twice. Also when I pass my own list, it shouldn't be changed, not now and not when I add a tag to the article later. Going crazy
### prompt
Tags from one article keep appearing on other articles. `new_article(title, tags=None)` should also leave the caller's own list alone, both now and if the article is tagged later. Fix it.
### broken
```python
def new_article(title, tags=[]):
    tags.append("new")
    return {"title": title, "tags": tags}
```
### solution
```python
def new_article(title, tags=None):
    tags = list(tags or []) + ["new"]
    return {"title": title, "tags": tags}
```
### tests
```python
assert new_article("a")["tags"] == ["new"] and new_article("b")["tags"] == ["new"]
t = ["x"]; r = new_article("c", t); assert r["tags"] == ["x", "new"] and t == ["x"]
r["tags"].append("y"); assert t == ["x"]
e = []; new_article("d", e); assert e == []
```

## debug-03
### messy
every discount is the same?? make_discounts([10,50,0]) should give me 3 functions, 10% off, 50% off and nothing off, price in cents, rounded down. they all do the last one
### prompt
`make_discounts(rates)` should return one function per rate, each taking a price in cents and returning the price after that percentage off, rounded down. Every function gives the same discount. Fix it.
### broken
```python
def make_discounts(rates):
    out = []
    for r in rates:
        out.append(lambda price: price * (100 - r) // 100)
    return out
```
### solution
```python
def make_discounts(rates):
    out = []
    for r in rates:
        out.append(lambda price, r=r: price * (100 - r) // 100)
    return out
```
### tests
```python
a, b, c = make_discounts([10, 50, 0]); assert (a(200), b(200), c(200)) == (180, 100, 200)
assert a(99) == 89 and make_discounts([]) == []
r = [10, 20]; f = make_discounts(r); r[0] = 90; assert f[0](100) == 90
```

## debug-04
### messy
cleaning up expired sessions but some always stay in the list. should remove everything where ends is now or earlier, from the same list (other code holds on to it), and return how many it removed
### prompt
`drop_expired(sessions, now)` should remove every session whose "ends" is at or before `now` from the list it is given, in place, and return how many it removed. It leaves some expired sessions behind. Fix it.
### broken
```python
def drop_expired(sessions, now):
    removed = 0
    for s in sessions:
        if s["ends"] < now:
            sessions.remove(s)
            removed += 1
    return removed
```
### solution
```python
def drop_expired(sessions, now):
    before = len(sessions)
    sessions[:] = [s for s in sessions if s["ends"] > now]
    return before - len(sessions)
```
### tests
```python
x = [{"ends": e} for e in (1, 2, 9, 3, 5)]; y = x
assert drop_expired(x, 5) == 4 and y == [{"ends": 9}] and drop_expired(x, 5) == 0 and drop_expired([], 1) == 0
```

## debug-05
### messy
hey the invoice total is sometimes one cent wrong, accounting is on my case. lines are like ("0.35", 3), price is text and can have more than 2 decimals. should add up everything exactly and only round once at the very end, half a cent goes up, so 1.005 -> "1.01". returns text with always 2 decimals, "0.00" if theres nothing
### prompt
`invoice_total(lines)` takes (price_text, quantity) pairs such as ("0.35", 3) and should return the exact total as a string with two decimals, rounding half a cent up. Prices can have more than two decimals, and only the final total is rounded. It is sometimes a cent out. Fix it.
### broken
```python
def invoice_total(lines):
    total = 0.0
    for price, quantity in lines:
        total += round(float(price) * quantity, 2)
    return str(round(total, 2))
```
### solution
```python
from decimal import Decimal, ROUND_HALF_UP
def invoice_total(lines):
    total = Decimal(0)
    for price, quantity in lines:
        total += Decimal(price) * quantity
    return str(total.quantize(Decimal("0.01"), ROUND_HALF_UP))
```
### tests
```python
f = invoice_total
assert f([("0.35", 3)]) == "1.05" and f([]) == "0.00" and f([("1.005", 1)]) == "1.01" and f([("2", 5)]) == "10.00"
assert f([("0.004", 1)] * 5) == "0.02" and f([("0.125", 1)]) == "0.13" and f([("1.10", 1), ("2.20", 1)]) == "3.30"
```

## debug-06
### messy
Game of life homework, the output is garbage and ALSO my original grid gets changed which it shouldnt. outside the grid counts as dead, it doesnt wrap around
### prompt
`step(grid)` should return the next state of Conway's Game of Life for a grid of 0s and 1s, where cells outside the grid are dead, without changing the input. The results are wrong and the original grid changes. Fix it.
### broken
```python
def step(grid):
    new = grid[:]
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            n = 0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if (dr or dc) and r + dr < len(grid) and c + dc < len(grid[0]):
                        n += grid[r + dr][c + dc]
            new[r][c] = 1 if n == 3 or (n == 2 and grid[r][c]) else 0
    return new
```
### solution
```python
def step(grid):
    new = [row[:] for row in grid]
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            n = 0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if (dr or dc) and 0 <= r + dr < len(grid) and 0 <= c + dc < len(grid[0]):
                        n += grid[r + dr][c + dc]
            new[r][c] = 1 if n == 3 or (n == 2 and grid[r][c]) else 0
    return new
```
### tests
```python
g = [[0, 1, 0], [0, 1, 0], [0, 1, 0]]
assert step(g) == [[0, 0, 0], [1, 1, 1], [0, 0, 0]] and g == [[0, 1, 0]] * 3
assert step([[1, 0, 0], [0, 0, 0], [1, 0, 1]]) == [[0, 0, 0], [0, 1, 0], [0, 0, 0]] and step([[1]]) == [[0]]
```

## debug-07
### messy
days_in_month(1900, 2) says 29 but my calendar says 28?? 2000 was 29 though. should be right for any year. oh and month 13 or 0 should be a ValueError, 0 gives me december right now
### prompt
`days_in_month(year, month)` is wrong for some Februaries. Fix it for every year in the Gregorian calendar, and make it raise ValueError for a month outside 1 to 12.
### broken
```python
def days_in_month(year, month):
    days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and year % 4 == 0:
        return 29
    return days[month - 1]
```
### solution
```python
def days_in_month(year, month):
    days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if not 1 <= month <= 12:
        raise ValueError(month)
    if month == 2 and (year % 4 == 0 and year % 100 != 0 or year % 400 == 0):
        return 29
    return days[month - 1]
```
### tests
```python
f = days_in_month
assert [f(y, 2) for y in (1900, 2000, 2023, 2024, 2100)] == [28, 29, 28, 29, 28] and f(2026, 12) == 31 and f(2026, 4) == 30
for m in (0, 13, -1):
    try: f(2026, m)
    except ValueError: pass
    else: raise AssertionError(m)
```

## debug-08
### messy
reading amounts from an accounting export into cents. brackets mean negative, (1,234.50) should be -123450. problems: 12.5 comes out wrong should be 1250, and -0.50 comes out positive. $ can be anywhere at the front, inside or outside of the bracket or after the minus. some have no decimals at all

[code]
### prompt
`parse_amount(text)` reads amounts from an accounting export and returns cents as an integer. Brackets mean negative, so "(1,234.50)" is -123450. Amounts may have a leading "$" inside or outside the brackets, a leading minus sign, and zero, one or two decimals. Some come out wrong. Fix it.
### broken
```python
def parse_amount(text):
    text = text.strip().replace(",", "").replace("$", "")
    negative = text.startswith("(")
    text = text.strip("()")
    whole, _, cents = text.partition(".")
    value = int(whole) * 100 + int(cents or 0)
    return -value if negative else value
```
### solution
```python
def parse_amount(text):
    text = text.strip().replace(",", "").replace("$", "")
    negative = text.startswith(("(", "-"))
    text = text.strip("()-")
    whole, _, cents = text.partition(".")
    value = int(whole or 0) * 100 + int(cents.ljust(2, "0"))
    return -value if negative else value
```
### tests
```python
f = parse_amount
assert f("(1,234.50)") == -123450 and f("12.5") == 1250 and f("7") == 700 and f("-3.25") == -325 and f("$0.05") == 5
assert f("($2.00)") == -200 and f("$(2.00)") == -200 and f("-0.50") == -50 and f(" 1,000 ") == 100000 and f("-$4") == -400
```

## debug-09
### messy
page numbers are off on my site. 20 items, 10 per page and it says 3 pages?? also has_next is true on the last page, and last should stop at the real number of items (21 not 30). if there are no items it should be 1 page, showing 0 to 0. pages start at 1
### prompt
`page_info(total, per_page, page)` should return a dictionary with "pages" (at least 1), "first" and "last" (the item numbers shown, counting from 1, or both 0 when there are no items) and "has_next". Pages count from 1. The last page is wrong. Fix it.
### broken
```python
def page_info(total, per_page, page):
    pages = total // per_page + 1
    first = (page - 1) * per_page + 1
    return {"pages": pages, "first": first, "last": first + per_page - 1, "has_next": page <= pages}
```
### solution
```python
def page_info(total, per_page, page):
    pages = max(1, -(-total // per_page))
    first = (page - 1) * per_page + 1 if total else 0
    return {"pages": pages, "first": first, "last": min(total, first + per_page - 1) if total else 0, "has_next": page < pages}
```
### tests
```python
f = lambda *a: tuple(page_info(*a)[k] for k in ("pages", "first", "last", "has_next"))
assert f(20, 10, 2) == (2, 11, 20, False) and f(21, 10, 3) == (3, 21, 21, False) and f(21, 10, 1) == (3, 1, 10, True)
assert f(0, 10, 1) == (1, 0, 0, False) and f(3, 10, 1) == (1, 1, 3, False)
```

## debug-10
### messy
My cache thing gives wrong answers when I use keyword args, f(1, b=2) and f(1, b=3) come back the same. order of the keywords shouldnt matter tho. also when the function returns None it runs it again every single time, that ones slow so it needs to remember None too

[code]
### prompt
This `remember` decorator should cache results. It returns wrong answers when keyword arguments are used, and it calls the function again every time the result was None. Calls may use any hashable arguments. f(1, 2) and f(a=1, b=2) may be cached separately, but keyword order must not matter. Fix it.
### broken
```python
def remember(fn):
    cache = {}
    def inner(*args, **kwargs):
        if cache.get(args) is None:
            cache[args] = fn(*args, **kwargs)
        return cache[args]
    return inner
```
### solution
```python
def remember(fn):
    cache = {}
    def inner(*args, **kwargs):
        key = (args, frozenset(kwargs.items()))
        if key not in cache:
            cache[key] = fn(*args, **kwargs)
        return cache[key]
    return inner
```
### tests
```python
calls = []
@remember
def f(a, b=0, c=0): calls.append((a, b, c)); return None if a == 0 else a + b * 10 + c * 100
assert f(1, b=2) == 21 and f(1, b=3) == 31 and f(1) == 1 and f(1, c=2, b=1) == 211 and f(1, b=1, c=2) == 211 and len(calls) == 4
assert f(0) is None and f(0) is None and len(calls) == 5
```

## debug-11
### messy
normalise([1,3]) works, [0.25, 0.75]. but normalise(x for x in ...) gives me an empty list?? no error or anything. also if it all adds up to 0 just give zeros back, same length, right now it crashes
### prompt
`normalise(values)` should turn numbers into shares that add up to 1. It works for lists but gives an empty result for generators. If the total is 0 it should return a list of zeros of the same length. Fix it.
### broken
```python
def normalise(values):
    total = sum(values)
    return [v / total for v in values]
```
### solution
```python
def normalise(values):
    values = list(values)
    total = sum(values)
    if total == 0:
        return [0] * len(values)
    return [v / total for v in values]
```
### tests
```python
assert normalise([1, 3]) == [.25, .75] and normalise(x for x in (1, 1)) == [.5, .5] and normalise([0, 0]) == [0, 0] and normalise([]) == []
assert normalise(iter([5])) == [1] and normalise([1, -1]) == [0, 0]
```

## debug-12
### messy
It says v2.9 is newer than v2.10. files look like report-v2.10.csv, can be v2 or v1.2.3 or whatever. v2 and v2.0 are the same version, if theyre equal I want the one thats first in the list
### prompt
`latest(files)` gets names like "report-v2.10.csv" and should return the one with the highest version. Versions can have any number of parts, "v2" is the same version as "v2.0", and for equal versions the earlier name in the list wins. It thinks 2.9 is newer than 2.10. Fix it.
### broken
```python
import re
def latest(files):
    return max(files, key=lambda f: re.search(r"-v([\d.]+)\.csv$", f).group(1))
```
### solution
```python
import re
def latest(files):
    def version(f):
        parts = [int(p) for p in re.search(r"-v([\d.]+)\.csv$", f).group(1).split(".")]
        while parts and parts[-1] == 0:
            parts.pop()
        return parts
    return max(files, key=version)
```
### tests
```python
f = latest
assert f(["r-v2.9.csv", "r-v2.10.csv"]) == "r-v2.10.csv" and f(["a-v2.csv", "b-v2.0.csv"]) == "a-v2.csv" and f(["b-v2.0.csv", "a-v2.csv"]) == "b-v2.0.csv"
assert f(["x-v1.2.3.csv", "x-v1.2.csv"]) == "x-v1.2.3.csv" and f(["x-v10.csv", "x-v9.9.csv"]) == "x-v10.csv" and f(["my-v9-v1.csv", "a-v3.csv"]) == "a-v3.csv"
```

## debug-13
### messy
[code]

finds all routes from a to b without visiting a place twice, but its missing some. a->b->d and a->c->b->d should both be there but i only get one of them. should be a sorted list
### prompt
`all_routes(graph, start, end)` should return every route from start to end that never visits a place twice, as a sorted list of lists. It misses routes that share a place with an earlier route. Fix it.
### broken
```python
def all_routes(graph, start, end, seen=None):
    seen = seen or set()
    seen.add(start)
    if start == end:
        return [[end]]
    out = []
    for nxt in graph.get(start, []):
        if nxt not in seen:
            for rest in all_routes(graph, nxt, end, seen):
                out.append([start] + rest)
    return sorted(out)
```
### solution
```python
def all_routes(graph, start, end, seen=None):
    seen = (seen or set()) | {start}
    if start == end:
        return [[end]]
    out = []
    for nxt in graph.get(start, []):
        if nxt not in seen:
            for rest in all_routes(graph, nxt, end, seen):
                out.append([start] + rest)
    return sorted(out)
```
### tests
```python
g = {"a": ["b", "c"], "b": ["d"], "c": ["b", "d"], "d": ["a"]}
assert all_routes(g, "a", "d") == [["a", "b", "d"], ["a", "c", "b", "d"], ["a", "c", "d"]]
assert all_routes(g, "a", "z") == [] and all_routes(g, "a", "a") == [["a"]] and all_routes(g, "a", "d") == all_routes(g, "a", "d")
```

## debug-14
### messy
Need to drop duplicate rows but keep the order and it shuffles them. also dies with unhashable type list bc some rows have lists or dicts in them. keep the first one of each. 1 and True are not the same thing for us btw
### prompt
`unique_rows(rows)` should remove repeated dictionaries from a list, keeping the first of each in the original order. Values can be lists or nested dictionaries, and 1 and True must be treated as different. It loses the order and crashes on lists. Fix it.
### broken
```python
def unique_rows(rows):
    return [dict(t) for t in set(tuple(r.items()) for r in rows)]
```
### solution
```python
def unique_rows(rows):
    def key(v):
        if isinstance(v, dict):
            return ("dict", frozenset((key(k), key(x)) for k, x in v.items()))
        if isinstance(v, (list, tuple)):
            return (type(v).__name__, tuple(key(x) for x in v))
        return (type(v).__name__, v)
    seen, out = set(), []
    for r in rows:
        if key(r) not in seen:
            seen.add(key(r))
            out.append(r)
    return out
```
### tests
```python
f = unique_rows
assert f([{"a": 3}, {"a": 1}, {"a": 3}]) == [{"a": 3}, {"a": 1}] and f([]) == []
assert f([{"a": 1, "b": 2}, {"b": 2, "a": 1}]) == [{"a": 1, "b": 2}]
assert f([{"t": [1, 2]}, {"t": [1, 2]}, {"t": [2, 1]}]) == [{"t": [1, 2]}, {"t": [2, 1]}]
assert len(f([{"a": 1}, {"a": True}])) == 2 and len(f([{"n": {"x": [1]}}, {"n": {"x": [1]}}])) == 1 and len(f([{"a": [1]}, {"a": [True]}])) == 2
```

## debug-15
### messy
strip_comments eats my actual sql. "a /* x */ b /* y */ c" loses the b. comments can go over several lines. -- comments go to the end of the line but keep the newline. and dont touch anything inside 'quotes', like '-- no' is just text there. a doubled '' inside quotes is an escaped quote
### prompt
`strip_comments(sql)` should remove /* ... */ comments, which can span lines, and `--` comments up to the end of their line, keeping the line break. Text inside single quotes must be left alone, where '' is an escaped quote. It deletes code between two comments. Fix it.
### broken
```python
import re
def strip_comments(sql):
    sql = re.sub(r"/\*.*\*/", "", sql)
    return re.sub(r"--.*", "", sql)
```
### solution
```python
import re
def strip_comments(sql):
    return re.sub(r"('(?:[^']|'')*')|/\*.*?\*/|--[^\n]*", lambda m: m.group(1) or "", sql, flags=re.DOTALL)
```
### tests
```python
f = strip_comments
assert f("a /* x */ b /* y */ c") == "a  b  c" and f("a -- x\nb") == "a \nb" and f("a /* 1\n2 */ b") == "a  b"
assert f("s = '-- no' -- yes") == "s = '-- no' " and f("'/* no */' /* yes */") == "'/* no */' "
assert f("'it''s -- ok'") == "'it''s -- ok'" and f("/* -- */ x") == " x" and f("-- /*\ny /* z */") == "\ny "
```

## debug-16
### messy
ValueError: month must be in 1..12. happens when i add 1 month to november. also jan 31 + 1 month blows up, should just be the last day of feb then. n can be negative too
### prompt
`add_months(day, n)` takes a `datetime.date` and should move it by n months, which can be negative. If the day does not exist in the new month, use that month's last day. It crashes for some dates. Fix it.
### broken
```python
from datetime import date
def add_months(day, n):
    month = day.month + n
    year = day.year + month // 12
    return date(year, month % 12, day.day)
```
### solution
```python
import calendar
from datetime import date
def add_months(day, n):
    month = day.month - 1 + n
    year = day.year + month // 12
    month = month % 12 + 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))
```
### tests
```python
from datetime import date as D
f = add_months
assert f(D(2026, 1, 31), 1) == D(2026, 2, 28) and f(D(2024, 1, 31), 1) == D(2024, 2, 29) and f(D(2026, 11, 5), 1) == D(2026, 12, 5)
assert f(D(2026, 1, 15), -1) == D(2025, 12, 15) and f(D(2026, 12, 1), 13) == D(2028, 1, 1) and f(D(2026, 3, 31), -13) == D(2025, 2, 28) and f(D(2026, 5, 5), 0) == D(2026, 5, 5)
```

## debug-17
### messy
Calendar shows free time when im actually in a meeting. I think its when one meeting is inside another one, 9-12 and 10-11, then it says im free from 11. also some meetings are before or after the working day, or go past the end of it, and those mess it up. meetings arent sorted. want list of (start, end) tuples
### prompt
`free_slots(busy, day_start, day_end)` gets (start, end) meetings in any order and should return the free gaps in the day as a list of tuples. Meetings can overlap, contain each other, or run outside the day. It reports gaps that are not free. Fix it.
### broken
```python
def free_slots(busy, day_start, day_end):
    out, at = [], day_start
    for start, end in sorted(busy):
        if start > at:
            out.append((at, start))
        at = end
    if at < day_end:
        out.append((at, day_end))
    return out
```
### solution
```python
def free_slots(busy, day_start, day_end):
    out, at = [], day_start
    for start, end in sorted(busy):
        if start >= day_end:
            break
        if start > at:
            out.append((at, start))
        at = max(at, end)
    if at < day_end:
        out.append((at, day_end))
    return out
```
### tests
```python
f = free_slots
assert f([(9, 12), (10, 11)], 8, 17) == [(8, 9), (12, 17)] and f([], 8, 17) == [(8, 17)] and f([(8, 17)], 8, 17) == []
assert f([(5, 6), (20, 21)], 8, 17) == [(8, 17)] and f([(16, 19)], 8, 17) == [(8, 16)] and f([(6, 9), (12, 13), (13, 14)], 8, 17) == [(9, 12), (14, 17)]
```

## debug-18
### messy
Moving average is slightly off after the first number and gets worse. moving_average([1,2,3,4], 2) should be 1.5 2.5 3.5. and if the list is shorter than size I want []. window is like 50000 sometimes so keep it fast
### prompt
`moving_average(xs, size)` should return the average of each full window as you slide along the list. After the first window the numbers drift. It should return an empty list when there are fewer values than `size`. Fix it, and keep it fast for large windows.
### broken
```python
def moving_average(xs, size):
    total = sum(xs[:size])
    out = [total / size]
    for i in range(size, len(xs)):
        total += xs[i] - xs[i - size + 1]
        out.append(total / size)
    return out
```
### solution
```python
def moving_average(xs, size):
    if len(xs) < size:
        return []
    total = sum(xs[:size])
    out = [total / size]
    for i in range(size, len(xs)):
        total += xs[i] - xs[i - size]
        out.append(total / size)
    return out
```
### tests
```python
f = moving_average
assert f([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5] and f([1, 2], 3) == [] and f([5], 1) == [5] and f([4, 0, 2], 3) == [2] and f([], 1) == []
import time; t = time.time(); assert len(f(list(range(200000)), 50000)) == 150001 and time.time() - t < 3
```

## debug-19
### messy
Jobs are failing and I cant tell why bc it only gives me the position. I want (results, errors), errors should be (position, the exception). and a failed one shouldnt add anything to results, right now it repeats the previous result or crashes. also ctrl+c doesnt stop it, it just carries on, thats annoying. sys.exit should get through too

[code]
### prompt
`run_all(jobs)` calls each function in a list and should return (results, errors). `results` holds the return values of the jobs that worked, and `errors` holds (position, exception) for the ones that raised an ordinary Exception. KeyboardInterrupt and SystemExit must not be swallowed. Errors are vanishing. Fix it.
### broken
```python
def run_all(jobs):
    results, errors = [], []
    for i, job in enumerate(jobs):
        try:
            value = job()
        except:
            errors.append(i)
        finally:
            results.append(value)
    return results, errors
```
### solution
```python
def run_all(jobs):
    results, errors = [], []
    for i, job in enumerate(jobs):
        try:
            value = job()
        except Exception as error:
            errors.append((i, error))
        else:
            results.append(value)
    return results, errors
```
### tests
```python
def boom(): raise ValueError("x")
def stop(): raise SystemExit
r, e = run_all([lambda: 1, boom, lambda: None])
assert r == [1, None] and len(e) == 1 and e[0][0] == 1 and isinstance(e[0][1], ValueError) and run_all([]) == ([], [])
assert run_all([boom])[0] == []
try: run_all([stop])
except SystemExit: pass
else: raise AssertionError
```

## debug-20
### messy
this should be shortest path but its giving 10 when theres a way that costs 3 (a->c->b instead of a->b directly). None if you cant get there. costs are never negative
### prompt
`cheapest(graph, start, end)` should return the lowest total cost between two places, or None if you can't get there. `graph` maps a place to {neighbour: cost} with costs of 0 or more. It sometimes returns a cost that is too high. Fix it.
### broken
```python
import heapq
def cheapest(graph, start, end):
    heap, seen = [(0, start)], {start}
    while heap:
        cost, at = heapq.heappop(heap)
        if at == end:
            return cost
        for nxt, c in graph.get(at, {}).items():
            if nxt not in seen:
                seen.add(nxt)
                heapq.heappush(heap, (cost + c, nxt))
    return None
```
### solution
```python
import heapq
def cheapest(graph, start, end):
    heap, seen = [(0, start)], set()
    while heap:
        cost, at = heapq.heappop(heap)
        if at == end:
            return cost
        if at in seen:
            continue
        seen.add(at)
        for nxt, c in graph.get(at, {}).items():
            if nxt not in seen:
                heapq.heappush(heap, (cost + c, nxt))
    return None
```
### tests
```python
g = {"a": {"b": 10, "c": 1}, "c": {"b": 2, "a": 0}, "b": {"d": 1}}
assert cheapest(g, "a", "b") == 3 and cheapest(g, "a", "d") == 4 and cheapest(g, "a", "a") == 0 and cheapest(g, "d", "a") is None
```

## debug-21
### messy
leaderboard: when two people have the same score they come out z to a, should be a to z. highest score first obviously. and it crashes with IndexError if i ask for top 10 and theres only 4 people, just give me the 4
### prompt
`top_scores(scores, n)` takes a dictionary of name to score and should return the n best names, highest score first, with ties in alphabetical order. Ties come out in reverse, and asking for more names than exist should just return them all. Fix it.
### broken
```python
def top_scores(scores, n):
    ranked = sorted(((s, name) for name, s in scores.items()), reverse=True)
    return [ranked[i][1] for i in range(n)]
```
### solution
```python
def top_scores(scores, n):
    ranked = sorted((-s, name) for name, s in scores.items())
    return [name for _, name in ranked[:n]]
```
### tests
```python
s = {"zoe": 5, "amy": 5, "bob": 9, "cat": 1}
assert top_scores(s, 3) == ["bob", "amy", "zoe"] and top_scores(s, 9) == ["bob", "amy", "zoe", "cat"] and top_scores(s, 0) == [] and top_scores({}, 2) == []
```

## debug-22
### messy
Turning file paths into module names, src/pkg/tools.py -> pkg.tools. but src/server/copy.py gives me "erver.co" ???? Where did the letters go. src/ at the front isnt always there, only remove it if it is. pkg/__init__.py should just be pkg
### prompt
`module_name(path)` should turn "src/pkg/tools.py" into "pkg.tools". It removes a leading "src/" and a trailing ".py" if they are there, and a file called __init__.py stands for its folder. Some names lose letters. Fix it.
### broken
```python
def module_name(path):
    name = path.lstrip("src/").rstrip(".py").replace("/", ".")
    return name.rstrip(".__init__")
```
### solution
```python
def module_name(path):
    name = path.removeprefix("src/").removesuffix(".py").replace("/", ".")
    return name.removesuffix(".__init__")
```
### tests
```python
f = module_name
assert f("src/pkg/tools.py") == "pkg.tools" and f("src/server/copy.py") == "server.copy" and f("src/pkg/__init__.py") == "pkg"
assert f("scripts/run.py") == "scripts.run" and f("src/pkg/unit.py") == "pkg.unit" and f("src/happy.py") == "happy"
```

## debug-23
### messy
Adding up all the numbers in some nested json and the total is wrong. text like "7" is not a number, dont count it. True/False also not. for dicts it should add the values, I think its adding the keys. tuples can happen as well as lists. skip nan
### prompt
`total_numbers(data)` should add up every int and float in nested lists, tuples and dictionary values. True and False are not numbers here, and neither are numbers written as text. NaN should be skipped. The total is too high for some data. Fix it.
### broken
```python
def total_numbers(data):
    if isinstance(data, (int, float)):
        return data
    if isinstance(data, str):
        return float(data) if data.isdigit() else 0
    if isinstance(data, dict):
        return sum(total_numbers(v) for v in data)
    if isinstance(data, list):
        return sum(total_numbers(v) for v in data)
    return 0
```
### solution
```python
def total_numbers(data):
    if isinstance(data, bool) or data != data:
        return 0
    if isinstance(data, (int, float)):
        return data
    if isinstance(data, dict):
        return sum(total_numbers(v) for v in data.values())
    if isinstance(data, (list, tuple)):
        return sum(total_numbers(v) for v in data)
    return 0
```
### tests
```python
f = total_numbers
assert f([1, 2.5, [3]]) == 6.5 and f({"a": 1, "b": {"c": 2}}) == 3 and f([True, "7", None, 1]) == 1 and f((1, (2,))) == 3
assert f([float("nan"), 4]) == 4 and f({5: 1}) == 1 and f([]) == 0
```

## debug-24
### messy
test helper says the lists are the same when one of them is longer. want (position, expected, actual) for each difference, and the word "missing" if one side has nothing there. None can be a real value in the lists so dont use that

[code]
### prompt
`compare_lists(expected, actual)` should return a list of (position, expected, actual) for every difference. When one list is shorter, use the text "missing" for its absent values. It says two lists match when one is longer. A real value of None is allowed. Fix it.
### broken
```python
def compare_lists(expected, actual):
    out = []
    for i, (e, a) in enumerate(zip(expected, actual)):
        if e != a:
            out.append((i, e, a))
    return out
```
### solution
```python
from itertools import zip_longest
def compare_lists(expected, actual):
    out = []
    for i, (e, a) in enumerate(zip_longest(expected, actual, fillvalue="missing")):
        if e != a:
            out.append((i, e, a))
    return out
```
### tests
```python
f = compare_lists
assert f([1, 2], [1, 3]) == [(1, 2, 3)] and f([1], [1, 2]) == [(1, "missing", 2)] and f([1, 2, 3], [1]) == [(1, 2, "missing"), (2, 3, "missing")]
assert f([None], []) == [(0, None, "missing")] and f([], []) == [] and f([None], [None]) == []
```

## debug-25
### messy
People disappear from teams. input is (name, team) and the same team can show up again further down, looks like only the last bunch survives. names should stay in the order they were in, teams in order of first appearance
### prompt
`by_team(people)` gets (name, team) pairs and should return a dictionary from team to its names, in their original order, with teams in the order they first appear. People go missing when a team appears in two places. Fix it.
### broken
```python
from itertools import groupby
def by_team(people):
    return {team: [name for name, _ in group] for team, group in groupby(people, key=lambda p: p[1])}
```
### solution
```python
def by_team(people):
    out = {}
    for name, team in people:
        out.setdefault(team, []).append(name)
    return out
```
### tests
```python
r = by_team([("z", "ops"), ("b", "dev"), ("a", "ops")]); assert r == {"ops": ["z", "a"], "dev": ["b"]} and list(r) == ["ops", "dev"]
assert by_team([]) == {} and by_team(iter([("a", None), ("b", 1), ("c", None)])) == {None: ["a", "c"], 1: ["b"]}
```

## debug-26
### messy
best_value([(2,3),(3,4)], budget) kind of thing, (cost, value), highest value i can get. but each item can only be bought ONCE and i think its buying the same one several times, best_value([(1,10)], 5) gives me 50. cost can be 0
### prompt
`best_value(items, budget)` gets (cost, value) pairs, each of which can be bought at most once, and should return the highest total value within the budget. Costs are integers of 0 or more, and values are positive. It returns values that are too high. Fix it.
### broken
```python
def best_value(items, budget):
    best = [0] * (budget + 1)
    for cost, value in items:
        for b in range(cost, budget + 1):
            best[b] = max(best[b], best[b - cost] + value)
    return best[budget]
```
### solution
```python
def best_value(items, budget):
    best = [0] * (budget + 1)
    for cost, value in items:
        for b in range(budget, cost - 1, -1):
            best[b] = max(best[b], best[b - cost] + value)
    return best[budget]
```
### tests
```python
f = best_value
assert f([(1, 10)], 5) == 10 and f([(2, 3), (3, 4), (4, 5), (5, 6)], 5) == 7 and f([], 3) == 0 and f([(0, 5), (1, 1)], 0) == 5 and f([(9, 9)], 3) == 0
```

## debug-27
### messy
Rotate 90 degrees clockwise. even square ones come out wrong, and [[1,2,3],[4,5,6]] gives nonsense, should be [[4,1],[5,2],[6,3]]. it shouldnt change the grid I pass in. empty -> empty. list of lists
### prompt
`rotate(grid)` should return the grid turned 90 degrees clockwise as a list of lists, without changing the input. It only works for square grids. An empty grid gives an empty list. Fix it.
### broken
```python
def rotate(grid):
    n = len(grid)
    out = [[None] * n] * n
    for r in range(n):
        for c in range(n):
            out[c][n - 1 - r] = grid[r][c]
    return out
```
### solution
```python
def rotate(grid):
    return [list(row) for row in zip(*grid[::-1])]
```
### tests
```python
g = [[1, 2, 3], [4, 5, 6]]
assert rotate(g) == [[4, 1], [5, 2], [6, 3]] and g == [[1, 2, 3], [4, 5, 6]] and rotate([]) == [] and rotate([[1]]) == [[1]]
assert rotate([[1, 2], [3, 4]]) == [[3, 1], [4, 2]]
r = rotate([[1, 1], [1, 1]]); r[0][0] = 9; assert r[1][0] == 1
```

## debug-28
### messy
TypeError: '<' not supported between instances of 'dict' and 'dict'

[code]

only happens sometimes, when 2 jobs have the same priority i think. they should come out in the order they went in then. lowest number first. and take() on an empty queue should be None instead of an error
### prompt
This job queue should hand out the job with the lowest priority number first, and jobs with equal priority in the order they were added. It crashes when two jobs have the same priority, because jobs are dictionaries. `take` should return None when the queue is empty. Fix it.
### broken
```python
import heapq
class JobQueue:
    def __init__(self):
        self.heap = []
    def add(self, priority, job):
        heapq.heappush(self.heap, (priority, job))
    def take(self):
        return heapq.heappop(self.heap)[1]
```
### solution
```python
import heapq
class JobQueue:
    def __init__(self):
        self.heap, self.n = [], 0
    def add(self, priority, job):
        heapq.heappush(self.heap, (priority, self.n, job))
        self.n += 1
    def take(self):
        return heapq.heappop(self.heap)[2] if self.heap else None
```
### tests
```python
q = JobQueue(); assert q.take() is None
for p, n in ((2, "a"), (1, "b"), (2, "c"), (1, "d")): q.add(p, {"n": n})
assert [q.take()["n"] for _ in range(3)] == ["b", "d", "a"]
q.add(2, {"n": "e"}); assert [q.take()["n"], q.take()["n"], q.take()] == ["c", "e", None]
```

## debug-29
### messy
If one of the moves fails halfway the money is just gone. it has to be all or nothing, if anything is wrong raise ValueError and accounts is exactly like before. wrong means: account doesnt exist, amount is 0 or negative, or somebody goes below zero at any point. if its all good update the same dict. this is kinda urgent
### prompt
`transfer(accounts, moves)` applies a list of (from, to, amount) moves to a dictionary of balances. Either all moves happen or none do. It should raise ValueError and leave `accounts` exactly as it was if an amount is not positive, an account does not exist, or a balance would go below zero at any step. On success it updates `accounts` in place. Money goes missing when a move fails. Fix it.
### broken
```python
def transfer(accounts, moves):
    for source, target, amount in moves:
        accounts[source] -= amount
        if accounts[source] < 0:
            raise ValueError("not enough money")
        accounts[target] += amount
```
### solution
```python
def transfer(accounts, moves):
    new = dict(accounts)
    for source, target, amount in moves:
        if amount <= 0 or source not in new or target not in new:
            raise ValueError("bad move")
        new[source] -= amount
        if new[source] < 0:
            raise ValueError("not enough money")
        new[target] += amount
    accounts.update(new)
```
### tests
```python
a = {"x": 10, "y": 0}; b = a; transfer(a, [("x", "y", 4), ("y", "x", 1)]); assert b == {"x": 7, "y": 3}
for bad in ([("x", "y", 5), ("x", "y", 5)], [("x", "y", 1), ("x", "no", 1)], [("no", "x", 1)], [("x", "y", 0)], [("x", "y", -1)], [("x", "x", 99)]):
    try: transfer(a, bad)
    except ValueError: assert a == {"x": 7, "y": 3}, bad
    else: raise AssertionError(bad)
transfer(a, []); assert a == {"x": 7, "y": 3}
```

## debug-30
### messy
p=100 crashes with index out of range, and the others are one too far. i need nearest rank: sort, take number ceil(p/100*n) counting from 1, and p=0 is the smallest. p is a whole number 0-100. outside that or an empty list -> ValueError. it also sorts my original list, dont do that
### prompt
`percentile(values, p)` should use the nearest-rank method: sort the values and take the one at position ceil(p / 100 * n), counting from 1, with p = 0 giving the smallest. `p` is a whole number from 0 to 100. Raise ValueError for no values or p out of range. p = 100 crashes, and other results are one place too high. Fix it, and don't change the input.
### broken
```python
def percentile(values, p):
    values.sort()
    return values[int(len(values) * p / 100)]
```
### solution
```python
def percentile(values, p):
    if not values or not 0 <= p <= 100:
        raise ValueError(p)
    return sorted(values)[max(0, -(-p * len(values) // 100) - 1)]
```
### tests
```python
f = percentile
v = [30, 10, 20, 40]; assert [f(v, p) for p in (0, 25, 26, 50, 75, 100)] == [10, 10, 20, 20, 30, 40] and v == [30, 10, 20, 40]
assert f([5], 1) == 5 and f(list(range(1, 101)), 7) == 7 and f(list(range(1, 101)), 29) == 29 and f(list(range(1, 101)), 57) == 57
for a in (([], 5), ([1], 101), ([1], -1)):
    try: f(*a)
    except ValueError: pass
    else: raise AssertionError(a)
```
