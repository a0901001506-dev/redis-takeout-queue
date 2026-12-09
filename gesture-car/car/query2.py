# 第二次查詢：只讀資訊，不會讓車子動
import mangoblock
from mango import ble, bot

print('===== mangoblock')
print([a for a in dir(mangoblock) if not a.startswith('__')])

print('===== BLE 常數')
for k in ['SERVICE_UUID', 'RX_UUID', 'TX_UUID', 'TX_UUID_NO_NOTIFY',
          'CHAR_NEW_LINE', 'CHAR_RETURN', 'HEAD_START', 'HEAD_MID', 'HEAD_END']:
    print('  ', k, '=', repr(getattr(ble.BLE, k, None)))

print('===== Motion 常數')
for k in ['STOP', 'FORWARD', 'BACKWARD', 'LEFT', 'RIGHT', 'ROT_LEFT', 'ROT_RIGHT', 'RUN_DUTY']:
    print('  ', k, '=', getattr(bot.Motion, k))

# 故意不給參數呼叫，從錯誤訊息看出需要幾個參數
def probe(label, fn, *args):
    try:
        r = fn(*args)
        print('  ', label, 'OK ->', r)
        return r
    except Exception as e:
        print('  ', label, '錯誤:', type(e).__name__, e)

print('===== 建構子')
b = probe('BLE()', ble.BLE)
probe('MangoBot()', bot.MangoBot)

if b:
    print('===== BLE 物件內容')
    for a in dir(b):
        if not a.startswith('_'):
            v = getattr(b, a)
            if type(v).__name__ in ('int', 'str', 'bool', 'bytes', 'UART', 'NoneType'):
                print('  ', a, '=', repr(v))
