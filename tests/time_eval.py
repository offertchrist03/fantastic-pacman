import time

start = time.monotonic()
print(f"Type of monotonic: {type(start)}")
print("We sleep a little")
time.sleep(4)
elapsed = time.monotonic() - start
print(f"Elapsed time: {elapsed}")
