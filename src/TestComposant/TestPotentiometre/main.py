from machine import ADC, Pin
import time

adc = ADC(Pin.board.A0)
adc.atten(ADC.ATTN_11DB)


def run_potentiometer_test():
    print("Turn the potentiometer knob (Ctrl+C to stop)...")
    while True:
        raw = adc.read_u16()              # 0 to 65535
        percent = (raw / 65535) * 100     # 0% to 100%
        voltage = (raw / 65535) * 3.3     # ~0.0V to 3.3V at 11dB attenuation

        print(f"Raw: {raw:5d} | {percent:5.1f}% | {voltage:.2f} V")
        time.sleep(0.2)



try:
    run_potentiometer_test()
except KeyboardInterrupt:
    print("Test stopped.")