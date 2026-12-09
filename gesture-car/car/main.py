# 芒果小車（X2-Lite 主板）手勢遙控接收程式
# 從藍牙模組接收手機網頁傳來的 "M,左,右\n"（-100 ~ 100），控制左右輪。
#
# 安全設計：0.6 秒沒收到指令就自動停車；收到看不懂的資料不會動。

from machine import UART, Pin, PWM
import time

# ======== 可調整的設定 ========
# 腳位來自韌體的 board.py：M1A=12, M1B=13, M2A=11, M2B=10, BLE TX=GP0, RX=GP1
LEFT_PINS = (10, 11)    # 左輪 (A, B)：實測 M2（GP10/11）是左輪
RIGHT_PINS = (12, 13)   # 右輪 (A, B)：實測 M1（GP12/13）是右輪
SWAP_SIDES = False      # 左右輪裝反了（指左卻往右轉）→ 改成 True
INVERT_LEFT = False     # 左輪轉的方向相反 → 改成 True
INVERT_RIGHT = False    # 右輪轉的方向相反 → 改成 True
MIN_DUTY = 30           # 馬達最小出力（%），太小輪子會轉不動
PWM_FREQ = 1000
TIMEOUT_MS = 600        # 多久沒收到指令就停車
BAUDS = [9600, 115200, 57600, 38400, 19200]  # 藍牙模組的鮑率，會自動試出正確的
BAUD_TRY_MS = 2500      # 每種鮑率試多久
# =============================


class Wheel:
    def __init__(self, pins, invert):
        a, b = pins
        if invert:
            a, b = b, a
        self.a = PWM(Pin(a))
        self.b = PWM(Pin(b))
        self.a.freq(PWM_FREQ)
        self.b.freq(PWM_FREQ)
        self.set(0)

    def set(self, speed):  # speed: -100 ~ 100
        speed = max(-100, min(100, speed))
        if speed == 0:
            self.a.duty_u16(0)
            self.b.duty_u16(0)
            return
        pct = MIN_DUTY + (100 - MIN_DUTY) * abs(speed) / 100
        duty = int(pct / 100 * 65535)
        if speed > 0:
            self.a.duty_u16(duty)
            self.b.duty_u16(0)
        else:
            self.a.duty_u16(0)
            self.b.duty_u16(duty)


lp, rp = (RIGHT_PINS, LEFT_PINS) if SWAP_SIDES else (LEFT_PINS, RIGHT_PINS)
left = Wheel(lp, INVERT_LEFT)
right = Wheel(rp, INVERT_RIGHT)
led = Pin(25, Pin.OUT)


def stop():
    left.set(0)
    right.set(0)


def open_uart(baud):
    return UART(0, baudrate=baud, tx=Pin(0), rx=Pin(1), timeout=0)


def parse(line):
    # "M,左,右" → (左, 右)；格式不對回傳 None
    try:
        parts = line.strip().split(',')
        if len(parts) == 3 and parts[0] == 'M':
            return int(parts[1]), int(parts[2])
    except ValueError:
        pass
    return None


def run():
    stop()
    baud_i = 0
    uart = open_uart(BAUDS[baud_i])
    locked = False                      # 已找到正確鮑率
    baud_since = time.ticks_ms()
    last_cmd = None                     # 最後一次收到有效指令的時間
    buf = b''
    print('等待手機連線…（鮑率', BAUDS[baud_i], '）')

    while True:
        now = time.ticks_ms()

        n = uart.any()
        if n:
            buf += uart.read(n)
            if len(buf) > 200:          # 一直沒有換行 → 多半是亂碼，清掉
                buf = buf[-50:]
            while b'\n' in buf:
                raw, buf = buf.split(b'\n', 1)
                try:
                    cmd = parse(raw.decode())
                except UnicodeError:
                    cmd = None
                if cmd:
                    if not locked:
                        locked = True
                        print('已連上！鮑率 =', BAUDS[baud_i])
                    last_cmd = now
                    left.set(cmd[0])
                    right.set(cmd[1])
                    led.value(1)

        # 安全機制：太久沒收到指令 → 停車
        if last_cmd is not None and time.ticks_diff(now, last_cmd) > TIMEOUT_MS:
            stop()
            last_cmd = None
            locked = False
            baud_since = now
            print('沒收到指令，已停車')

        # 還沒收到有效指令 → 輪流試不同鮑率，LED 慢閃
        if last_cmd is None:
            led.value((now // 400) % 2)
            if not locked and time.ticks_diff(now, baud_since) > BAUD_TRY_MS:
                baud_i = (baud_i + 1) % len(BAUDS)
                uart.deinit()
                uart = open_uart(BAUDS[baud_i])
                buf = b''
                baud_since = now

        time.sleep_ms(5)


try:
    run()
finally:
    stop()  # 按 Thonny 的停止鍵或出錯時，一定先停車
    print('程式結束，已停車')
