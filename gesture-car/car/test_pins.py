# 逐一測試 4 個馬達腳位：請先把車子架高、讓輪子離地！
# 每次只讓「一個」腳位輸出，其他都是 0，記下每一段是哪個輪子、往前還是往後。
from machine import Pin, PWM
import time

PINS = [10, 11, 12, 13]
DUTY = int(0.5 * 65535)

pwms = {}
for n in PINS:
    p = PWM(Pin(n))
    p.freq(1000)
    p.duty_u16(0)
    pwms[n] = p


def stop():
    for p in pwms.values():
        p.duty_u16(0)


try:
    for i, n in enumerate(PINS, 1):
        print('第', i, '段：只開 GP%d …' % n)
        pwms[n].duty_u16(DUTY)
        time.sleep(2)
        stop()
        print('   停')
        time.sleep(2)
finally:
    stop()
    print('測試結束，已停車')
