# Explain: help someone understand code

Written for this project. The judge sees the key point, and the models never do.

## explain-01
### prompt
Why does calling add(1) and then add(2) give [1, 2] the second time?

```
def add(item, box=[]):
    box.append(item)
    return box
```
### key point
The default list is created once, when the function is defined, and shared by every call that doesn't pass its own.

## explain-02
### prompt
Why do both rows change?

```
a = [[0] * 3] * 2
a[0][0] = 5
print(a)
```
### key point
The outer * 2 repeats a reference to the same inner list, so both rows are one object. The inner * 3 is harmless because numbers can't be changed in place.

## explain-03
### prompt
This fails with 'I/O operation on closed file'. Why?

```
def read(path):
    with open(path) as f:
        return (line.strip() for line in f)

for line in read('x.txt'):
    print(line)
```
### key point
The generator only reads when the loop asks for a line, and by then the function has returned and the with block has closed the file.

## explain-04
### prompt
Why does add(1) raise UnboundLocalError when total exists?

```
total = 0
def add(n):
    total += n
```
### key point
Assigning to total inside the function makes it a local name throughout the function, so += reads a local that has no value yet.

## explain-05
### prompt
Why is this False, and does it mean Python's arithmetic is broken?

```
print(0.1 + 0.2 == 0.3)
```
### key point
0.1, 0.2 and 0.3 can't be stored exactly in binary floating point, so tiny rounding errors differ. It is normal floating-point behaviour in most languages, not a Python bug.

## explain-06
### prompt
Why is 2 still in the list?

```
nums = [1, 2, 3, 4]
for n in nums:
    if n % 2 == 0 or n == 1:
        nums.remove(n)
print(nums)
```
### key point
Removing 1 shifts 2 into position 0 while the loop moves on to position 1, so 2 is never looked at.

## explain-07
### prompt
A teammate says this always prints 400000 because Python has a global lock. Are they right to rely on that?

```
import threading
count = 0
def work():
    global count
    for _ in range(100000):
        count += 1

ts = [threading.Thread(target=work) for _ in range(4)]
[t.start() for t in ts]; [t.join() for t in ts]
print(count)
```
### key point
No. count += 1 is a read, an add and a write, and threads can switch between those steps, so updates can be lost. The global lock doesn't make the whole statement atomic, even if a run happens to print 400000. A lock is needed.

## explain-08
### prompt
It's async, so why does loading 10 items take 10 times as long as loading one?

```
async def load(ids):
    out = []
    for i in ids:
        out.append(await fetch(i))
    return out
```
### key point
Each await inside the loop finishes before the next fetch starts, so the requests run one after another. Running them together needs something like asyncio.gather or tasks.

## explain-09
### prompt
Why are customers with no paid orders missing, even though this is a LEFT JOIN?

```
SELECT c.name, COUNT(o.id)
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.status = 'paid'
GROUP BY c.id, c.name;
```
### key point
For customers with no order, o.status is NULL, so the WHERE condition removes those rows after the join, and it acts like an inner join. The condition belongs in the ON clause.

## explain-10
### prompt
This returned rows until one team had no manager. Now it returns nothing. Why?

```
SELECT * FROM users WHERE id NOT IN (SELECT manager_id FROM teams);
```
### key point
One NULL in the subquery makes NOT IN evaluate to unknown for every user that isn't otherwise matched, so no row passes. NOT EXISTS or filtering out NULLs avoids it.

## explain-11
### prompt
Why does this JavaScript print 3 three times, and why does changing var to let fix it?

```
for (var i = 0; i < 3; i++) {
  setTimeout(() => console.log(i), 0);
}
```
### key point
var gives one i shared by all the callbacks, which run after the loop has ended with i at 3. let creates a new i for each time round the loop.

## explain-12
### prompt
What order does this print in, and why?

```
console.log('a');
setTimeout(() => console.log('b'), 0);
Promise.resolve().then(() => console.log('c'));
console.log('d');
```
### key point
It prints a, d, c, b. Ordinary code finishes first, then promise callbacks (microtasks), and only then timers.

## explain-13
### prompt
Why does the last line raise 'unhashable type'?

```
class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y
    def __eq__(self, other):
        return (self.x, self.y) == (other.x, other.y)

seen = {Point(1, 2)}
```
### key point
Defining __eq__ without __hash__ makes Python set __hash__ to None, because equal objects must have equal hashes. A matching __hash__ based on x and y is needed.

## explain-14
### prompt
Why is fib(40) so slow, and why would adding @functools.lru_cache fix it?

```
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)
```
### key point
The same smaller values are recomputed over and over, so the number of calls grows exponentially. Caching means each value is computed once, so the work grows roughly in line with n.

## explain-15
### prompt
This is fine for 100 numbers and far too slow for 100,000. Why?

```
def find_pairs(xs, target):
    return [(a, b) for i, a in enumerate(xs) for b in xs[i + 1:] if a + b == target]
```
### key point
It checks every pair, so the work grows with the square of the list length: 1,000 times more numbers means about 1,000,000 times more work.

## explain-16
### prompt
A reviewer blocked this. What are they worried about?

```
q = f"SELECT * FROM users WHERE name = '{name}'"
db.execute(q)
```
### key point
SQL injection: name is pasted into the query, so a crafted value can change what the query does. Parameterised queries keep the value separate from the SQL.

## explain-17
### prompt
This compares two secret tokens (as bytes). Why not just use a == b?

```
def same(a, b):
    if len(a) != len(b):
        return False
    result = 0
    for x, y in zip(a, b):
        result |= x ^ y
    return result == 0
```
### key point
== can stop at the first different byte, so its timing can leak how much of a guess is right. This always looks at every byte, so for equal lengths the time doesn't depend on where they differ.

## explain-18
### prompt
Orders are sometimes missing and the logs are empty. How does this code explain that?

```
try:
    save(order)
except Exception:
    pass
```
### key point
Any error from save is caught and thrown away, so a failed save looks the same as a successful one and nothing is logged.

## explain-19
### prompt
In production, which runs `python -O`, negative prices get through. Why?

```
def total(prices):
    assert all(p >= 0 for p in prices), 'negative price'
    return sum(prices)
```
### key point
The -O option removes assert statements, so the check never runs. Input checks should raise an exception such as ValueError instead.

## explain-20
### prompt
Why does the last command complain that the branch is not fully merged?

```
git checkout main
git merge --squash feature
git commit -m "Add feature"
git branch -d feature
```
### key point
A squash merge makes one new commit on main with no link to the feature branch's commits, so git can't see that they were merged. The changes are there, but the history isn't, so deleting needs -D.

## explain-21
### prompt
Why does changing one line of main.py make this image reinstall every package?

```
FROM python:3.12
COPY . /app
RUN pip install -r /app/requirements.txt
CMD ["python", "/app/main.py"]
```
### key point
COPY . brings in all the files, so any change invalidates that layer and every layer after it, including pip install. Copying requirements.txt and installing before copying the rest keeps the install cached.

## explain-22
### prompt
Why does the second print show an empty list?

```
def countdown(n):
    while n:
        yield n
        n -= 1

c = countdown(3)
print(list(c))
print(list(c))
```
### key point
A generator can only be used up once. The first list() ran it to the end, and it doesn't restart. Calling countdown(3) again makes a fresh one.

## explain-23
### prompt
In standard Python (CPython) this prints True and then False. Why, and what should be used instead?

```
a = 256
b = 256
print(a is b)
x = int('257')
y = int('257')
print(x is y)
```
### key point
`is` checks whether two names are the same object, not whether the values are equal. CPython happens to reuse small integers from -5 to 256. Use == to compare values.

## explain-24
### prompt
Why does teaching one dog a trick teach it to all of them?

```
class Dog:
    tricks = []
    def learn(self, t):
        self.tricks.append(t)
```
### key point
tricks belongs to the class, so there is one list shared by every dog, and append changes that list. Creating self.tricks in __init__ gives each dog its own.

## explain-25
### prompt
The queue promises to deliver each event at least once. What could go wrong here?

```
def handler(event):
    charge(event['card'], event['amount'])
    mark_done(event['id'])
```
### key point
An event can arrive more than once, for example if the handler crashes after charge but before mark_done, so a customer could be charged twice. The charge needs to be idempotent, for example by using the event id as a key.

## explain-26
### prompt
Why does this Go program stop with 'all goroutines are asleep - deadlock!'?

```
func main() {
    ch := make(chan int)
    ch <- 1
    fmt.Println(<-ch)
}
```
### key point
The channel has no buffer, so the send waits for a receiver, but the only receiver is on the next line of the same goroutine and is never reached. A second goroutine or a buffered channel fixes it.

## explain-27
### prompt
After this, b['tags'] has 'y' but c['tags'] doesn't. Why?

```
import copy
a = {'tags': ['x']}
b = a.copy()
c = copy.deepcopy(a)
a['tags'].append('y')
```
### key point
copy() is shallow: b is a new dictionary but it holds the same inner list as a. deepcopy also copies the list, so c is fully separate.

## explain-28
### prompt
Why does the second call not say 'Hi Jo'?

```
const user = { name: 'Jo', greet() { return 'Hi ' + this.name; } };
const g = user.greet;
console.log(user.greet());
console.log(g());
```
### key point
`this` depends on how a function is called. g() is called without an object in front of it, so this is no longer user (it's undefined in strict mode, or the global object otherwise). bind or an arrow wrapper keeps the link.

## explain-29
### prompt
What is the point of the growing waits and the random part?

```
def retry(fn):
    for wait in (1, 2, 4, 8):
        try:
            return fn()
        except TimeoutError:
            time.sleep(wait + random.random())
    raise RuntimeError('gave up')
```
### key point
Growing waits give a struggling service time to recover. The random part spreads clients out, so they don't all retry at the same moment and overload it again.

## explain-30
### prompt
created_at has an index. Why is this query still slow on a huge table?

```
SELECT * FROM events
WHERE DATE(created_at) = '2026-12-01';
```
### key point
Wrapping the column in DATE() means the ordinary index on created_at can't be used to jump to the right rows, so the database computes it for row after row. A range such as created_at >= '2026-12-01' AND created_at < '2026-12-02' can use the index.
