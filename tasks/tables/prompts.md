# Tables: questions about data someone pasted

The data is made up. Each solution works the answer out from the table, and `python -m exam check` runs it again.

## tables-01
### messy
whats our total sales from this, only the ones actually paid. qty times unit price
### data
```
order,date,customer,region,product,qty,unit_price,status
A1041,2026-10-27,Tarn,west,Shelf,3,120,paid
A1042,2026-10-14,Harlow,EAST,Shelf,10,120,pending
A1043,2026-09-25,Odessa Ltd,South,Chair,4,85,paid
A1044,2026-11-11,Tarn,South,Shelf,12,120,paid
A1045,2026-09-27,Harlow,West,Chair,2,85,pending
A1046,2026-11-15,Brook & Co,West,Desk,4,240,paid
A1047,2026-09-08,Pinecrest,East,Lamp,7,32,refunded
A1048,2026-09-21,Tarn,west,Shelf,8,120,pending
A1049,2026-10-05,Pinecrest,West,Shelf,11,120,paid
A1050,2026-10-15,Brook & Co,East,Desk,12,240,refunded
A1051,2026-10-01,Tarn,North,Chair,3,85,refunded
A1052,2026-11-11,Odessa Ltd,North,Desk,6,240,refunded
A1053,2026-09-14,Odessa Ltd,west,Lamp,7,32,paid
A1054,2026-10-13,Brook & Co,west,Chair,5,85,pending
A1055,2026-09-03,Pinecrest,North,Shelf,12,120,paid
A1056,2026-11-23,Pinecrest,East,Lamp,10,32,refunded
A1057,2026-11-09,Tarn,East,Shelf,9,120,refunded
A1058,2026-10-16,Tarn,East,Desk,10,240,paid
A1059,2026-10-14,Pinecrest,East,Desk,3,240,pending
A1060,2026-10-10,Harlow,west,Lamp,8,32,pending
A1061,2026-09-08,Brook & Co,EAST,Chair,6,85,paid
A1062,2026-10-27,Brook & Co,East,Chair,3,85,paid
A1063,2026-09-03,Harlow,west,Desk,11,240,paid
A1064,2026-11-05,Harlow,East,Shelf,6,120,paid
A1065,2026-11-04,Brook & Co,EAST,Desk,12,240,pending
A1066,2026-10-07,Pinecrest,East,Shelf,2,120,paid
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
line = lambda x: int(x['qty']) * int(x['unit_price'])
print(sum(line(x) for x in rows if x['status'] == 'paid'))
```
### answer
number 12849 exactly

## tables-02
### messy
how much did the west region order in total (all statuses, money not pieces). someone typed west in different ways, its all the same region
### data
```
order,date,customer,region,product,qty,unit_price,status
A1041,2026-10-27,Tarn,west,Shelf,3,120,paid
A1042,2026-10-14,Harlow,EAST,Shelf,10,120,pending
A1043,2026-09-25,Odessa Ltd,South,Chair,4,85,paid
A1044,2026-11-11,Tarn,South,Shelf,12,120,paid
A1045,2026-09-27,Harlow,West,Chair,2,85,pending
A1046,2026-11-15,Brook & Co,West,Desk,4,240,paid
A1047,2026-09-08,Pinecrest,East,Lamp,7,32,refunded
A1048,2026-09-21,Tarn,west,Shelf,8,120,pending
A1049,2026-10-05,Pinecrest,West,Shelf,11,120,paid
A1050,2026-10-15,Brook & Co,East,Desk,12,240,refunded
A1051,2026-10-01,Tarn,North,Chair,3,85,refunded
A1052,2026-11-11,Odessa Ltd,North,Desk,6,240,refunded
A1053,2026-09-14,Odessa Ltd,west,Lamp,7,32,paid
A1054,2026-10-13,Brook & Co,west,Chair,5,85,pending
A1055,2026-09-03,Pinecrest,North,Shelf,12,120,paid
A1056,2026-11-23,Pinecrest,East,Lamp,10,32,refunded
A1057,2026-11-09,Tarn,East,Shelf,9,120,refunded
A1058,2026-10-16,Tarn,East,Desk,10,240,paid
A1059,2026-10-14,Pinecrest,East,Desk,3,240,pending
A1060,2026-10-10,Harlow,west,Lamp,8,32,pending
A1061,2026-09-08,Brook & Co,EAST,Chair,6,85,paid
A1062,2026-10-27,Brook & Co,East,Chair,3,85,paid
A1063,2026-09-03,Harlow,west,Desk,11,240,paid
A1064,2026-11-05,Harlow,East,Shelf,6,120,paid
A1065,2026-11-04,Brook & Co,EAST,Desk,12,240,pending
A1066,2026-10-07,Pinecrest,East,Shelf,2,120,paid
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
line = lambda x: int(x['qty']) * int(x['unit_price'])
print(sum(line(x) for x in rows if x['region'].lower() == 'west'))
```
### answer
number 7315 exactly

## tables-03
### messy
how many chairs were ordered in october, dont count refunded ones
### data
```
order,date,customer,region,product,qty,unit_price,status
A1041,2026-10-27,Tarn,west,Shelf,3,120,paid
A1042,2026-10-14,Harlow,EAST,Shelf,10,120,pending
A1043,2026-09-25,Odessa Ltd,South,Chair,4,85,paid
A1044,2026-11-11,Tarn,South,Shelf,12,120,paid
A1045,2026-09-27,Harlow,West,Chair,2,85,pending
A1046,2026-11-15,Brook & Co,West,Desk,4,240,paid
A1047,2026-09-08,Pinecrest,East,Lamp,7,32,refunded
A1048,2026-09-21,Tarn,west,Shelf,8,120,pending
A1049,2026-10-05,Pinecrest,West,Shelf,11,120,paid
A1050,2026-10-15,Brook & Co,East,Desk,12,240,refunded
A1051,2026-10-01,Tarn,North,Chair,3,85,refunded
A1052,2026-11-11,Odessa Ltd,North,Desk,6,240,refunded
A1053,2026-09-14,Odessa Ltd,west,Lamp,7,32,paid
A1054,2026-10-13,Brook & Co,west,Chair,5,85,pending
A1055,2026-09-03,Pinecrest,North,Shelf,12,120,paid
A1056,2026-11-23,Pinecrest,East,Lamp,10,32,refunded
A1057,2026-11-09,Tarn,East,Shelf,9,120,refunded
A1058,2026-10-16,Tarn,East,Desk,10,240,paid
A1059,2026-10-14,Pinecrest,East,Desk,3,240,pending
A1060,2026-10-10,Harlow,west,Lamp,8,32,pending
A1061,2026-09-08,Brook & Co,EAST,Chair,6,85,paid
A1062,2026-10-27,Brook & Co,East,Chair,3,85,paid
A1063,2026-09-03,Harlow,west,Desk,11,240,paid
A1064,2026-11-05,Harlow,East,Shelf,6,120,paid
A1065,2026-11-04,Brook & Co,EAST,Desk,12,240,pending
A1066,2026-10-07,Pinecrest,East,Shelf,2,120,paid
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
print(sum(int(x['qty']) for x in rows if x['product'] == 'Chair' and x['date'][5:7] == '10' and x['status'] != 'refunded'))
```
### answer
number 8 exactly

## tables-04
### messy
what is the order number of our single biggest order by value. if two are the same take the earlier date
### data
```
order,date,customer,region,product,qty,unit_price,status
A1041,2026-10-27,Tarn,west,Shelf,3,120,paid
A1042,2026-10-14,Harlow,EAST,Shelf,10,120,pending
A1043,2026-09-25,Odessa Ltd,South,Chair,4,85,paid
A1044,2026-11-11,Tarn,South,Shelf,12,120,paid
A1045,2026-09-27,Harlow,West,Chair,2,85,pending
A1046,2026-11-15,Brook & Co,West,Desk,4,240,paid
A1047,2026-09-08,Pinecrest,East,Lamp,7,32,refunded
A1048,2026-09-21,Tarn,west,Shelf,8,120,pending
A1049,2026-10-05,Pinecrest,West,Shelf,11,120,paid
A1050,2026-10-15,Brook & Co,East,Desk,12,240,refunded
A1051,2026-10-01,Tarn,North,Chair,3,85,refunded
A1052,2026-11-11,Odessa Ltd,North,Desk,6,240,refunded
A1053,2026-09-14,Odessa Ltd,west,Lamp,7,32,paid
A1054,2026-10-13,Brook & Co,west,Chair,5,85,pending
A1055,2026-09-03,Pinecrest,North,Shelf,12,120,paid
A1056,2026-11-23,Pinecrest,East,Lamp,10,32,refunded
A1057,2026-11-09,Tarn,East,Shelf,9,120,refunded
A1058,2026-10-16,Tarn,East,Desk,10,240,paid
A1059,2026-10-14,Pinecrest,East,Desk,3,240,pending
A1060,2026-10-10,Harlow,west,Lamp,8,32,pending
A1061,2026-09-08,Brook & Co,EAST,Chair,6,85,paid
A1062,2026-10-27,Brook & Co,East,Chair,3,85,paid
A1063,2026-09-03,Harlow,west,Desk,11,240,paid
A1064,2026-11-05,Harlow,East,Shelf,6,120,paid
A1065,2026-11-04,Brook & Co,EAST,Desk,12,240,pending
A1066,2026-10-07,Pinecrest,East,Shelf,2,120,paid
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
line = lambda x: int(x['qty']) * int(x['unit_price'])
print(min(rows, key=lambda x: (-line(x), x['date']))['order'])
```
### answer
text a1050

## tables-05
### messy
How many different customers do we have in here with at least one paid order
### data
```
order,date,customer,region,product,qty,unit_price,status
A1041,2026-10-27,Tarn,west,Shelf,3,120,paid
A1042,2026-10-14,Harlow,EAST,Shelf,10,120,pending
A1043,2026-09-25,Odessa Ltd,South,Chair,4,85,paid
A1044,2026-11-11,Tarn,South,Shelf,12,120,paid
A1045,2026-09-27,Harlow,West,Chair,2,85,pending
A1046,2026-11-15,Brook & Co,West,Desk,4,240,paid
A1047,2026-09-08,Pinecrest,East,Lamp,7,32,refunded
A1048,2026-09-21,Tarn,west,Shelf,8,120,pending
A1049,2026-10-05,Pinecrest,West,Shelf,11,120,paid
A1050,2026-10-15,Brook & Co,East,Desk,12,240,refunded
A1051,2026-10-01,Tarn,North,Chair,3,85,refunded
A1052,2026-11-11,Odessa Ltd,North,Desk,6,240,refunded
A1053,2026-09-14,Odessa Ltd,west,Lamp,7,32,paid
A1054,2026-10-13,Brook & Co,west,Chair,5,85,pending
A1055,2026-09-03,Pinecrest,North,Shelf,12,120,paid
A1056,2026-11-23,Pinecrest,East,Lamp,10,32,refunded
A1057,2026-11-09,Tarn,East,Shelf,9,120,refunded
A1058,2026-10-16,Tarn,East,Desk,10,240,paid
A1059,2026-10-14,Pinecrest,East,Desk,3,240,pending
A1060,2026-10-10,Harlow,west,Lamp,8,32,pending
A1061,2026-09-08,Brook & Co,EAST,Chair,6,85,paid
A1062,2026-10-27,Brook & Co,East,Chair,3,85,paid
A1063,2026-09-03,Harlow,west,Desk,11,240,paid
A1064,2026-11-05,Harlow,East,Shelf,6,120,paid
A1065,2026-11-04,Brook & Co,EAST,Desk,12,240,pending
A1066,2026-10-07,Pinecrest,East,Shelf,2,120,paid
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
print(len({x['customer'] for x in rows if x['status'] == 'paid'}))
```
### answer
number 5 exactly

## tables-06
### messy
total of approved expenses please. blank means nobody looked at it yet so thats not approved
### data
```
name,team,date,category,amount,approved
Colin,Ops,27/11/2026,office,$48.00,
Yuki,Ops,23/11/2026,software,$12.50,yes
Colin,Sales,16/11/2026,travel,$110.00,yes
Colin,Design,17/11/2026,travel,$1320.00,
Ines,Ops,08/11/2026,office,$89.99,yes
Yuki,Sales,10/11/2026,travel,$12.50,no
Yuki,Design,24/11/2026,software,$410.00,yes
Yuki,Ops,06/11/2026,meals,$89.99,yes
Rahul,Ops,02/11/2026,meals,$1320.00,yes
Yuki,Sales,26/11/2026,software,$12.50,no
Marta,Design,07/11/2026,travel,$89.99,yes
Yuki,Ops,15/11/2026,travel,$410.00,yes
Rahul,Ops,14/11/2026,software,$410.00,
Rahul,Sales,14/11/2026,software,$63.20,
Yuki,Ops,10/11/2026,software,$48.00,yes
Yuki,Sales,05/11/2026,meals,$12.50,yes
Colin,Ops,09/11/2026,office,$1320.00,yes
Rahul,Sales,25/11/2026,software,$110.00,yes
Marta,Ops,06/11/2026,office,$1320.00,yes
Yuki,Ops,13/11/2026,meals,$1320.00,no
Colin,Design,11/11/2026,travel,$1320.00,
Ines,Ops,15/11/2026,travel,$245.75,yes
Ines,Ops,13/11/2026,software,$110.00,
Rahul,Design,29/11/2026,travel,$410.00,yes
Marta,Sales,16/11/2026,travel,$410.00,yes
Rahul,Ops,12/11/2026,meals,$1320.00,yes
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
amount = lambda x: round(float(x['amount'].strip('$')) * 100)
print(sum(amount(x) for x in rows if x['approved'] == 'yes') / 100)
```
### answer
number 7728.72 exactly

## tables-07
### messy
how many of these are still waiting, so approved is empty
### data
```
name,team,date,category,amount,approved
Colin,Ops,27/11/2026,office,$48.00,
Yuki,Ops,23/11/2026,software,$12.50,yes
Colin,Sales,16/11/2026,travel,$110.00,yes
Colin,Design,17/11/2026,travel,$1320.00,
Ines,Ops,08/11/2026,office,$89.99,yes
Yuki,Sales,10/11/2026,travel,$12.50,no
Yuki,Design,24/11/2026,software,$410.00,yes
Yuki,Ops,06/11/2026,meals,$89.99,yes
Rahul,Ops,02/11/2026,meals,$1320.00,yes
Yuki,Sales,26/11/2026,software,$12.50,no
Marta,Design,07/11/2026,travel,$89.99,yes
Yuki,Ops,15/11/2026,travel,$410.00,yes
Rahul,Ops,14/11/2026,software,$410.00,
Rahul,Sales,14/11/2026,software,$63.20,
Yuki,Ops,10/11/2026,software,$48.00,yes
Yuki,Sales,05/11/2026,meals,$12.50,yes
Colin,Ops,09/11/2026,office,$1320.00,yes
Rahul,Sales,25/11/2026,software,$110.00,yes
Marta,Ops,06/11/2026,office,$1320.00,yes
Yuki,Ops,13/11/2026,meals,$1320.00,no
Colin,Design,11/11/2026,travel,$1320.00,
Ines,Ops,15/11/2026,travel,$245.75,yes
Ines,Ops,13/11/2026,software,$110.00,
Rahul,Design,29/11/2026,travel,$410.00,yes
Marta,Sales,16/11/2026,travel,$410.00,yes
Rahul,Ops,12/11/2026,meals,$1320.00,yes
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
print(sum(x['approved'] == '' for x in rows))
```
### answer
number 6 exactly

## tables-08
### messy
which team spent the most overall, approved or not
### data
```
name,team,date,category,amount,approved
Colin,Ops,27/11/2026,office,$48.00,
Yuki,Ops,23/11/2026,software,$12.50,yes
Colin,Sales,16/11/2026,travel,$110.00,yes
Colin,Design,17/11/2026,travel,$1320.00,
Ines,Ops,08/11/2026,office,$89.99,yes
Yuki,Sales,10/11/2026,travel,$12.50,no
Yuki,Design,24/11/2026,software,$410.00,yes
Yuki,Ops,06/11/2026,meals,$89.99,yes
Rahul,Ops,02/11/2026,meals,$1320.00,yes
Yuki,Sales,26/11/2026,software,$12.50,no
Marta,Design,07/11/2026,travel,$89.99,yes
Yuki,Ops,15/11/2026,travel,$410.00,yes
Rahul,Ops,14/11/2026,software,$410.00,
Rahul,Sales,14/11/2026,software,$63.20,
Yuki,Ops,10/11/2026,software,$48.00,yes
Yuki,Sales,05/11/2026,meals,$12.50,yes
Colin,Ops,09/11/2026,office,$1320.00,yes
Rahul,Sales,25/11/2026,software,$110.00,yes
Marta,Ops,06/11/2026,office,$1320.00,yes
Yuki,Ops,13/11/2026,meals,$1320.00,no
Colin,Design,11/11/2026,travel,$1320.00,
Ines,Ops,15/11/2026,travel,$245.75,yes
Ines,Ops,13/11/2026,software,$110.00,
Rahul,Design,29/11/2026,travel,$410.00,yes
Marta,Sales,16/11/2026,travel,$410.00,yes
Rahul,Ops,12/11/2026,meals,$1320.00,yes
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
amount = lambda x: round(float(x['amount'].strip('$')) * 100)
t = {}
for x in rows: t[x['team']] = t.get(x['team'], 0) + amount(x)
print(max(t, key=t.get))
```
### answer
text ops

## tables-09
### messy
how much was spent on meals and travel together, doesnt matter if approved
### data
```
name,team,date,category,amount,approved
Colin,Ops,27/11/2026,office,$48.00,
Yuki,Ops,23/11/2026,software,$12.50,yes
Colin,Sales,16/11/2026,travel,$110.00,yes
Colin,Design,17/11/2026,travel,$1320.00,
Ines,Ops,08/11/2026,office,$89.99,yes
Yuki,Sales,10/11/2026,travel,$12.50,no
Yuki,Design,24/11/2026,software,$410.00,yes
Yuki,Ops,06/11/2026,meals,$89.99,yes
Rahul,Ops,02/11/2026,meals,$1320.00,yes
Yuki,Sales,26/11/2026,software,$12.50,no
Marta,Design,07/11/2026,travel,$89.99,yes
Yuki,Ops,15/11/2026,travel,$410.00,yes
Rahul,Ops,14/11/2026,software,$410.00,
Rahul,Sales,14/11/2026,software,$63.20,
Yuki,Ops,10/11/2026,software,$48.00,yes
Yuki,Sales,05/11/2026,meals,$12.50,yes
Colin,Ops,09/11/2026,office,$1320.00,yes
Rahul,Sales,25/11/2026,software,$110.00,yes
Marta,Ops,06/11/2026,office,$1320.00,yes
Yuki,Ops,13/11/2026,meals,$1320.00,no
Colin,Design,11/11/2026,travel,$1320.00,
Ines,Ops,15/11/2026,travel,$245.75,yes
Ines,Ops,13/11/2026,software,$110.00,
Rahul,Design,29/11/2026,travel,$410.00,yes
Marta,Sales,16/11/2026,travel,$410.00,yes
Rahul,Ops,12/11/2026,meals,$1320.00,yes
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
amount = lambda x: round(float(x['amount'].strip('$')) * 100)
print(sum(amount(x) for x in rows if x['category'] in ('meals', 'travel')) / 100)
```
### answer
number 8390.73 exactly

## tables-10
### messy
Whats the biggest single expense that got rejected (approved = no)? just the amount
### data
```
name,team,date,category,amount,approved
Colin,Ops,27/11/2026,office,$48.00,
Yuki,Ops,23/11/2026,software,$12.50,yes
Colin,Sales,16/11/2026,travel,$110.00,yes
Colin,Design,17/11/2026,travel,$1320.00,
Ines,Ops,08/11/2026,office,$89.99,yes
Yuki,Sales,10/11/2026,travel,$12.50,no
Yuki,Design,24/11/2026,software,$410.00,yes
Yuki,Ops,06/11/2026,meals,$89.99,yes
Rahul,Ops,02/11/2026,meals,$1320.00,yes
Yuki,Sales,26/11/2026,software,$12.50,no
Marta,Design,07/11/2026,travel,$89.99,yes
Yuki,Ops,15/11/2026,travel,$410.00,yes
Rahul,Ops,14/11/2026,software,$410.00,
Rahul,Sales,14/11/2026,software,$63.20,
Yuki,Ops,10/11/2026,software,$48.00,yes
Yuki,Sales,05/11/2026,meals,$12.50,yes
Colin,Ops,09/11/2026,office,$1320.00,yes
Rahul,Sales,25/11/2026,software,$110.00,yes
Marta,Ops,06/11/2026,office,$1320.00,yes
Yuki,Ops,13/11/2026,meals,$1320.00,no
Colin,Design,11/11/2026,travel,$1320.00,
Ines,Ops,15/11/2026,travel,$245.75,yes
Ines,Ops,13/11/2026,software,$110.00,
Rahul,Design,29/11/2026,travel,$410.00,yes
Marta,Sales,16/11/2026,travel,$410.00,yes
Rahul,Ops,12/11/2026,meals,$1320.00,yes
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
amount = lambda x: round(float(x['amount'].strip('$')) * 100)
print(max(amount(x) for x in rows if x['approved'] == 'no') / 100)
```
### answer
number 1320 exactly

## tables-11
### messy
how many items do i need to reorder? thats when in_stock is at or below reorder_at
### data
```
sku,item,in_stock,reorder_at,supplier,unit_cost
S-200,bolts M8,51,20,Vantrel,22.4
S-201,bolts M10,2,20,Osmund,60
S-202,gasket 50mm,11,10,Osmund,3.5
S-203,gasket 80mm,48,15,Keld,135
S-204,ball valve,48,5,Keld,14
S-205,check valve,10,5,Vantrel,8.75
S-206,pump seal,32,25,Osmund,22.4
S-207,bearing 6204,52,25,Keld,3.5
S-208,bearing 6206,30,10,Osmund,22.4
S-209,hose 1in,14,15,Vantrel,1.2
S-210,hose 2in,9,25,Vantrel,8.75
S-211,filter 10um,15,20,Vantrel,14
S-212,filter 25um,21,25,Osmund,1.2
S-213,relay 24V,20,15,Vantrel,22.4
S-214,fuse 5A,40,5,Osmund,60
S-215,fuse 10A,35,10,Osmund,60
S-216,cable 3x2.5,20,25,Osmund,22.4
S-217,cable 3x4,49,5,Keld,14
S-218,sensor PT100,31,15,Osmund,8.75
S-219,gauge 10bar,24,15,Osmund,3.5
S-220,gauge 16bar,40,15,Osmund,60
S-221,coupling A,13,25,Osmund,22.4
S-222,coupling B,11,10,Keld,14
S-223,grease 1kg,18,25,Vantrel,22.4
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
print(sum(int(x['in_stock']) <= int(x['reorder_at']) for x in rows))
```
### answer
number 8 exactly

## tables-12
### messy
whats all the stock worth, in_stock x unit_cost summed up
### data
```
sku,item,in_stock,reorder_at,supplier,unit_cost
S-200,bolts M8,51,20,Vantrel,22.4
S-201,bolts M10,2,20,Osmund,60
S-202,gasket 50mm,11,10,Osmund,3.5
S-203,gasket 80mm,48,15,Keld,135
S-204,ball valve,48,5,Keld,14
S-205,check valve,10,5,Vantrel,8.75
S-206,pump seal,32,25,Osmund,22.4
S-207,bearing 6204,52,25,Keld,3.5
S-208,bearing 6206,30,10,Osmund,22.4
S-209,hose 1in,14,15,Vantrel,1.2
S-210,hose 2in,9,25,Vantrel,8.75
S-211,filter 10um,15,20,Vantrel,14
S-212,filter 25um,21,25,Osmund,1.2
S-213,relay 24V,20,15,Vantrel,22.4
S-214,fuse 5A,40,5,Osmund,60
S-215,fuse 10A,35,10,Osmund,60
S-216,cable 3x2.5,20,25,Osmund,22.4
S-217,cable 3x4,49,5,Keld,14
S-218,sensor PT100,31,15,Osmund,8.75
S-219,gauge 10bar,24,15,Osmund,3.5
S-220,gauge 16bar,40,15,Osmund,60
S-221,coupling A,13,25,Osmund,22.4
S-222,coupling B,11,10,Keld,14
S-223,grease 1kg,18,25,Vantrel,22.4
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
print(round(sum(int(x['in_stock']) * float(x['unit_cost']) for x in rows), 2))
```
### answer
number 20127.6 within 0.01%

## tables-13
### messy
I want to top up everything from Osmund thats at or below its reorder level so it has exactly DOUBLE the reorder level. what will that cost me
### data
```
sku,item,in_stock,reorder_at,supplier,unit_cost
S-200,bolts M8,51,20,Vantrel,22.4
S-201,bolts M10,2,20,Osmund,60
S-202,gasket 50mm,11,10,Osmund,3.5
S-203,gasket 80mm,48,15,Keld,135
S-204,ball valve,48,5,Keld,14
S-205,check valve,10,5,Vantrel,8.75
S-206,pump seal,32,25,Osmund,22.4
S-207,bearing 6204,52,25,Keld,3.5
S-208,bearing 6206,30,10,Osmund,22.4
S-209,hose 1in,14,15,Vantrel,1.2
S-210,hose 2in,9,25,Vantrel,8.75
S-211,filter 10um,15,20,Vantrel,14
S-212,filter 25um,21,25,Osmund,1.2
S-213,relay 24V,20,15,Vantrel,22.4
S-214,fuse 5A,40,5,Osmund,60
S-215,fuse 10A,35,10,Osmund,60
S-216,cable 3x2.5,20,25,Osmund,22.4
S-217,cable 3x4,49,5,Keld,14
S-218,sensor PT100,31,15,Osmund,8.75
S-219,gauge 10bar,24,15,Osmund,3.5
S-220,gauge 16bar,40,15,Osmund,60
S-221,coupling A,13,25,Osmund,22.4
S-222,coupling B,11,10,Keld,14
S-223,grease 1kg,18,25,Vantrel,22.4
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
print(round(sum((2 * int(x['reorder_at']) - int(x['in_stock'])) * float(x['unit_cost']) for x in rows if x['supplier'] == 'Osmund' and int(x['in_stock']) <= int(x['reorder_at'])), 2))
```
### answer
number 3815.6 within 0.01%

## tables-14
### messy
which supplier do we have the most different items from
### data
```
sku,item,in_stock,reorder_at,supplier,unit_cost
S-200,bolts M8,51,20,Vantrel,22.4
S-201,bolts M10,2,20,Osmund,60
S-202,gasket 50mm,11,10,Osmund,3.5
S-203,gasket 80mm,48,15,Keld,135
S-204,ball valve,48,5,Keld,14
S-205,check valve,10,5,Vantrel,8.75
S-206,pump seal,32,25,Osmund,22.4
S-207,bearing 6204,52,25,Keld,3.5
S-208,bearing 6206,30,10,Osmund,22.4
S-209,hose 1in,14,15,Vantrel,1.2
S-210,hose 2in,9,25,Vantrel,8.75
S-211,filter 10um,15,20,Vantrel,14
S-212,filter 25um,21,25,Osmund,1.2
S-213,relay 24V,20,15,Vantrel,22.4
S-214,fuse 5A,40,5,Osmund,60
S-215,fuse 10A,35,10,Osmund,60
S-216,cable 3x2.5,20,25,Osmund,22.4
S-217,cable 3x4,49,5,Keld,14
S-218,sensor PT100,31,15,Osmund,8.75
S-219,gauge 10bar,24,15,Osmund,3.5
S-220,gauge 16bar,40,15,Osmund,60
S-221,coupling A,13,25,Osmund,22.4
S-222,coupling B,11,10,Keld,14
S-223,grease 1kg,18,25,Vantrel,22.4
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
t = {}
for x in rows: t[x['supplier']] = t.get(x['supplier'], 0) + 1
print(max(t, key=t.get))
```
### answer
text osmund

## tables-15
### messy
whats the sku of the thing with the most money tied up in it (stock times cost)
### data
```
sku,item,in_stock,reorder_at,supplier,unit_cost
S-200,bolts M8,51,20,Vantrel,22.4
S-201,bolts M10,2,20,Osmund,60
S-202,gasket 50mm,11,10,Osmund,3.5
S-203,gasket 80mm,48,15,Keld,135
S-204,ball valve,48,5,Keld,14
S-205,check valve,10,5,Vantrel,8.75
S-206,pump seal,32,25,Osmund,22.4
S-207,bearing 6204,52,25,Keld,3.5
S-208,bearing 6206,30,10,Osmund,22.4
S-209,hose 1in,14,15,Vantrel,1.2
S-210,hose 2in,9,25,Vantrel,8.75
S-211,filter 10um,15,20,Vantrel,14
S-212,filter 25um,21,25,Osmund,1.2
S-213,relay 24V,20,15,Vantrel,22.4
S-214,fuse 5A,40,5,Osmund,60
S-215,fuse 10A,35,10,Osmund,60
S-216,cable 3x2.5,20,25,Osmund,22.4
S-217,cable 3x4,49,5,Keld,14
S-218,sensor PT100,31,15,Osmund,8.75
S-219,gauge 10bar,24,15,Osmund,3.5
S-220,gauge 16bar,40,15,Osmund,60
S-221,coupling A,13,25,Osmund,22.4
S-222,coupling B,11,10,Keld,14
S-223,grease 1kg,18,25,Vantrel,22.4
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
print(max(rows, key=lambda x: int(x['in_stock']) * float(x['unit_cost']))['sku'])
```
### answer
text s-203

## tables-16
### messy
how many tickets are still open? open = no closed date
### data
```
ticket,opened,closed,priority,agent,rating
5510,2026-12-13,2026-12-17,normal,Omar,
5511,2026-12-09,2026-12-13,normal,Lin,3
5512,2026-12-01,,high,Bea,
5513,2026-12-14,,normal,Lin,
5514,2026-12-06,2026-12-07,low,Omar,4
5515,2026-12-07,,urgent,Bea,
5516,2026-12-04,2026-12-04,high,Lin,4
5517,2026-12-18,,urgent,Bea,
5518,2026-12-03,2026-12-09,normal,Lin,1
5519,2026-12-12,2026-12-13,high,Lin,
5520,2026-12-16,,normal,Omar,
5521,2026-12-09,,low,Lin,
5522,2026-12-15,2026-12-21,urgent,Omar,4
5523,2026-12-01,2026-12-03,high,Omar,
5524,2026-12-07,,urgent,Omar,
5525,2026-12-14,2026-12-17,low,Lin,
5526,2026-12-04,2026-12-10,high,Bea,1
5527,2026-12-06,2026-12-06,urgent,Omar,
5528,2026-12-18,2026-12-22,urgent,Bea,
5529,2026-12-15,2026-12-17,urgent,Bea,3
5530,2026-12-13,2026-12-19,high,Lin,
5531,2026-12-15,2026-12-19,high,Lin,5
5532,2026-12-16,,low,Bea,
5533,2026-12-05,,low,Lin,
5534,2026-12-03,2026-12-09,low,Omar,1
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
print(sum(x['closed'] == '' for x in rows))
```
### answer
number 9 exactly

## tables-17
### messy
average days to close, only closed ones. opened and closed same day = 0 days. two decimals
### data
```
ticket,opened,closed,priority,agent,rating
5510,2026-12-13,2026-12-17,normal,Omar,
5511,2026-12-09,2026-12-13,normal,Lin,3
5512,2026-12-01,,high,Bea,
5513,2026-12-14,,normal,Lin,
5514,2026-12-06,2026-12-07,low,Omar,4
5515,2026-12-07,,urgent,Bea,
5516,2026-12-04,2026-12-04,high,Lin,4
5517,2026-12-18,,urgent,Bea,
5518,2026-12-03,2026-12-09,normal,Lin,1
5519,2026-12-12,2026-12-13,high,Lin,
5520,2026-12-16,,normal,Omar,
5521,2026-12-09,,low,Lin,
5522,2026-12-15,2026-12-21,urgent,Omar,4
5523,2026-12-01,2026-12-03,high,Omar,
5524,2026-12-07,,urgent,Omar,
5525,2026-12-14,2026-12-17,low,Lin,
5526,2026-12-04,2026-12-10,high,Bea,1
5527,2026-12-06,2026-12-06,urgent,Omar,
5528,2026-12-18,2026-12-22,urgent,Bea,
5529,2026-12-15,2026-12-17,urgent,Bea,3
5530,2026-12-13,2026-12-19,high,Lin,
5531,2026-12-15,2026-12-19,high,Lin,5
5532,2026-12-16,,low,Bea,
5533,2026-12-05,,low,Lin,
5534,2026-12-03,2026-12-09,low,Omar,1
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
from datetime import date
d = lambda s: date.fromisoformat(s)
v = [(d(x['closed']) - d(x['opened'])).days for x in rows if x['closed']]
print(round(sum(v) / len(v), 2))
```
### answer
number 3.44 within 0.6%

## tables-18
### messy
avg rating for each agent, who is best? just the name. skip the ones without a rating
### data
```
ticket,opened,closed,priority,agent,rating
5510,2026-12-13,2026-12-17,normal,Omar,
5511,2026-12-09,2026-12-13,normal,Lin,3
5512,2026-12-01,,high,Bea,
5513,2026-12-14,,normal,Lin,
5514,2026-12-06,2026-12-07,low,Omar,4
5515,2026-12-07,,urgent,Bea,
5516,2026-12-04,2026-12-04,high,Lin,4
5517,2026-12-18,,urgent,Bea,
5518,2026-12-03,2026-12-09,normal,Lin,1
5519,2026-12-12,2026-12-13,high,Lin,
5520,2026-12-16,,normal,Omar,
5521,2026-12-09,,low,Lin,
5522,2026-12-15,2026-12-21,urgent,Omar,4
5523,2026-12-01,2026-12-03,high,Omar,
5524,2026-12-07,,urgent,Omar,
5525,2026-12-14,2026-12-17,low,Lin,
5526,2026-12-04,2026-12-10,high,Bea,1
5527,2026-12-06,2026-12-06,urgent,Omar,
5528,2026-12-18,2026-12-22,urgent,Bea,
5529,2026-12-15,2026-12-17,urgent,Bea,3
5530,2026-12-13,2026-12-19,high,Lin,
5531,2026-12-15,2026-12-19,high,Lin,5
5532,2026-12-16,,low,Bea,
5533,2026-12-05,,low,Lin,
5534,2026-12-03,2026-12-09,low,Omar,1
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
t = {}
for x in rows:
    if x['rating']: t.setdefault(x['agent'], []).append(int(x['rating']))
print(max(t, key=lambda a: sum(t[a]) / len(t[a])))
```
### answer
text lin

## tables-19
### messy
how many high or urgent tickets were opened from the 10th of december on (10th included)
### data
```
ticket,opened,closed,priority,agent,rating
5510,2026-12-13,2026-12-17,normal,Omar,
5511,2026-12-09,2026-12-13,normal,Lin,3
5512,2026-12-01,,high,Bea,
5513,2026-12-14,,normal,Lin,
5514,2026-12-06,2026-12-07,low,Omar,4
5515,2026-12-07,,urgent,Bea,
5516,2026-12-04,2026-12-04,high,Lin,4
5517,2026-12-18,,urgent,Bea,
5518,2026-12-03,2026-12-09,normal,Lin,1
5519,2026-12-12,2026-12-13,high,Lin,
5520,2026-12-16,,normal,Omar,
5521,2026-12-09,,low,Lin,
5522,2026-12-15,2026-12-21,urgent,Omar,4
5523,2026-12-01,2026-12-03,high,Omar,
5524,2026-12-07,,urgent,Omar,
5525,2026-12-14,2026-12-17,low,Lin,
5526,2026-12-04,2026-12-10,high,Bea,1
5527,2026-12-06,2026-12-06,urgent,Omar,
5528,2026-12-18,2026-12-22,urgent,Bea,
5529,2026-12-15,2026-12-17,urgent,Bea,3
5530,2026-12-13,2026-12-19,high,Lin,
5531,2026-12-15,2026-12-19,high,Lin,5
5532,2026-12-16,,low,Bea,
5533,2026-12-05,,low,Lin,
5534,2026-12-03,2026-12-09,low,Omar,1
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
print(sum(x['priority'] in ('high', 'urgent') and x['opened'] >= '2026-12-10' for x in rows))
```
### answer
number 7 exactly

## tables-20
### messy
How many closed tickets took longer than 3 days
### data
```
ticket,opened,closed,priority,agent,rating
5510,2026-12-13,2026-12-17,normal,Omar,
5511,2026-12-09,2026-12-13,normal,Lin,3
5512,2026-12-01,,high,Bea,
5513,2026-12-14,,normal,Lin,
5514,2026-12-06,2026-12-07,low,Omar,4
5515,2026-12-07,,urgent,Bea,
5516,2026-12-04,2026-12-04,high,Lin,4
5517,2026-12-18,,urgent,Bea,
5518,2026-12-03,2026-12-09,normal,Lin,1
5519,2026-12-12,2026-12-13,high,Lin,
5520,2026-12-16,,normal,Omar,
5521,2026-12-09,,low,Lin,
5522,2026-12-15,2026-12-21,urgent,Omar,4
5523,2026-12-01,2026-12-03,high,Omar,
5524,2026-12-07,,urgent,Omar,
5525,2026-12-14,2026-12-17,low,Lin,
5526,2026-12-04,2026-12-10,high,Bea,1
5527,2026-12-06,2026-12-06,urgent,Omar,
5528,2026-12-18,2026-12-22,urgent,Bea,
5529,2026-12-15,2026-12-17,urgent,Bea,3
5530,2026-12-13,2026-12-19,high,Lin,
5531,2026-12-15,2026-12-19,high,Lin,5
5532,2026-12-16,,low,Bea,
5533,2026-12-05,,low,Lin,
5534,2026-12-03,2026-12-09,low,Omar,1
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
from datetime import date
d = lambda s: date.fromisoformat(s)
print(sum((d(x['closed']) - d(x['opened'])).days > 3 for x in rows if x['closed']))
```
### answer
number 9 exactly

## tables-21
### messy
total hours on Atlas this week, everybody
### data
```
person,project,mon,tue,wed,thu,fri
Ana,internal,6,2,0,3.5,2
Ana,Comet,0,4,4,7.5,7.5
Ana,Birch,2,7.5,2,3.5,6
Ben,internal,0,3.5,0,8,6
Ben,Comet,3.5,0,2,0,7.5
Ben,Atlas,7.5,8,7.5,4,8
Cleo,Atlas,2,6,0,3.5,3.5
Cleo,internal,4,7.5,4,2,0
Cleo,Comet,4,4,0,4,3.5
Dev,internal,2,6,4,4,0
Dev,Birch,4,0,3.5,6,7.5
Dev,Comet,2,2,8,7.5,7.5
Esme,Comet,2,3.5,2,0,3.5
Esme,Birch,2,7.5,3.5,0,0
Esme,internal,7.5,7.5,0,8,2
Finn,Comet,3.5,4,4,3.5,3.5
Finn,internal,0,3.5,7.5,7.5,2
Finn,Birch,6,7.5,6,8,3.5
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
days = ('mon', 'tue', 'wed', 'thu', 'fri')
h = lambda x: sum(float(x[k]) for k in days)
print(sum(h(x) for x in rows if x['project'] == 'Atlas'))
```
### answer
number 50 exactly

## tables-22
### messy
who worked the most hours in total
### data
```
person,project,mon,tue,wed,thu,fri
Ana,internal,6,2,0,3.5,2
Ana,Comet,0,4,4,7.5,7.5
Ana,Birch,2,7.5,2,3.5,6
Ben,internal,0,3.5,0,8,6
Ben,Comet,3.5,0,2,0,7.5
Ben,Atlas,7.5,8,7.5,4,8
Cleo,Atlas,2,6,0,3.5,3.5
Cleo,internal,4,7.5,4,2,0
Cleo,Comet,4,4,0,4,3.5
Dev,internal,2,6,4,4,0
Dev,Birch,4,0,3.5,6,7.5
Dev,Comet,2,2,8,7.5,7.5
Esme,Comet,2,3.5,2,0,3.5
Esme,Birch,2,7.5,3.5,0,0
Esme,internal,7.5,7.5,0,8,2
Finn,Comet,3.5,4,4,3.5,3.5
Finn,internal,0,3.5,7.5,7.5,2
Finn,Birch,6,7.5,6,8,3.5
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
days = ('mon', 'tue', 'wed', 'thu', 'fri')
h = lambda x: sum(float(x[k]) for k in days)
t = {}
for x in rows: t[x['person']] = t.get(x['person'], 0) + h(x)
print(max(t, key=t.get))
```
### answer
text finn

## tables-23
### messy
we bill 95 an hour for everything except internal. how much can i invoice
### data
```
person,project,mon,tue,wed,thu,fri
Ana,internal,6,2,0,3.5,2
Ana,Comet,0,4,4,7.5,7.5
Ana,Birch,2,7.5,2,3.5,6
Ben,internal,0,3.5,0,8,6
Ben,Comet,3.5,0,2,0,7.5
Ben,Atlas,7.5,8,7.5,4,8
Cleo,Atlas,2,6,0,3.5,3.5
Cleo,internal,4,7.5,4,2,0
Cleo,Comet,4,4,0,4,3.5
Dev,internal,2,6,4,4,0
Dev,Birch,4,0,3.5,6,7.5
Dev,Comet,2,2,8,7.5,7.5
Esme,Comet,2,3.5,2,0,3.5
Esme,Birch,2,7.5,3.5,0,0
Esme,internal,7.5,7.5,0,8,2
Finn,Comet,3.5,4,4,3.5,3.5
Finn,internal,0,3.5,7.5,7.5,2
Finn,Birch,6,7.5,6,8,3.5
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
days = ('mon', 'tue', 'wed', 'thu', 'fri')
h = lambda x: sum(float(x[k]) for k in days)
print(95 * sum(h(x) for x in rows if x['project'] != 'internal'))
```
### answer
number 23180 exactly

## tables-24
### messy
what percent of all hours was internal? one decimal
### data
```
person,project,mon,tue,wed,thu,fri
Ana,internal,6,2,0,3.5,2
Ana,Comet,0,4,4,7.5,7.5
Ana,Birch,2,7.5,2,3.5,6
Ben,internal,0,3.5,0,8,6
Ben,Comet,3.5,0,2,0,7.5
Ben,Atlas,7.5,8,7.5,4,8
Cleo,Atlas,2,6,0,3.5,3.5
Cleo,internal,4,7.5,4,2,0
Cleo,Comet,4,4,0,4,3.5
Dev,internal,2,6,4,4,0
Dev,Birch,4,0,3.5,6,7.5
Dev,Comet,2,2,8,7.5,7.5
Esme,Comet,2,3.5,2,0,3.5
Esme,Birch,2,7.5,3.5,0,0
Esme,internal,7.5,7.5,0,8,2
Finn,Comet,3.5,4,4,3.5,3.5
Finn,internal,0,3.5,7.5,7.5,2
Finn,Birch,6,7.5,6,8,3.5
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
days = ('mon', 'tue', 'wed', 'thu', 'fri')
h = lambda x: sum(float(x[k]) for k in days)
print(round(100 * sum(h(x) for x in rows if x['project'] == 'internal') / sum(map(h, rows)), 1))
```
### answer
number 31.1 within 0.6%

## tables-25
### messy
how many people logged more than 8 hours on wednesday, all their projects added up
### data
```
person,project,mon,tue,wed,thu,fri
Ana,internal,6,2,0,3.5,2
Ana,Comet,0,4,4,7.5,7.5
Ana,Birch,2,7.5,2,3.5,6
Ben,internal,0,3.5,0,8,6
Ben,Comet,3.5,0,2,0,7.5
Ben,Atlas,7.5,8,7.5,4,8
Cleo,Atlas,2,6,0,3.5,3.5
Cleo,internal,4,7.5,4,2,0
Cleo,Comet,4,4,0,4,3.5
Dev,internal,2,6,4,4,0
Dev,Birch,4,0,3.5,6,7.5
Dev,Comet,2,2,8,7.5,7.5
Esme,Comet,2,3.5,2,0,3.5
Esme,Birch,2,7.5,3.5,0,0
Esme,internal,7.5,7.5,0,8,2
Finn,Comet,3.5,4,4,3.5,3.5
Finn,internal,0,3.5,7.5,7.5,2
Finn,Birch,6,7.5,6,8,3.5
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
t = {}
for x in rows: t[x['person']] = t.get(x['person'], 0) + float(x['wed'])
print(sum(v > 8 for v in t.values()))
```
### answer
number 3 exactly

## tables-26
### messy
in how many months did we hit the target? total of the 3 channels, equal counts as hit
### data
```
month,north,south,online,target
Jan,401,276,485,1280
Feb,347,153,250,680
Mar,412,249,384,990
Apr,207,184,440,910
May,283,368,394,940
Jun,311,336,229,830
Jul,258,381,238,830
Aug,417,212,235,820
Sep,254,325,466,1100
Oct,380,333,201,960
Nov,249,176,488,960
Dec,281,185,304,690
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
tot = lambda x: int(x['north']) + int(x['south']) + int(x['online'])
print(sum(tot(x) >= int(x['target']) for x in rows))
```
### answer
number 7 exactly

## tables-27
### messy
whole year total for online
### data
```
month,north,south,online,target
Jan,401,276,485,1280
Feb,347,153,250,680
Mar,412,249,384,990
Apr,207,184,440,910
May,283,368,394,940
Jun,311,336,229,830
Jul,258,381,238,830
Aug,417,212,235,820
Sep,254,325,466,1100
Oct,380,333,201,960
Nov,249,176,488,960
Dec,281,185,304,690
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
print(sum(int(x['online']) for x in rows))
```
### answer
number 4114 exactly

## tables-28
### messy
What was the best month overall, all channels together
### data
```
month,north,south,online,target
Jan,401,276,485,1280
Feb,347,153,250,680
Mar,412,249,384,990
Apr,207,184,440,910
May,283,368,394,940
Jun,311,336,229,830
Jul,258,381,238,830
Aug,417,212,235,820
Sep,254,325,466,1100
Oct,380,333,201,960
Nov,249,176,488,960
Dec,281,185,304,690
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
tot = lambda x: int(x['north']) + int(x['south']) + int(x['online'])
print(max(rows, key=tot)['month'])
```
### answer
text jan | january

## tables-29
### messy
how far above or below target were we for the whole year, all channels. minus if below
### data
```
month,north,south,online,target
Jan,401,276,485,1280
Feb,347,153,250,680
Mar,412,249,384,990
Apr,207,184,440,910
May,283,368,394,940
Jun,311,336,229,830
Jul,258,381,238,830
Aug,417,212,235,820
Sep,254,325,466,1100
Oct,380,333,201,960
Nov,249,176,488,960
Dec,281,185,304,690
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
tot = lambda x: int(x['north']) + int(x['south']) + int(x['online'])
print(sum(tot(x) - int(x['target']) for x in rows))
```
### answer
number 102 exactly

## tables-30
### messy
compare second half of the year to the first half (jul-dec vs jan-jun), total sales growth in percent, one decimal, minus if its lower
### data
```
month,north,south,online,target
Jan,401,276,485,1280
Feb,347,153,250,680
Mar,412,249,384,990
Apr,207,184,440,910
May,283,368,394,940
Jun,311,336,229,830
Jul,258,381,238,830
Aug,417,212,235,820
Sep,254,325,466,1100
Oct,380,333,201,960
Nov,249,176,488,960
Dec,281,185,304,690
```
### solution
```python
import csv, io
rows = list(csv.DictReader(io.StringIO(DATA)))
tot = lambda x: int(x['north']) + int(x['south']) + int(x['online'])
a = sum(map(tot, rows[:6]))
b = sum(map(tot, rows[6:]))
print(round(100 * (b - a) / a, 1))
```
### answer
number -5.7 within 1.5%
