# 馬達測試：請先把車子架高、讓輪子離地！
# 依序：左輪前進 → 右輪前進 → 兩輪前進，每段 1 秒。
from machine import Pin, PWM
import time

LEFT_PINS = (10, 11)   # 實測：M2（GP10/11）是左輪
RIGHT_PINS = (12, 13)  # 實測：M1（GP12/13）是右輪
DUTY = int(0.5 * 65535)  # 50% 出力


def wheel(pins):
    a, b = PWM(Pin(pins[0])), PWM(Pin(pins[1]))
    a.freq(1000)
    b.freq(1000)
    a.duty_u16(0)
    b.duty_u16(0)
    return a, b


L = wheel(LEFT_PINS)
R = wheel(RIGHT_PINS)


def stop():
    for p in L + R:
        p.duty_u16(0)


try:
    print('1. 左輪前進（GP10）')
    L[0].duty_u16(DUTY); time.sleep(1); stop(); time.sleep(0.5)
    print('2. 右輪前進（GP12）')
    R[0].duty_u16(DUTY); time.sleep(1); stop(); time.sleep(0.5)
    print('3. 兩輪一起前進')
    L[0].duty_u16(DUTY); R[0].duty_u16(DUTY); time.sleep(1)
finally:
    stop()
    print('測試結束，已停車')
