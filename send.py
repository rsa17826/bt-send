import socket, subprocess

sink = subprocess.check_output(["pactl", "get-default-sink"], text=True).strip()

server = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
server.bind((socket.BDADDR_ANY, 22))
server.listen(1)
print("waiting for phone")
phone, addr = server.accept()
print("connected", addr)

rec = subprocess.Popen(
  [
    "parec",
    "-d",
    sink + ".monitor",
    "--raw",
    "--format=s16le",
    "--rate=22050",
    "--channels=1",
    "--latency-msec=50",
  ],
  stdout=subprocess.PIPE,
)
# import array

while chunk := rec.stdout.read(4096):
  # print(max(map(abs, array.array("h", chunk))), end="\r", flush=True)
  phone.sendall(chunk)

raise RuntimeError(f"parec stopped with code {rec.wait()}")
