# Write: new code from a description

Written for this project. Hidden tests decide the score, so each prompt states every rule the tests check.

## write-01
### messy
need a python function parse_duration(text) that takes stuff like 1h30m or 45s or 2d4h and gives me back total seconds as an int. only d h m s, biggest to smallest, and you cant have the same one twice. anything weird should throw ValueError, like empty string, spaces in it, 1.5h, a minus, or just "5" with no letter
### prompt
Write `parse_duration(text)`. It turns strings like "1h30m", "45s" or "2d4h" into a whole number of seconds. Units are d, h, m and s. Each unit may appear at most once, and units must go from largest to smallest. Raise ValueError for anything else, including an empty string, spaces, or a number with no unit.
### solution
```python
import re
def parse_duration(text):
    m = re.fullmatch(r"(?:([0-9]+)d)?(?:([0-9]+)h)?(?:([0-9]+)m)?(?:([0-9]+)s)?", text)
    if not text or not m:
        raise ValueError(text)
    return sum(int(v or 0) * k for v, k in zip(m.groups(), (86400, 3600, 60, 1)))
```
### tests
```python
assert parse_duration("1h30m") == 5400
assert parse_duration("45s") == 45
assert parse_duration("2d4h") == 187200
assert parse_duration("90m") == 5400
for bad in ("", "5", "m", "1m1h", "1h1h", "1 h", "-1h", "1h30", "1.5h"):
    try: parse_duration(bad)
    except ValueError: pass
    else: raise AssertionError(bad)
```

## write-02
### messy
Hi so im doing a room booking thing and I have a list of (start, end) tuples, ints, not in any order. I want merge_bookings(bookings) to give me a sorted list of tuples where the ones that overlap get joined into one. (1,3) and (3,5) should also join bc theyre back to back. dont mess with the original list pls, I use it again later
### prompt
Write `merge_bookings(bookings)`. Each booking is a `(start, end)` pair of integers with start < end. Return a sorted list of tuples where bookings that overlap or touch, such as (1, 3) and (3, 5), are joined. Do not change the input list.
### solution
```python
def merge_bookings(bookings):
    out = []
    for s, e in sorted(bookings):
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out
```
### tests
```python
assert merge_bookings([]) == []
assert merge_bookings([(3, 5), (1, 3)]) == [(1, 5)]
assert merge_bookings([(1, 10), (2, 3), (4, 5)]) == [(1, 10)]
assert merge_bookings([(1, 2), (3, 4)]) == [(1, 2), (3, 4)]
x = [(5, 6), (1, 2)]; merge_bookings(x); assert x == [(5, 6), (1, 2)]
```

## write-03
### messy
our release script needs compare_versions(a, b), returns -1 / 0 / 1 like the old cmp. versions are always 3 numbers and sometimes a suffix, 1.4.2 or 1.4.2-beta.3. so 1.10.0 is bigger than 1.9.9, and 1.0.0-beta comes BEFORE 1.0.0. for the suffix split it on the dots and go piece by piece, numbers compare like numbers (beta.10 is after beta.9), words alphabetically, and a number piece is before a word piece. if one runs out first and the rest was the same the short one is first (alpha before alpha.1)
### prompt
Write `compare_versions(a, b)` returning -1, 0 or 1. Versions look like "1.4.2" or "1.4.2-beta.3", with exactly three numbers. Compare the three numbers first. A version with a suffix comes before the same version without one. Compare suffixes part by part, split on dots: two numeric parts compare as numbers, two text parts compare alphabetically, and a numeric part comes before a text part. If all shared parts are equal, the shorter suffix comes first.
### solution
```python
def compare_versions(a, b):
    def key(v):
        core, _, suf = v.partition("-")
        parts = [(0, int(p), "") if p.isdigit() else (1, 0, p) for p in suf.split(".")] if suf else []
        return [int(n) for n in core.split(".")], not suf, parts
    x, y = key(a), key(b)
    return (x > y) - (x < y)
```
### tests
```python
c = compare_versions
assert c("1.2.3", "1.2.3") == 0
assert c("1.10.0", "1.9.9") == 1
assert c("1.0.0-beta", "1.0.0") == -1
assert c("1.0.0-beta.10", "1.0.0-beta.9") == 1
assert c("1.0.0-1", "1.0.0-alpha") == -1
assert c("1.0.0-alpha", "1.0.0-alpha.1") == -1
assert c("2.0.0-alpha", "1.9.9") == 1
```

## write-04
### messy
I have to parse csv lines but can't import csv (locked down environment, long story). split_csv_line(line) -> list of strings. normal commas, but fields can be in "double quotes" and then commas inside don't count, and "" inside quotes is one real quote. don't strip spaces, we had a bug from that before. empty line should give [""] and a,, is three fields. if somebody forgets to close a quote raise ValueError
### prompt
Write `split_csv_line(line)` without using the csv module. Fields are separated by commas. A field may be wrapped in double quotes, in which case it can contain commas, and two double quotes in a row inside it mean one double quote. Keep spaces exactly as they are. An empty line gives `[""]`. Raise ValueError if a quoted field is never closed.
### solution
```python
def split_csv_line(line):
    out, i, n = [], 0, len(line)
    while True:
        if i < n and line[i] == '"':
            i += 1; buf = []
            while True:
                if i >= n: raise ValueError("unclosed quote")
                if line[i] == '"':
                    if i + 1 < n and line[i + 1] == '"': buf.append('"'); i += 2; continue
                    i += 1; break
                buf.append(line[i]); i += 1
            out.append("".join(buf))
        else:
            j = line.find(",", i); j = n if j < 0 else j
            out.append(line[i:j]); i = j
        if i >= n: return out
        i += 1
        if i >= n: return out + [""]
```
### tests
```python
f = split_csv_line
assert f("a,b,c") == ["a", "b", "c"]
assert f("") == [""]
assert f("a,,") == ["a", "", ""]
assert f('"a,b",c') == ["a,b", "c"]
assert f('"say ""hi""",x') == ['say "hi"', "x"]
assert f(' a , b') == [" a ", " b"]
assert f('"",x') == ["", "x"]
try: f('a,"b')
except ValueError: pass
else: raise AssertionError
```

## write-05
### messy
Can you make me a small cache class in python, TTLCache(capacity, ttl). get(key, now) and put(key, value, now), I pass in the time myself so I can test it, it only ever goes up. stuff expires once its ttl old counting from the last put (so exactly ttl later = gone), and get gives None if its not there or expired. reading something does NOT make it live longer but it does count as using it. when its full and I put a new key, throw out everything expired first, and if thats not enough drop whatever was used longest ago. put counts as using it too
### prompt
Write a class `TTLCache(capacity, ttl)` with `get(key, now)` and `put(key, value, now)`. `now` is a number passed in by the caller and never goes backwards. An entry expires when `now - time_it_was_last_put >= ttl`. `get` returns None for a missing or expired entry. When `put` would exceed capacity, first remove all expired entries, and if it is still full, remove the least recently used one. Both `get` (when it finds a live entry) and `put` count as use, but `get` does not extend the expiry time.
### solution
```python
from collections import OrderedDict
class TTLCache:
    def __init__(self, capacity, ttl):
        self.c, self.ttl, self.d = capacity, ttl, OrderedDict()
    def get(self, key, now):
        if key not in self.d: return None
        v, t = self.d[key]
        if now - t >= self.ttl:
            del self.d[key]; return None
        self.d.move_to_end(key); return v
    def put(self, key, value, now):
        if key not in self.d and len(self.d) >= self.c:
            for k in [k for k, (_, t) in self.d.items() if now - t >= self.ttl]: del self.d[k]
            if len(self.d) >= self.c: self.d.popitem(last=False)
        self.d[key] = (value, now); self.d.move_to_end(key)
```
### tests
```python
c = TTLCache(2, 10)
c.put("a", 1, 0); c.put("b", 2, 1)
assert c.get("a", 2) == 1
c.put("c", 3, 3)
assert c.get("b", 3) is None and c.get("a", 9) == 1
assert c.get("a", 10) is None
c = TTLCache(2, 10)
c.put("old", 1, 0); c.put("new", 2, 5); c.get("old", 9)
c.put("x", 3, 10)
assert c.get("new", 11) == 2 and c.get("x", 11) == 3
c = TTLCache(1, 5); c.put("a", 1, 0); c.put("a", 2, 3)
assert c.get("a", 7) == 2 and c.get("a", 8) is None
```

## write-06
### messy
build_order(deps) please. deps is a dict like {"app": ["lib","db"], "lib": ["core"]} meaning app needs lib and db first. i want a list with everything in an order that works. db and core dont have their own entry there, that just means they need nothing, but they still have to be in the list. sometimes the same thing is listed twice by accident. whenever theres more than one that could go next pick the alphabetically first one so its the same every time. ValueError if its circular (or something needs itself)
### prompt
Write `build_order(deps)`. `deps` maps each package name to a list of packages it needs. A package that only appears inside a list has no needs of its own. Return a list with every package after the ones it needs. When several packages could come next, always take the alphabetically smallest. Raise ValueError if there is a cycle.
### solution
```python
import heapq
def build_order(deps):
    need = {k: set(v) for k, v in deps.items()}
    for v in deps.values():
        for x in v: need.setdefault(x, set())
    ready = [k for k, v in need.items() if not v]; heapq.heapify(ready); out = []
    while ready:
        k = heapq.heappop(ready); out.append(k)
        for o, v in need.items():
            if k in v:
                v.discard(k)
                if not v: heapq.heappush(ready, o)
    if len(out) != len(need): raise ValueError("cycle")
    return out
```
### tests
```python
assert build_order({}) == []
assert build_order({"app": ["lib", "db"], "lib": ["core"]}) == ["core", "db", "lib", "app"]
assert build_order({"b": [], "a": [], "c": ["a"]}) == ["a", "b", "c"]
assert build_order({"z": ["y", "y"]}) == ["y", "z"]
assert build_order({"a": ["z"], "b": []}) == ["b", "z", "a"]
for bad in ({"a": ["b"], "b": ["a"]}, {"a": ["a"]}):
    try: build_order(bad)
    except ValueError: pass
    else: raise AssertionError
```

## write-07
### messy
Need merge_settings(base, override) for config dicts, nested. override wins, but if both sides are dicts for the same key go inside and merge those the same way. lists just get replaced dont append. None in override means delete that key (also in the nested ones), and if the key wasnt there anyway just ignore it. return a new dict, and it cant share anything with the two inputs, last time someone edited the result and it changed our defaults
### prompt
Write `merge_settings(base, override)` for nested dictionaries. Return a new dictionary. When both sides have a dictionary under the same key, merge them the same way. Otherwise the override wins. If the override value is None, remove the key. Lists are replaced, not joined. Neither input may be changed, and changing the result later must not change the inputs.
### solution
```python
import copy
def merge_settings(base, override):
    out = copy.deepcopy(base)
    for k, v in override.items():
        if v is None: out.pop(k, None)
        elif isinstance(v, dict): out[k] = merge_settings(out[k] if isinstance(out.get(k), dict) else {}, v)
        else: out[k] = copy.deepcopy(v)
    return out
```
### tests
```python
b = {"a": 1, "n": {"x": 1, "y": [1]}, "gone": 5}
o = {"a": 2, "n": {"y": [2], "z": 3}, "gone": None}
r = merge_settings(b, o)
assert r == {"a": 2, "n": {"x": 1, "y": [2], "z": 3}}
r["n"]["y"].append(9); r["n"]["x"] = 7
assert b == {"a": 1, "n": {"x": 1, "y": [1]}, "gone": 5} and o["n"]["y"] == [2]
assert merge_settings({"a": 1}, {"a": {"b": 2}}) == {"a": {"b": 2}}
assert merge_settings({"a": {"b": 2}}, {"a": 1}) == {"a": 1}
assert merge_settings({"a": {"b": 1, "c": 2}}, {"a": {"b": None}}) == {"a": {"c": 2}}
assert merge_settings({}, {"missing": None}) == {}
r = merge_settings({"k": [1]}, {}); r["k"].append(2)
```

## write-08
### messy
i get this deeply nested json and want it flat for a spreadsheet. flatten(data): {"a": {"b": [10, {"c": 1}]}} should become {"a.b[0]": 10, "a.b[1].c": 1}. so dots for dicts and [n] for lists, lists inside lists too like a[0][1]. if theres an empty dict or empty list somewhere inside keep it as the value so we dont lose the column. top level is always a dict, {} just gives {}
### prompt
Write `flatten(data)` that turns nested dictionaries and lists into one flat dictionary. Dictionary keys are joined with dots and list positions are written in square brackets, so `{"a": {"b": [10, {"c": 1}]}}` gives `{"a.b[0]": 10, "a.b[1].c": 1}`. An empty dictionary or empty list inside the data is kept as a value. The top level is always a dictionary, and flattening `{}` gives `{}`.
### solution
```python
def flatten(data):
    out = {}
    def walk(v, path):
        if isinstance(v, dict) and v:
            for k, x in v.items(): walk(x, f"{path}.{k}" if path else str(k))
        elif isinstance(v, list) and v:
            for i, x in enumerate(v): walk(x, f"{path}[{i}]")
        else: out[path] = v
    if data: walk(data, "")
    return out
```
### tests
```python
assert flatten({"a": {"b": [10, {"c": 1}]}}) == {"a.b[0]": 10, "a.b[1].c": 1}
assert flatten({}) == {}
assert flatten({"a": {}, "b": []}) == {"a": {}, "b": []}
assert flatten({"a": [[1, 2], []]}) == {"a[0][0]": 1, "a[0][1]": 2, "a[1]": []}
assert flatten({"x": None, "y": "text"}) == {"x": None, "y": "text"}
```

## write-09
### messy
People are hammering our api. write RateLimiter(limit, window) with allow(user, now) that returns True or False. each user gets max `limit` requests in the last `window` seconds. now is seconds and never goes backwards. ones I refused shouldnt count against them. and if a request was exactly window seconds ago it doesnt count anymore. limit could be 0 = nobody gets in
### prompt
Write a class `RateLimiter(limit, window)` with a method `allow(user, now)`. It returns True if the user has had fewer than `limit` allowed requests in the last `window` seconds, and False otherwise. A request made exactly `window` seconds ago no longer counts. Refused requests do not count towards the limit. Users are independent, and `now` never goes backwards.
### solution
```python
from collections import defaultdict, deque
class RateLimiter:
    def __init__(self, limit, window):
        self.l, self.w, self.d = limit, window, defaultdict(deque)
    def allow(self, user, now):
        q = self.d[user]
        while q and now - q[0] >= self.w: q.popleft()
        if len(q) >= self.l: return False
        q.append(now); return True
```
### tests
```python
r = RateLimiter(2, 10)
assert [r.allow("a", t) for t in (0, 1, 2, 9, 10, 10, 11)] == [True, True, False, False, True, False, True]
assert r.allow("b", 11) is True
z = RateLimiter(0, 5); assert z.allow("a", 1) is False
```

## write-10
### messy
we promise delivery in X working days so i need add_business_days(start, days, holidays) in python. start is a datetime.date, holidays is a list of dates (or a set idk). skip sat, sun and the holidays. dont count the start day itself. days can be negative to go backwards. if days is 0 just give me back the same date even if its a sunday
### prompt
Write `add_business_days(start, days, holidays)`. `start` is a `datetime.date`, `days` is an integer that may be negative or zero, and `holidays` is a collection of dates. Move that many working days forward or back. Saturdays, Sundays and holidays are not working days. If `days` is 0, return `start` unchanged, even if it is a weekend. The start date itself is never counted.
### solution
```python
from datetime import timedelta
def add_business_days(start, days, holidays):
    step, left, d, off = (1 if days > 0 else -1), abs(days), start, set(holidays)
    while left:
        d += timedelta(days=step)
        if d.weekday() < 5 and d not in off: left -= 1
    return d
```
### tests
```python
from datetime import date as D
f = add_business_days
assert f(D(2026, 12, 18), 1, []) == D(2026, 12, 21)
assert f(D(2026, 12, 24), 1, [D(2026, 12, 25)]) == D(2026, 12, 28)
assert f(D(2026, 12, 21), -1, []) == D(2026, 12, 18)
assert f(D(2026, 12, 19), 0, []) == D(2026, 12, 19)
assert f(D(2026, 12, 19), 1, []) == D(2026, 12, 21)
assert f(D(2026, 12, 20), -2, [D(2026, 12, 18)]) == D(2026, 12, 16)
assert f(D(2026, 1, 1), 10, [D(2026, 1, 3)]) == D(2026, 1, 15)
```

## write-11
### messy
write wrap(text, width) which returns list of lines. NO textwrap, its for a course. split on any whitespace, fill up each line as much as possible with single spaces between. the tricky part is long words: if word is longer than width it starts on new line and you chop it in pieces of width, and then what is left at the end can have the next words after it on same line. example width 3 "hi abcdefgh ok" -> hi, abc, def, gh, ok. empty text gives empty list
### prompt
Write `wrap(text, width)` returning a list of lines, without using the textwrap module. Words are separated by any whitespace. Put as many words on each line as fit in `width` characters, with one space between them. A word longer than `width` starts on a new line and is cut into pieces of exactly `width` characters. Its last piece can be shorter, and following words may share that line. Text with no words gives an empty list.
### solution
```python
def wrap(text, width):
    lines, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) <= width: cur += " " + w; continue
        if cur: lines.append(cur)
        while len(w) > width: lines.append(w[:width]); w = w[width:]
        cur = w
    return lines + ([cur] if cur else [])
```
### tests
```python
assert wrap("", 5) == [] and wrap("  \n ", 5) == []
assert wrap("the quick brown fox", 9) == ["the quick", "brown fox"]
assert wrap("a  b\nc", 5) == ["a b c"]
assert wrap("hi abcdefgh ok", 3) == ["hi", "abc", "def", "gh", "ok"]
assert wrap("abcdefgh i j", 6) == ["abcdef", "gh i j"]
assert wrap("abcdef", 3) == ["abc", "def"]
assert wrap("abcdef g", 3) == ["abc", "def", "g"]
```

## write-12
### messy
trying to see what changed between two configs (nested dicts). diff_config(old, new) should give {"added": {...}, "removed": {...}, "changed": {...}} always with all three. keys are paths with dots like "db.port". added and removed have the value, changed has a tuple (old, new). only go deeper if its a dict on BOTH sides, so if a whole section got added just list it once with the whole dict as value. also important, 1 vs True and 1 vs 1.0 should show up as changed, python thinks those are equal and it bit us
### prompt
Write `diff_config(old, new)` for nested dictionaries. Return a dictionary with keys "added", "removed" and "changed". "added" and "removed" map dotted paths to values, and "changed" maps dotted paths to `(old_value, new_value)`. Only go inside a value when it is a dictionary on both sides. If a whole dictionary is added or removed, report it once at its own path. Values of different types, such as 1 and True or 1 and 1.0, count as changed.
### solution
```python
def diff_config(old, new):
    r = {"added": {}, "removed": {}, "changed": {}}
    def same(a, b):
        if type(a) is not type(b): return False
        if isinstance(a, dict): return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
        if isinstance(a, (list, tuple)): return len(a) == len(b) and all(map(same, a, b))
        return a == b
    def walk(a, b, pre):
        for k in a.keys() | b.keys():
            p = f"{pre}{k}"
            if k not in b: r["removed"][p] = a[k]
            elif k not in a: r["added"][p] = b[k]
            elif isinstance(a[k], dict) and isinstance(b[k], dict): walk(a[k], b[k], p + ".")
            elif not same(a[k], b[k]): r["changed"][p] = (a[k], b[k])
    walk(old, new, "")
    return r
```
### tests
```python
d = diff_config({"a": 1, "b": {"c": 2, "d": 3}, "x": 0}, {"a": 1, "b": {"c": 5, "e": 4}, "y": {"z": 1}})
assert d == {"added": {"b.e": 4, "y": {"z": 1}}, "removed": {"b.d": 3, "x": 0}, "changed": {"b.c": (2, 5)}}
assert diff_config({}, {}) == {"added": {}, "removed": {}, "changed": {}}
assert "a" in diff_config({"a": 1}, {"a": True})["changed"]
assert "a" in diff_config({"a": 1}, {"a": 1.0})["changed"]
assert diff_config({"a": {"b": 1}}, {"a": 2})["changed"] == {"a": ({"b": 1}, 2)}
assert diff_config({"a": [1, 2]}, {"a": [1, 2]})["changed"] == {}
```

## write-13
### messy
Need a function expand_pages(text) for a print dialog, user types stuff like 1-3, 7, 9-10 and I want back the sorted page numbers, no duplicates. ppl put spaces everywhere (also around the dash) so allow that. if its garbage throw ValueError, so nothing typed, 1,,2, 3-1, page 0, letters, 1-, 1-2-3, "1 2", things like that
### prompt
Write `expand_pages(text)` that turns a page selection such as "1-3, 7, 9-10" into a sorted list of page numbers without repeats. Spaces around numbers, dashes and commas are allowed. Pages start at 1. Raise ValueError for an empty selection, an empty item such as "1,,2", a range that goes backwards, page 0, or anything that is not a number or a range.
### solution
```python
import re
def expand_pages(text):
    out = set()
    for item in text.split(","):
        m = re.fullmatch(r"\s*([0-9]+)\s*(?:-\s*([0-9]+)\s*)?", item)
        if not m: raise ValueError(item)
        a = int(m[1]); b = int(m[2]) if m[2] else a
        if a < 1 or b < a: raise ValueError(item)
        out.update(range(a, b + 1))
    return sorted(out)
```
### tests
```python
assert expand_pages("1-3, 7, 9-10") == [1, 2, 3, 7, 9, 10]
assert expand_pages("5,1-6, 2") == [1, 2, 3, 4, 5, 6]
assert expand_pages(" 4 - 4 ") == [4]
for bad in ("", " ", "1,,2", "3-1", "0", "0-2", "a", "1-", "-3", "1-2-3", "1.5", "1 2"):
    try: expand_pages(bad)
    except ValueError: pass
    else: raise AssertionError(bad)
```

## write-14
### messy
want to log lists of ids without them being huge. summarise_ids(ids) -> string. e.g. [1,2,3,5,6,9] -> "1..3,5,6,9". so 3 or more in a row become first..last, just two in a row stay separate. no spaces. input can be unsorted, have duplicates and negative numbers. empty list -> empty string
### prompt
Write `summarise_ids(ids)` that turns a list of integers into a compact string. Sort them and drop repeats. Write a run of three or more consecutive numbers as "first..last" and list shorter runs one by one. Separate items with a comma and no space. Numbers may be negative. An empty list gives an empty string. For example, [1, 2, 3, 5, 6, 9] gives "1..3,5,6,9".
### solution
```python
def summarise_ids(ids):
    runs = []
    for n in sorted(set(ids)):
        if runs and runs[-1][-1] == n - 1: runs[-1].append(n)
        else: runs.append([n])
    return ",".join(f"{r[0]}..{r[-1]}" if len(r) > 2 else ",".join(map(str, r)) for r in runs)
```
### tests
```python
f = summarise_ids
assert f([1, 2, 3, 5, 6, 9]) == "1..3,5,6,9"
assert f([]) == "" and f([4]) == "4"
assert f([3, 1, 2, 2, 1]) == "1..3"
assert f([-3, -2, -1, 0, 5]) == "-3..0,5"
assert f([10, 11]) == "10,11"
```

## write-15
### messy
I need calculate(expression) that works out strings like "(2+3)*4" but our security person said absolutely no eval/exec and no ast module either. + - * / and brackets, decimals, spaces, normal precedence and left to right. minus in front of things has to work, -(2+1)*2, 2*-3, even 2--3 which is 5 (plus sign in front is fine too). always return a float. ValueError when its nonsense like "2+" or "2 3" or "(1" or empty, and just let 1/0 be the usual ZeroDivisionError
### prompt
Write `calculate(expression)` without using eval, exec or the ast module. Support numbers with optional decimals, + - * /, brackets, spaces, and a minus or plus sign in front of a number or bracket, including repeated ones such as "2--3". Multiplication and division come before addition and subtraction, and equal ones go left to right. Return a float. Raise ValueError for anything malformed, and let division by zero raise ZeroDivisionError.
### solution
```python
import re
def calculate(expression):
    toks = re.findall(r"\d+(?:\.\d+)?|[-+*/()]|\S", expression); pos = 0
    def peek(): return toks[pos] if pos < len(toks) else None
    def take():
        nonlocal pos
        pos += 1; return toks[pos - 1]
    def factor():
        t = peek()
        if t is None: raise ValueError("ended early")
        take()
        if t == "-": return -factor()
        if t == "+": return factor()
        if t == "(":
            v = total()
            if peek() != ")": raise ValueError("bracket")
            take(); return v
        if not t[0].isdigit(): raise ValueError(t)
        return float(t)
    def term():
        v = factor()
        while peek() in ("*", "/"): v = v * factor() if take() == "*" else v / factor()
        return v
    def total():
        v = term()
        while peek() in ("+", "-"): v = v + term() if take() == "+" else v - term()
        return v
    v = total()
    if peek() is not None: raise ValueError(peek())
    return v
```
### tests
```python
f = calculate
assert f("2 + 3 * 4") == 14 and f("(2+3)*4") == 20
assert f("8/4/2") == 1 and f("10-3-2") == 5
assert f("2--3") == 5 and f("-(2+1)*2") == -6 and f("2*-3") == -6
assert abs(f("0.1+0.2") - 0.3) < 1e-9
assert isinstance(f("4"), float)
for bad in ("", "2+", "(1", "1)", "2 3", "a", "*2", "()", "1..2"):
    try: f(bad)
    except ValueError: pass
    else: raise AssertionError(bad)
try: f("1/0")
except ZeroDivisionError: pass
else: raise AssertionError
```

## write-16
### messy
how do i match file paths against patterns like in gitignore but simpler? function matches(pattern, path) returns bool, cant use fnmatch/glob/pathlib bc they do slashes differently. ? = any one char but not /, * = anything incl nothing but not /, ** = anything including /. all other characters are just themselves, also . and [ and +. has to match the whole path, case matters. so *.py matches app.py but not src/app.py, **.py matches both
### prompt
Write `matches(pattern, path)` for file paths, without using fnmatch, glob or pathlib. `?` matches one character except "/". `*` matches any number of characters, including none, except "/". `**` matches any number of characters including "/". Every other character matches only itself, including "." and "[". The whole path must match. Matching is case sensitive.
### solution
```python
import re
def matches(pattern, path):
    out = ""
    for t in re.findall(r"\*\*|.", pattern, re.DOTALL):
        out += {"**": ".*", "*": "[^/]*", "?": "[^/]"}.get(t) or re.escape(t)
    return re.fullmatch(out, path, re.DOTALL) is not None
```
### tests
```python
m = matches
assert m("*.py", "app.py") and not m("*.py", "src/app.py")
assert m("**.py", "src/lib/app.py") and m("src/**", "src/a/b.txt")
assert m("src/*/x", "src/a/x") and not m("src/*/x", "src/a/b/x")
assert m("a?c", "abc") and not m("a?c", "a/c") and not m("a?c", "ac")
assert not m("a.c", "abc") and m("a[1]", "a[1]") and not m("a[1]", "a1")
assert not m("app", "app.py") and not m("App", "app") and m("", "")
assert m("a+b", "a+b") and not m("a+b", "aab")
```

## write-17b
### messy
Doing infinite scroll. page_of(items, limit, after=None): items are dicts with "id" (unique int, can be 0!!) and "created" (int). newest created first, if same created then the bigger id first. after = id of the last one the user already has, None for the first page. give me back (page, next_after), next_after is what I pass in next time or None when theres nothing left after this page. KeyError if after isnt in the list. the list I pass in isnt sorted, and dont change it, work on a copy. empty items -> ([], None)
### prompt
Write `page_of(items, limit, after=None)` for paging through records. `items` is a list of dictionaries, each with a unique integer "id" and an integer "created". Order them newest first by "created", and for ties by larger "id" first. `after` is the "id" of the last record the caller has seen, or None for the first page. Return `(page, next_after)`, where `next_after` is the "id" to pass next time, or None if there is nothing more. Raise KeyError if `after` is not in `items`.
### solution
```python
def page_of(items, limit, after=None):
    o = sorted(items, key=lambda r: (-r["created"], -r["id"]))
    i = 0
    if after is not None:
        ids = [r["id"] for r in o]
        if after not in ids: raise KeyError(after)
        i = ids.index(after) + 1
    page = o[i:i + limit]
    return page, page[-1]["id"] if page and i + limit < len(o) else None
```
### tests
```python
I = [{"id": i, "created": c} for i, c in ((1, 5), (2, 9), (3, 5), (4, 1))]
ids = lambda p: [r["id"] for r in p]
p, n = page_of(I, 2); assert ids(p) == [2, 3] and n == 3
p, n = page_of(I, 2, n); assert ids(p) == [1, 4] and n is None
p, n = page_of(I, 10); assert ids(p) == [2, 3, 1, 4] and n is None
assert page_of([], 3) == ([], None)
assert page_of(I, 2, 4) == ([], None)
assert ids(I) == [1, 2, 3, 4]
z = [{"id": 0, "created": 2}, {"id": 5, "created": 1}]
assert page_of(z, 1)[1] == 0 and ids(page_of(z, 1, 0)[0]) == [5]
try: page_of(I, 2, 99)
except KeyError: pass
else: raise AssertionError
```

## write-18
### messy
retry_delays(first, factor, longest, total) returns list of ints, how long to wait between retries. start with first, times factor every time, never more than longest (first can already be bigger than longest, then just use longest). keep going until they add up to exactly total, so cut the last one shorter if needed. like (1,2,8,20) -> [1,2,4,8,5]. all positive ints
### prompt
Write `retry_delays(first, factor, longest, total)` returning a list of waiting times. The first wait is `first`, and each wait is the previous one times `factor`, but never more than `longest`. Stop when the waits add up to `total`. If the next wait would pass `total`, shorten it so the sum is exactly `total`. All inputs are positive integers. Return integers.
### solution
```python
def retry_delays(first, factor, longest, total):
    out, w = [], min(first, longest)
    while total > 0:
        x = min(w, total); out.append(x); total -= x; w = min(w * factor, longest)
    return out
```
### tests
```python
f = retry_delays
assert f(1, 2, 8, 20) == [1, 2, 4, 8, 5]
assert f(1, 2, 8, 15) == [1, 2, 4, 8]
assert f(5, 2, 3, 7) == [3, 3, 1]
assert f(10, 2, 100, 4) == [4]
assert f(2, 1, 9, 6) == [2, 2, 2]
```

## write-19
### messy
I need parse_query(text) for the bit after the ? in a url, without urllib (micro runtime, doesn't have it). a=1&b=2&a=3 -> {"a": ["1","3"], "b": ["2"]}, so always lists, in order. split on the first = only, because values can have = in them. "flag" with no = is "". skip empties like &&. + is a space, and %XX is a byte in utf-8 so caf%C3%A9 is café, also in the names. if there's a % without two hex digits after it leave it alone (100% stays 100%)
### prompt
Write `parse_query(text)` for the part of a web address after the "?", without using urllib. Pairs are separated by "&", and each pair is split at its first "=". A name with no "=" has the value "". Decode "+" as a space and "%XX" as a byte, reading the bytes as UTF-8. Return a dictionary from name to a list of values in order. Skip empty pairs. A "%" that is not followed by two hexadecimal digits stays as it is.
### solution
```python
import re
def parse_query(text):
    def dec(s):
        b = s.replace("+", " ").encode()
        return re.sub(rb"%([0-9a-fA-F]{2})", lambda m: bytes([int(m[1], 16)]), b).decode("utf-8", "replace")
    out = {}
    for pair in text.split("&"):
        if pair:
            k, _, v = pair.partition("=")
            out.setdefault(dec(k), []).append(dec(v))
    return out
```
### tests
```python
q = parse_query
assert q("a=1&b=2&a=3") == {"a": ["1", "3"], "b": ["2"]}
assert q("") == {} and q("&&a=1&") == {"a": ["1"]}
assert q("flag&x=") == {"flag": [""], "x": [""]}
assert q("eq=a=b") == {"eq": ["a=b"]}
assert q("n=Jo+Li%20Ng") == {"n": ["Jo Li Ng"]}
assert q("c=caf%C3%A9&p=100%&z=%zz") == {"c": ["caf\u00e9"], "p": ["100%"], "z": ["%zz"]}
assert q("a%26b=1%2B1") == {"a&b": ["1+1"]}
```

## write-20
### messy
Simple email templates. render(template, values), so {{name}} gets replaced by values["name"] (str() it, and it might be 0 or None, still use it). {{name|friend}} uses friend if name isnt in there at all, keep the fallback text exactly incl spaces, can also be empty like {{y|}}. {{ name }} with spaces around the name is ok. names are letters numbers underscore. if its missing and no fallback -> KeyError. IMPORTANT whatever gets put in shouldnt be processed again, someone had {{ in their name lol. anything that isnt a proper placeholder like {{not ok!}} or {a} just stays
### prompt
Write `render(template, values)`. Replace `{{name}}` with `str(values["name"])`. `{{name|text}}` uses `text` exactly as written when the name is missing. Names are letters, digits and underscores, and spaces around the name are ignored. Inserted text is never processed again, even if it contains braces. Raise KeyError if a name is missing and has no fallback. Anything that is not a valid placeholder stays as it is.
### solution
```python
import re
def render(template, values):
    def sub(m):
        if m[1] in values: return str(values[m[1]])
        if m[2] is None: raise KeyError(m[1])
        return m[2]
    return re.sub(r"\{\{\s*([A-Za-z0-9_]+)\s*(?:\|(.*?))?\}\}", sub, template)
```
### tests
```python
r = render
assert r("Hi {{name}}!", {"name": "Jo"}) == "Hi Jo!"
assert r("{{ n }}", {"n": 0}) == "0"
assert r("{{x|none}}/{{y|}}", {}) == "none/"
assert r("{{x|a b }}", {}) == "a b "
assert r("{{x|no}}", {"x": None}) == "None"
assert r("{{a}}", {"a": "{{b}}", "b": 1}) == "{{b}}"
assert r("{{a}}", {"a": r"\1"}) == r"\1"
assert r("{a} {{not ok!}}", {}) == "{a} {{not ok!}}"
try: r("{{gone}}", {})
except KeyError: pass
else: raise AssertionError
```

## write-21
### messy
splitting a bill, split_bill(total_cents, weights). weights are ints >= 0, eg 100 with [1,1,1] -> [34,33,33]. must add up to exactly the total. everybody gets their share rounded down, then leftover cents go one each to whoever has the biggest remainder, if tied then whoever is earlier in the list. dont use floats, some totals are crazy big and it was off. all zeros or an empty list -> ValueError
### prompt
Write `split_bill(total_cents, weights)`. Divide a whole number of cents in proportion to a list of non-negative integer weights, and return a list of whole numbers that adds up to exactly `total_cents`. Start by rounding every exact share down. Give the leftover cents one each to the largest remainders, and break ties by the earlier position. Raise ValueError if the weights add up to zero. Use exact arithmetic, because totals can be very large.
### solution
```python
def split_bill(total_cents, weights):
    s = sum(weights)
    if s == 0: raise ValueError("no weight")
    out = [total_cents * w // s for w in weights]
    left = total_cents - sum(out)
    for i in sorted(range(len(weights)), key=lambda i: (-(total_cents * weights[i] % s), i))[:left]: out[i] += 1
    return out
```
### tests
```python
f = split_bill
assert f(100, [1, 1, 1]) == [34, 33, 33]
assert f(10, [3, 3, 4]) == [3, 3, 4]
assert f(5, [0, 1, 1]) == [0, 3, 2]
assert f(0, [1, 2]) == [0, 0]
assert f(7, [1, 5, 1]) == [1, 5, 1]
assert f(10, [1, 2, 4]) == [1, 3, 6]
big = 10**30 + 1
assert f(big, [1, 1]) == [5 * 10**29 + 1, 5 * 10**29]
for bad in ([], [0, 0]):
    try: f(1, bad)
    except ValueError: pass
    else: raise AssertionError
```

## write-22
### messy
for each meeting room i want to know how busy it gets. busiest(meetings) with a list of (room, start, end), gives a dict room -> (most meetings at the same time, when that first happened). if one ends at 5 and the next starts at 5 thats not overlapping. empty list = empty dict. not sorted btw
### prompt
Write `busiest(meetings)`. Each meeting is `(room, start, end)` with start < end, and a meeting ending at the same moment another starts does not overlap it. For each room, find the largest number of meetings running at once and the earliest time that number is reached. Return a dictionary from room to `(count, time)`.
### solution
```python
def busiest(meetings):
    ev, out = {}, {}
    for r, s, e in meetings: ev.setdefault(r, []).extend([(s, 1), (e, -1)])
    for r, xs in ev.items():
        n, best = 0, (0, None)
        for t, d in sorted(xs):
            n += d
            if n > best[0]: best = (n, t)
        out[r] = best
    return out
```
### tests
```python
assert busiest([]) == {}
assert busiest([("A", 1, 5), ("A", 2, 6), ("A", 5, 7), ("B", 1, 2)]) == {"A": (2, 2), "B": (1, 1)}
assert busiest([("A", 1, 2), ("A", 2, 3)]) == {"A": (1, 1)}
assert busiest([("A", 5, 9), ("A", 1, 3), ("A", 1, 4), ("A", 6, 8)]) == {"A": (2, 1)}
```

## write-23
### messy
clean_path(path) for linux paths, no os / pathlib as i have to do it for remote machines from windows. /a//b/./c/ -> /a/b/c. a/../b -> b. if it starts with / you cant go above the root so /../a is /a. but relative ones keep the .. when theres nothing left to remove, ../../a stays and a/../../b is ../b. nothing left = "/" if it was absolute, otherwise "." (also for empty string). and "..." is a real folder name, dont touch it
### prompt
Write `clean_path(path)` for Unix-style paths, without using os or pathlib. Collapse repeated slashes, remove "." parts, and let ".." remove the part before it. For a path starting with "/", ".." at the top is ignored. For any other path, a ".." that has nothing to remove is kept. Drop a trailing slash. If nothing is left, return "/" for paths that started with "/" and "." otherwise.
### solution
```python
def clean_path(path):
    root, out = path.startswith("/"), []
    for p in path.split("/"):
        if p in ("", "."): continue
        if p == "..":
            if out and out[-1] != "..": out.pop()
            elif not root: out.append(p)
        else: out.append(p)
    return "/" + "/".join(out) if root else "/".join(out) or "."
```
### tests
```python
c = clean_path
assert c("/a//b/./c/") == "/a/b/c" and c("a/../b") == "b"
assert c("/../a") == "/a" and c("../../a") == "../../a"
assert c("a/../../b") == "../b" and c("/") == "/" and c("") == "."
assert c("a/..") == "." and c("/a/..") == "/" and c("//a") == "/a"
assert c("...") == "..." and c("a/...") == "a/..."
```

## write-24
### messy
histogram(values, edges) without numpy. edges like [0,2,4], sorted, at least 2. first bucket is 0<=v<2, next 2<=v<4, but the very last one also includes its top edge so 4 goes in there. return (counts, below, above), below/above are how many fell outside (inf can happen). None and nan just ignore. we have about a million values and thousands of edges so dont loop over the edges for every value
### prompt
Write `histogram(values, edges)`. `edges` is an increasing list of at least two numbers. Bucket i holds values with `edges[i] <= value < edges[i+1]`, except that the last bucket also includes its upper edge. Return `(counts, below, above)`, where below and above count the values outside the edges. Skip None and NaN completely. It must be fast for a million values and thousands of edges.
### solution
```python
from bisect import bisect_right
def histogram(values, edges):
    c, lo, hi = [0] * (len(edges) - 1), 0, 0
    for v in values:
        if v is None or v != v: continue
        if v < edges[0]: lo += 1
        elif v > edges[-1]: hi += 1
        elif v == edges[-1]: c[-1] += 1
        else: c[bisect_right(edges, v) - 1] += 1
    return c, lo, hi
```
### tests
```python
h = histogram
assert h([0, 1, 2, 3, 4, -1, 5], [0, 2, 4]) == ([2, 3], 1, 1)
assert h([], [0, 1]) == ([0], 0, 0)
assert h([None, float("nan"), 1], [0, 1]) == ([1], 0, 0)
assert h([float("inf"), float("-inf")], [0, 1]) == ([0], 1, 1)
import time; t = time.time()
r = h([i % 5000 for i in range(400000)], list(range(5001))); assert sum(r[0]) == 400000 and time.time() - t < 4
```

## write-25
### messy
we install services in waves. install_batches(needs), needs = {"web": ["api","db"], "api": ["db"], "db": []}, every service is a key. return list of lists, each wave sorted alphabetically, everything as early as possible but after what it depends on -> [["db"],["api"],["web"]]. if theres a loop raise ValueError and put in the message only the ones that cant be installed (in the loop or waiting on it), alphabetical, like "a, b, c". dont mention the ones that would be fine
### prompt
Write `install_batches(needs)`. `needs` maps every service to a list of services it depends on, and every service appears as a key. Return a list of batches, where each batch is an alphabetically sorted list. Each service goes in the earliest batch possible, with everything it depends on in earlier batches. If some services can never be installed because of a cycle, raise ValueError whose message contains the names of exactly those services that are in a cycle or depend on one, in alphabetical order, separated by ", ".
### solution
```python
def install_batches(needs):
    left, done, out = {k: set(v) for k, v in needs.items()}, set(), []
    while left:
        b = sorted(k for k, v in left.items() if v <= done)
        if not b: raise ValueError(", ".join(sorted(left)))
        out.append(b); done |= set(b)
        for k in b: del left[k]
    return out
```
### tests
```python
f = install_batches
assert f({}) == []
assert f({"web": ["api", "db"], "api": ["db"], "db": [], "log": []}) == [["db", "log"], ["api"], ["web"]]
try: f({"ok": [], "a": ["b"], "b": ["a"], "c": ["a", "ok"], "z": ["ok"]})
except ValueError as e: assert "a, b, c" in str(e) and "ok" not in str(e) and "z" not in str(e)
else: raise AssertionError
```

## write-26
### messy
Text buffer class with undo for a little editor. Editor(), starts empty. insert(position, text), delete(start, end), text() gives the text, undo() and redo() one step, return True if it did something else False. typing something new after undo kills the redo like in any editor. but if a change doesnt actually change the text (insert "" or delete(2,2)) act like it never happened, no undo step and redo stays. bad positions (negative, past the end, start > end) -> IndexError and nothing changes
### prompt
Write a class `Editor` holding text, starting empty. `insert(position, text)` and `delete(start, end)` change it, `text()` returns it, and `undo()` and `redo()` step back and forward one change. They return True if they did something and False if there was nothing to do. A new change clears anything that could be redone. Changes that leave the text the same, such as inserting "", are not recorded and do not clear redo. Raise IndexError, changing nothing, if a position is negative or past the end, or if start > end.
### solution
```python
class Editor:
    def __init__(self): self.t, self.u, self.r = "", [], []
    def text(self): return self.t
    def _set(self, new):
        if new != self.t: self.u.append(self.t); self.r = []; self.t = new
    def insert(self, position, text):
        if not 0 <= position <= len(self.t): raise IndexError(position)
        self._set(self.t[:position] + text + self.t[position:])
    def delete(self, start, end):
        if not 0 <= start <= end <= len(self.t): raise IndexError((start, end))
        self._set(self.t[:start] + self.t[end:])
    def undo(self):
        if not self.u: return False
        self.r.append(self.t); self.t = self.u.pop(); return True
    def redo(self):
        if not self.r: return False
        self.u.append(self.t); self.t = self.r.pop(); return True
```
### tests
```python
e = Editor(); assert e.text() == "" and e.undo() is False and e.redo() is False
e.insert(0, "hello"); e.insert(5, "!"); e.delete(0, 1); assert e.text() == "ello!"
assert e.undo() is True and e.text() == "hello!"
e.insert(0, ""); e.delete(2, 2); assert e.redo() is True and e.text() == "ello!"
e.undo(); e.undo(); e.insert(0, "x"); assert e.text() == "xhello" and e.redo() is False
for call in (lambda: e.insert(-1, "a"), lambda: e.insert(7, "a"), lambda: e.delete(3, 2), lambda: e.delete(0, 9)):
    try: call()
    except IndexError: pass
    else: raise AssertionError
assert e.text() == "xhello"
```

## write-27
### messy
read_config(text), little ini style files but configparser is too strict/weird for us so please by hand. [section] and key = value, returns dict of dicts. blank lines ignored, and lines starting with # or ; (maybe spaces before). trim everything. split at first = only bc passwords. "a = 1 # kept" keeps the comment, thats fine. same section twice = continue it, same key twice = last one. keys at the top before any section go under "" but only have "" in the result if there are some. empty sections should still be there. any other line, or one with no key like "= 5", ValueError with the line number in it (first line is 1)
### prompt
Write `read_config(text)` without using configparser. Lines look like `[section]` or `key = value`. Ignore blank lines and lines whose first visible character is "#" or ";". Trim spaces around section names, keys and values. Split at the first "=". Keys before any section go under the section "". If a section appears again, continue it. If a key repeats in a section, the last one wins. Return a dictionary of dictionaries that includes empty sections, but include "" only if it has keys. Raise ValueError with the line number, counting from 1, in the message for any other line, including one with an empty key.
### solution
```python
def read_config(text):
    out, sec = {}, ""
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line[0] in "#;": continue
        if line[0] == "[" and line[-1] == "]": sec = line[1:-1].strip(); out.setdefault(sec, {}); continue
        k, eq, v = line.partition("=")
        if not eq or not k.strip(): raise ValueError(f"line {n}")
        out.setdefault(sec, {})[k.strip()] = v.strip()
    return out
```
### tests
```python
t = "top = 1\n\n# note\n[ db ]\nhost = a=b\n ; x\nport=\n[empty]\n[db]\nhost = z\n"
assert read_config(t) == {"": {"top": "1"}, "db": {"host": "z", "port": ""}, "empty": {}}
assert read_config("") == {}
assert read_config("a = 1 # kept") == {"": {"a": "1 # kept"}}
for bad, n in (("a=1\nnope", "2"), ("\n\n= 5", "3"), ("[open", "1")):
    try: read_config(bad)
    except ValueError as e: assert n in str(e)
    else: raise AssertionError(bad)
```

## write-28
### messy
Smooth a sensor signal: rolling_median(values, size) gives list of the median of each window of size neighbours, in order. even size -> average of the middle two. fewer values than size -> []. size under 1 -> ValueError. its 100k values with size 1000 and my version that sorts every window takes forever, needs to be a few secs max
### prompt
Write `rolling_median(values, size)` returning a list with the median of every group of `size` neighbouring values, in order. For an even size, the median is the average of the two middle values. If there are fewer values than `size`, return an empty list. Raise ValueError if `size` is less than 1. It must handle 100,000 values with a size of 1,000 in a few seconds.
### solution
```python
from bisect import bisect_left, insort
def rolling_median(values, size):
    if size < 1: raise ValueError(size)
    w, out, m = [], [], size // 2
    for i, v in enumerate(values):
        insort(w, v)
        if i >= size: del w[bisect_left(w, values[i - size])]
        if i >= size - 1: out.append(w[m] if size % 2 else (w[m - 1] + w[m]) / 2)
    return out
```
### tests
```python
f = rolling_median
assert f([1, 5, 2, 8, 3], 3) == [2, 5, 3]
assert f([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5]
assert f([1, 2], 3) == [] and f([], 1) == [] and f([4, 4, 4], 1) == [4, 4, 4]
try: f([1], 0)
except ValueError: pass
else: raise AssertionError
import random, time; random.seed(1); x = [random.random() for _ in range(100000)]
t = time.time(); r = f(x, 1000); assert len(r) == 99001 and time.time() - t < 6
```

## write-29
### messy
got api errors that point to a field with strings like /a/b/0 and i need the value. lookup(data, pointer) on dicts and lists. "" is the whole thing. always starts with / otherwise ValueError. "/" on its own means the key "" (empty string). ~1 in a part means / and ~0 means ~ (so ~01 is ~1, careful with the order). for lists its the index, only plain digits, so no -1 and no 01. if it doesnt exist KeyError, also if you try to go into a number or something
### prompt
Write `lookup(data, pointer)` for JSON Pointers. "" returns the whole data. Otherwise the pointer must start with "/", and each part between slashes goes one level deeper. In a part, "~1" means "/" and "~0" means "~", so "~01" means "~1". For a list, the part must be a position written without a sign or extra leading zeros. Raise KeyError if the place does not exist, and ValueError if a non-empty pointer does not start with "/".
### solution
```python
import re
def lookup(data, pointer):
    if pointer == "": return data
    if pointer[0] != "/": raise ValueError(pointer)
    for p in pointer[1:].split("/"):
        p = p.replace("~1", "/").replace("~0", "~")
        if isinstance(data, dict):
            if p not in data: raise KeyError(p)
            data = data[p]
        elif isinstance(data, list):
            if not re.fullmatch(r"0|[1-9][0-9]*", p) or int(p) >= len(data): raise KeyError(p)
            data = data[int(p)]
        else: raise KeyError(p)
    return data
```
### tests
```python
d = {"a": {"b": [10, {"c": None}]}, "": 5, "x/y": 1, "m~n": 2, "~1": 3, "0": "zero"}
f = lookup
assert f(d, "") is d and f(d, "/") == 5 and f(d, "/a/b/0") == 10 and f(d, "/a/b/1/c") is None
assert f(d, "/x~1y") == 1 and f(d, "/m~0n") == 2 and f(d, "/~01") == 3 and f(d, "/0") == "zero"
for bad in ("/no", "/a/b/2", "/a/b/-1", "/a/b/01", "/a/b/x", "/a/b/0/z", "/x~1y/0"):
    try: f(d, bad)
    except KeyError: pass
    else: raise AssertionError(bad)
try: f(d, "a")
except ValueError: pass
else: raise AssertionError
```

## write-30
### messy
When does my job run next? next_run(schedule, hour, minute) with schedule like cron but only minutes and hours: "*/15 9-17" , "0 9", "5,35 *". items separated by commas, each is * or a number or a range 9-17, and * or a range can have /step (steps count from the start of the range, 9-17/4 is 9,13,17). number with a step like 5/2 isnt allowed. return (hour, minute) of the next one strictly after the time I give, going to the next day if needed. if the schedule is wrong ValueError: minutes over 59, hours over 23, 5-1, /0, missing part, extra part, spaces after commas, letters
### prompt
Write `next_run(schedule, hour, minute)` for a daily schedule written as "minutes hours". Each side is a comma-separated list of items, and an item is `*`, a number, a range such as "9-17", or either `*` or a range followed by a step, such as "*/15" or "9-17/2". A step starts counting from the beginning of its range, and `*` starts at 0. Return the first `(hour, minute)` strictly after the given time, wrapping to the next day if needed. Raise ValueError for a malformed schedule or numbers out of range, a backwards range, or a step of 0.
### solution
```python
import re
def next_run(schedule, hour, minute):
    def field(text, top):
        out = set()
        for item in text.split(","):
            m = re.fullmatch(r"(?:(\*)|([0-9]+)-([0-9]+))(?:/([0-9]+))?|([0-9]+)", item)
            if not m: raise ValueError(item)
            if m[5]: a = b = int(m[5])
            else: a, b = (0, top) if m[1] else (int(m[2]), int(m[3]))
            step = int(m[4]) if m[4] else 1
            if step == 0 or a > b or b > top: raise ValueError(item)
            out.update(range(a, b + 1, step))
        return out
    parts = schedule.split()
    if len(parts) != 2: raise ValueError(schedule)
    ms, hs = field(parts[0], 59), field(parts[1], 23)
    times = sorted((h, m) for h in hs for m in ms)
    return next((t for t in times if t > (hour, minute)), times[0])
```
### tests
```python
f = next_run
assert f("0 9", 8, 0) == (9, 0) and f("0 9", 9, 0) == (9, 0)
assert f("*/15 9-17", 9, 50) == (10, 0) and f("*/15 9-17", 17, 45) == (9, 0)
assert f("5,35 *", 23, 40) == (0, 5) and f("30 9-17/4", 9, 30) == (13, 30)
assert f("* *", 23, 59) == (0, 0) and f("10-20/7 0", 0, 10) == (0, 17)
for bad in ("", "0", "60 1", "0 24", "a 1", "5-1 1", "*/0 1", "1, 2", "0 1 2", "-1 2", "5/2 1"):
    try: f(bad, 0, 0)
    except ValueError: pass
    else: raise AssertionError(bad)
```
