"""Synthesize original paper, wax and pop Foley with Python 3. No samples or music."""
import math
import random
import wave
from array import array

rate = 48000
rng = random.Random(15)
mix = [0.] * (rate * 7)

def effect(t, length, volume, hz, end, noise=0, attack=0.015):
    phase = last = 0.
    for i in range(int(length * rate)):
        u = i / (length * rate)
        j = round(t * rate) + i
        if j >= len(mix):
            break
        phase += math.tau * (hz + u * (end - hz)) / rate
        last += .30 * (rng.uniform(-1,1) - last)
        env = min(1, u / attack) * (1-u)**2
        mix[j] += volume * env * ((1-noise)*math.sin(phase) + noise*last)

effect(.36,.32,.12,440,164,.08)
effect(1.24,1.04,.44,0,0,1,.48)
effect(1.41,.26,.12,185,580)
effect(2.26,.14,.18,135,65,.3)
effect(2.61,.52,.105,260,1060,.18,.22)
for i in range(5):
    t = 3.40 + i*.40
    effect(t,.12,.13,185,80,.4)
    for j in range(18):
        effect(t+j*.020,.048,rng.uniform(.14,.36),0,0,1,.25)
effect(5.42,.39,.13,900,310,.09)
for i in [2,4,7,10]:
    effect(5.5+i*.05,.12,.065,1100+i*80,2250+i*45)
effect(6.15,.14,.2,145,56,.15)
effect(6.31,.23,.105,235,780)
effect(6.87,.13,.14,150,70,.15)
with wave.open('foley.wav','wb') as f:
    f.setparams((1,2,rate,0,'NONE','NONE'))
    f.writeframes(array('h',(round(32767*math.tanh(x)) for x in mix)).tobytes())
