import socket, subprocess, threading, collections

sink = subprocess.check_output(["pactl", "get-default-sink"], text=True).strip()


def stream(phone):
  phone.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 4096)
  rec = subprocess.Popen(
    ["parec", "-d", sink + ".monitor", "--raw", "--format=s16le", "--rate=16000", "--channels=1", "--latency-msec=20"],
    stdout=subprocess.PIPE,
  )
  chunks = collections.deque(maxlen=4) # about 90 ms, oldest dropped first
  ready = threading.Condition()

  def capture():
    while chunk := rec.stdout.read(1024):
      with ready:
        if len(chunks) == chunks.maxlen:
          print("link too slow, dropping audio")

        chunks.append(chunk)
        ready.notify()


    with ready:
      chunks.append(b"") # tells the sender that parec ended
      ready.notify()


  threading.Thread(target=capture, daemon=True).start()
  try:
    while True:
      with ready:
        ready.wait_for(lambda: chunks)
        chunk = chunks.popleft()

      if not chunk:
        raise RuntimeError(f"parec stopped with code {rec.wait()}")

      phone.sendall(chunk)


  except OSError as error:
    print("disconnected:", error)

  finally:
    rec.kill()
    rec.wait()
    phone.close()


server = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
server.bind((socket.BDADDR_ANY, 22))
server.listen(1)
current = None

while True:
  print("waiting for phone")
  phone, addr = server.accept()
  print("connected", addr)
  if current and current.fileno() != -1: # old connection still open
    current.shutdown(socket.SHUT_RDWR)

  current = phone
  threading.Thread(target=stream, args=(phone,), daemon=True).start()
