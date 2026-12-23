# Explain: help someone understand code

Written for this project. The judge sees the key point, and the models never do.

## explain-01
### messy
Why does add(1) then add(2) give me [1, 2]?? I never passed a list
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
### messy
i only changed the first row. why did both change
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
### messy
ValueError: I/O operation on closed file. but its inside the with??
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
### messy
UnboundLocalError when i call add(1). total is right there at the top so i dont get it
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
### messy
This prints False lol. is python broken
### prompt
Why is this False, and does it mean Python's arithmetic is broken?

```
print(0.1 + 0.2 == 0.3)
```
### key point
0.1, 0.2 and 0.3 can't be stored exactly in binary floating point, so tiny rounding errors differ. It is normal floating-point behaviour in most languages, not a Python bug.

## explain-06
### messy
[code]

prints [2, 3]. 2 is even why is it still there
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
### messy
My coworker says this always gives 400000 because of the GIL so we dont need a lock. it does print 400000 when I run it. is he right, can we rely on that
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
### messy
made it async but loading 10 things still takes 10x as long as loading 1, whats the point then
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
### messy
supposed to list all customers with their number of paid orders, 0 if they have none. thats why i did LEFT JOIN. but the ones with none arent there at all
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
### messy
worked for months, now returns nothing, no error. only thing that changed is we added a team that doesnt have a manager yet
### prompt
This returned rows until one team had no manager. Now it returns nothing. Why?

```
SELECT * FROM users WHERE id NOT IN (SELECT manager_id FROM teams);
```
### key point
One NULL in the subquery makes NOT IN evaluate to unknown for every user that isn't otherwise matched, so no row passes. NOT EXISTS or filtering out NULLs avoids it.

## explain-11
### messy
Why 3 3 3 and not 0 1 2. someone online said use let and that works but why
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
### messy
What order does this print and why, the timeout is 0 so I thought b would be second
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
### messy
TypeError: unhashable type: 'Point'. it worked before i added the __eq__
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
### messy
fib(40) takes forever on my laptop. friend said put @functools.lru_cache on it and now its instant, what is it doing
### prompt
Why is fib(40) so slow, and why would adding @functools.lru_cache fix it?

```
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)
```
### key point
The same smaller values are recomputed over and over, so the number of calls grows exponentially. Caching means each value is computed once, so the work grows roughly in line with n.

## explain-15
### messy
fine in my tests (100 numbers), in production with 100k it never finishes. whats wrong with it
### prompt
This is fine for 100 numbers and far too slow for 100,000. Why?

```
def find_pairs(xs, target):
    return [(a, b) for i, a in enumerate(xs) for b in xs[i + 1:] if a + b == target]
```
### key point
It checks every pair, so the work grows with the square of the list length: 1,000 times more numbers means about 1,000,000 times more work.

## explain-16
### messy
Got my PR rejected with "no way, see bobby tables". it works fine though?? What do they mean
### prompt
A reviewer blocked this. What are they worried about?

```
q = f"SELECT * FROM users WHERE name = '{name}'"
db.execute(q)
```
### key point
SQL injection: name is pasted into the query, so a crafted value can change what the query does. Parameterised queries keep the value separate from the SQL.

## explain-17
### messy
Found this in our codebase for checking tokens. why is it so complicated, why not just a == b. can I simplify it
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
### messy
some orders just never show up and theres nothing in the logs, whats going on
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
### messy
we have a check for negative prices but they still get through in production. works locally. prod starts it with python -O if that matters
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
### messy
Git says error: the branch 'feature' is not fully merged. but I literally just merged it?? Are my changes gone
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
### messy
Every time I change one line in main.py docker build installs all the packages again and it takes 5 min. why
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
### messy
First print works second one is empty, same variable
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
### messy
256 is 256 but 257 isnt 257?? prints True then False. what am i supposed to use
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
### messy
Taught one dog to sit and now all of them can sit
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
### messy
queue docs say "at least once delivery". is this ok or do i need to worry about something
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
### messy
Fatal error: all goroutines are asleep - deadlock!

[code]

new to go. I send 1 and then I read it, whats the problem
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
### messy
b and c are both copies of a right. so why does b have 'y' in it and c not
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
### messy
first one prints Hi Jo, second one doesnt. its the same function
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
### messy
What is this wait stuff for, and why the random? Can I just retry straight away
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
### messy
Query takes 40 seconds. there IS an index on created_at, I checked
### prompt
created_at has an index. Why is this query still slow on a huge table?

```
SELECT * FROM events
WHERE DATE(created_at) = '2026-12-01';
```
### key point
Wrapping the column in DATE() means the ordinary index on created_at can't be used to jump to the right rows, so the database computes it for row after row. A range such as created_at >= '2026-12-01' AND created_at < '2026-12-02' can use the index.
