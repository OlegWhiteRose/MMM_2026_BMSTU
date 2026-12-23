"""Дискретно-событийная модель веб-сервера. Время в миллисекундах."""
from random import Random
from statistics import mean, stdev
from heapq import heappop, heappush
from collections import deque
import argparse, csv, math

def simulate(rate, delay, seed, mode, workers=8, overhead=.25, seconds=60, warm=10):
    rng = Random(seed)
    end = (warm + seconds)*1000
    start = warm*1000
    calendar, waiting, ready, times, delays = [], deque(), deque(), [], []
    t = 0
    while True:
        t += rng.expovariate(rate/1000)
        if t >= end: break
        heappush(calendar,(t,3,len(times)))
        times.append(t)
        delays.append(rng.expovariate(1/delay) if delay else 0)
    active = count = done = 0
    busy = False
    samples = []
    while calendar:
        now, event, i = heappop(calendar)
        if event == 3:                         # вход
            waiting.append(i)
        elif event == 2:                       # ответ внешней службы
            ready.append((i,1))
        elif event == 0:                       # завершение первой фазы
            busy = False
            heappush(calendar,(now+delays[i],2,i))
        else:                                  # отправка ответа клиенту
            busy = False
            active -= 1
            done += 1
            count += start <= now < end
            if times[i] >= start:
                samples.append(now-times[i])
        while waiting and (mode=='async' or active < workers):
            ready.append((waiting.popleft(),0))
            active += 1
        if ready and not busy:
            i, phase = ready.popleft()
            cost = 2 if not phase else 1 + (overhead if mode=='async' else 0)
            heappush(calendar,(now+cost,phase,i))
            busy = True
    assert done == len(times) and active == 0
    assert len(samples) == sum(t>=start for t in times)
    samples.sort()
    return (len(samples), count/seconds, mean(samples),
            samples[math.ceil(.95*len(samples))-1],
            100*sum(t<=150 for t in samples)/len(samples))

def main():
    p=argparse.ArgumentParser()
    for name,default in dict(rate=160,delay=40,seed=710,workers=8,seconds=60,warm=10,reps=10).items():
        p.add_argument('--'+name,type=int,default=default)
    p.add_argument('--overhead',type=float,default=.25)
    p.add_argument('--sweep',action='store_true')
    a=p.parse_args()
    if min(a.rate,a.workers,a.seconds,a.reps)<1 or min(a.warm,a.delay,a.overhead)<0:
        p.error('Проверьте диапазон параметров')
    cases=[(a.rate,a.delay)] if not a.sweep else [(r,d) for d in (40,5) for r in (60,120,160,180,220,280)]
    with open('runs.csv','w',newline='') as raw, open('summary.csv','w',newline='') as out:
        w,s=csv.writer(raw),csv.writer(out)
        w.writerow('rate delay mode seed n throughput mean_ms p95_ms sla_pct'.split())
        s.writerow('rate delay mode throughput mean_ms p95_ms sla_pct ci95_mean'.split())
        test_number = 0
        for r,d in cases:
            for mode in ('sync','async'):
                rows=[]
                for k in range(a.reps):
                    row=simulate(r,d,a.seed+k,mode,a.workers,a.overhead,a.seconds,a.warm)
                    w.writerow([r,d,mode,a.seed+k,*row])
                    rows.append(row)
                ci=2.262*stdev(x[2] for x in rows)/math.sqrt(10) if a.reps==10 else None
                result=[r,d,mode,*[round(mean(c),3) for c in list(zip(*rows))[1:]],round(ci,3) if ci!=None else '']
                s.writerow(result)
                test_number += 1
                label = 'Synchronous' if mode == 'sync' else 'Asynchronous'
                throughput, avg, p95, timely, margin = result[3:]
                uncertainty = f'+/- {margin:.3f} ms' if ci is not None else 'N/A (requires 10 runs)'
                print(f'\nTest {test_number:02d} - {label} request processing:')
                print(f'  Arrival rate: {r} req/s | Mean external delay: {d} ms | Runs: {a.reps}')
                print(f'  Throughput: {throughput:.3f} req/s | Mean response time: {avg:.3f} ms')
                print(f'  95th percentile: {p95:.3f} ms | Responses within 150 ms: {timely:.3f}%')
                print(f'  95% confidence margin for mean response time: {uncertainty}', flush=True)
if __name__=='__main__':
    main()
