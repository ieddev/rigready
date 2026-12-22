"""A simulated Ham Radio Deluxe on a free port. It understands the questions of rig_hrd.py and remembers all it was asked."""

import socketserver
import struct
import threading

FT991A = {"get context": "1", "get version": "6.8", "get radios": "1:FT-991A,2:IC-7300", "get radio": "FT-991A",
          "get buttons": "TX,Tuner,A / B", "get dropdowns": "Mode,AGC", "get dropdown-list {Mode}": "LSB,USB,CW-U,FM,DATA-LSB,DATA-USB",
          "get dropdown-text {Mode}": "Mode: DATA-USB", "get frequency": "14074000"}


class FakeHrd:
    """framed: like HRD 5 and 6. table: what differs from FT991A. pieces: send the answer in small pieces."""

    def __init__(self, framed=True, pieces=False, table=None):
        self.asked, table = [], {**FT991A, **(table or {})}
        fake = self

        class Handler(socketserver.BaseRequestHandler):
            def handle(self):
                while True:
                    try:
                        data = self.request.recv(4096)
                    except OSError:
                        return
                    if not data:
                        return
                    if (data[4:8] == struct.pack("<I", 0x1234ABCD)) != framed:
                        return                              # another version: hangs up
                    question = data[16:].decode("utf-16-le").rstrip("\0") if framed else data.decode().rstrip("\r")
                    fake.asked.append(question)
                    answer = table.get(question.split("] ", 1)[-1], "")
                    if framed:
                        body = (answer + "\0").encode("utf-16-le")
                        out = struct.pack("<4I", 16 + len(body), 0x1234ABCD, 0xABCD1234, 0) + body
                    else:
                        out = (answer + "\r\n").encode()
                    for i in range(0, len(out), 5 if pieces else len(out)):
                        self.request.sendall(out[i:i + (5 if pieces else len(out))])

        self.server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.server.shutdown()
        self.server.server_close()
