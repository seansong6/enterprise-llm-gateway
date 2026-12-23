# Calculate: engineering sums with one right answer

Written for this project. Each solution works the answer out, and `python -m exam check` runs it again. Small differences from rounding are allowed.

## calculate-01
### messy
water at 20C in a 50mm pipe, 2 m/s. density 998 kg/m3, viscosity 0.001002 Pa.s. whats the reynolds number
### solution
```python
import math
print(998*2*0.05/0.001002)
```
### answer
number 99600.8 within 2%

## calculate-02
### messy
Need the pressure drop in kPa. 120 m of straight pipe, inside diameter 100 mm, water 1.5 m/s, density 1000, darcy friction factor 0.02 (darcy not fanning!!). ignore fittings
### solution
```python
import math
print(0.02*120/0.1*1000*1.5**2/2/1000)
```
### answer
number 27 within 1%

## calculate-03
### messy
pump has to move 45 m3/h of water up a total head of 32 m. pump efficiency 68%. how many kW at the shaft? use 1000 kg/m3 and 9.81
### solution
```python
import math
print(1000*9.81*45/3600*32/0.68/1000)
```
### answer
number 5.77059 within 1%

## calculate-04
### messy
heat exchanger, counter current. hot side goes 150 to 90 C, cold side 30 to 70. what is the log mean temp difference in C
### solution
```python
import math
a=150-70
b=90-30
print((a-b)/math.log(a/b))
```
### answer
number 69.5212 within 1%

## calculate-05
### messy
same thing but CO-current, hot 150 -> 90 and cold 30 -> 70, LMTD in C please
### solution
```python
import math
a=150-30
b=90-70
print((a-b)/math.log(a/b))
```
### answer
number 55.8111 within 1%

## calculate-06
### messy
I have to heat 2500 kg/h of water from 15 to 80 C with steam. condensing steam gives 2100 kJ/kg, cp water 4.18 kJ/kg K, assume 5% of the steam heat is lost. kg of steam per hour?
### solution
```python
import math
print(2500*4.18*65/2100/0.95)
```
### answer
number 340.476 within 1%

## calculate-07
### messy
vertical cylinder tank, 3 m inside diameter, liquid level 4.2 m. filling from there up to 6 m at 12 m3/h, but at the same time 3.5 m3/h goes out the bottom. how many hours until its at 6 m
### solution
```python
import math
print(math.pi*9/4*(6-4.2)/(12-3.5))
```
### answer
number 1.49688 within 1%

## calculate-08
### messy
density of nitrogen at 8 bar GAUGE and 40 C, in kg/m3. ideal gas is fine. molar mass 28.0, atmospheric 1.013 bar, R = 8.314
### solution
```python
import math
print((8+1.013)*1e5*0.028/(8.314*313.15))
```
### answer
number 9.69315 within 1%

## calculate-09
### messy
cstr, first order reaction, k = 0.25 per min, volume 800 L, feed 100 L/min. whats the conversion in percent
### solution
```python
import math
t=8
print(100*0.25*t/(1+0.25*t))
```
### answer
number 66.6667 within 1%

## calculate-10
### messy
ok and if it was a PFR? first order, k=0.25 1/min, 800 L, 100 L/min. conversion in %
### solution
```python
import math
print(100*(1-math.exp(-2)))
```
### answer
number 86.4665 within 1%

## calculate-11
### messy
reaction rate doubles from 300 K to 310 K. what activation energy is that in kJ/mol, R=8.314
### solution
```python
import math
print(8.314*math.log(2)/(1/300-1/310)/1000)
```
### answer
number 53.5943 within 1%

## calculate-12
### messy
we mix 200 kg/h of 40 wt% NaOH with water to get 12 wt%. how much water do we need in kg/h
### solution
```python
import math
print(200*0.40/0.12-200)
```
### answer
number 466.667 within 1%

## calculate-13
### messy
dryer: wet solids come in at 1000 kg/h with 30% moisture (wet basis), leave with 5% moisture wet basis. kg/h water removed?
### solution
```python
import math
d=700
print(1000-d/0.95)
```
### answer
number 263.158 within 1%

## calculate-14
### messy
NPSH available in m. open tank, liquid level is 3 m ABOVE the pump, atm pressure 101.3 kPa, vapour pressure 19.9 kPa, density 983 kg/m3, friction loss in suction line 1.2 m, g 9.81
### solution
```python
import math
print((101.3-19.9)*1000/(983*9.81)+3-1.2)
```
### answer
number 10.2412 within 1%

## calculate-15
### messy
simply supported steel beam, 4 m span, point load 10 kN in the middle, E = 200 GPa, I = 8.0e-6 m4. deflection in the middle in mm? ignore its own weight
### solution
```python
import math
print(10e3*4**3/(48*200e9*8e-6)*1000)
```
### answer
number 8.33333 within 1%

## calculate-16
### messy
cantilever 1.5 m long with 2 kN hanging on the end. rectangular section 50 mm wide 100 mm high. max bending stress in MPa
### solution
```python
import math
M=2000*1.5
print(M/(0.05*0.1**2/6)/1e6)
```
### answer
number 36 within 1%

## calculate-17
### messy
steel rod, 20 mm diameter, 3 m long, pulled with 50 kN. E=200 GPa. how much longer does it get, mm
### solution
```python
import math
print(50e3*3/(math.pi*0.01**2*200e9)*1000)
```
### answer
number 2.38732 within 1%

## calculate-18
### messy
Pipe is 80 m long, installed at 10 C and runs at 180 C. expansion coefficient 12e-6 per K. how many mm does it grow
### solution
```python
import math
print(80*12e-6*170*1000)
```
### answer
number 163.2 within 1%

## calculate-19
### messy
concrete slab 12 m x 8 m x 150 mm thick, 10% extra for waste. trucks bring 6 m3 each. how many m3 do I order in total (just the volume with the waste)
### solution
```python
import math
print(12*8*0.15*1.1)
```
### answer
number 15.84 within 1%

## calculate-20
### messy
and how many trucks for a slab 25 x 14 m, 200 mm thick, 5% waste, 7 m3 per truck? whole trucks
### solution
```python
import math
print(math.ceil(25*14*0.2*1.05/7))
```
### answer
number 11 exactly

## calculate-21
### messy
flow through an orifice, 30 mm hole, Cd 0.61, water, pressure difference 40 kPa, density 1000. ignore the velocity of approach. in litres per second
### solution
```python
import math
print(0.61*math.pi*0.03**2/4*math.sqrt(2*40000/1000)*1000)
```
### answer
number 3.85662 within 1%

## calculate-22
### messy
what inside pipe diameter do i need so 60 m3/h goes at 1.8 m/s. in mm, exact value not the next standard size
### solution
```python
import math
print(math.sqrt(4*60/3600/(math.pi*1.8))*1000)
```
### answer
number 108.578 within 1%

## calculate-23
### messy
heat loss through a wall in W. 20 m2, 200 mm brick k=0.7 W/mK and then 50 mm insulation k=0.035. inside surface 22 C, outside surface -8 C. no air films
### solution
```python
import math
print(20*30/(0.2/0.7+0.05/0.035))
```
### answer
number 350 within 1%

## calculate-24
### messy
Voltage drop: 48 V dc, load 15 A, cable run 25 m ONE WAY (so there and back), copper 6 mm2, resistivity 0.0175 ohm mm2/m. volts lost?
### solution
```python
import math
print(15*0.0175*50/6)
```
### answer
number 2.1875 within 1%

## calculate-25
### messy
3 phase motor 400 V line to line, 11 kW output, efficiency 0.9, power factor 0.85. line current in amps
### solution
```python
import math
print(11000/0.9/(math.sqrt(3)*400*0.85))
```
### answer
number 20.7544 within 1%

## calculate-26
### messy
battery 12 V 100 Ah, we only want to use 50% of it. load is 60 W through an inverter with 85% efficiency. how many hours
### solution
```python
import math
print(12*100*0.5/(60/0.85))
```
### answer
number 8.5 within 1%

## calculate-27
### messy
compress air adiabatically (reversible) from 1 bar abs 25 C to 6 bar abs. gamma 1.4. outlet temp in C
### solution
```python
import math
print(298.15*6**(0.4/1.4)-273.15)
```
### answer
number 224.316 within 2%

## calculate-28
### messy
settling speed of a small particle with stokes law, diameter 50 micron, particle 2650 kg/m3 in water 1000 kg/m3, viscosity 0.001 Pa s, g 9.81. give it in mm/s
### solution
```python
import math
print(9.81*(2650-1000)*(50e-6)**2/(18*0.001)*1000)
```
### answer
number 2.24812 within 1%

## calculate-29
### messy
gear: motor 1450 rpm, 18 teeth on the motor driving 63 teeth, then on that same second shaft a 20 tooth driving a 50 tooth one. rpm at the output
### solution
```python
import math
print(1450*18/63*20/50)
```
### answer
number 165.714 within 1%

## calculate-30
### messy
need the force on a flat vertical gate, 2 m wide and 3 m high, top edge exactly at the water surface, water only on one side. kN, density 1000, g=9.81
### solution
```python
import math
print(1000*9.81*1.5*6/1000)
```
### answer
number 88.29 within 1%
