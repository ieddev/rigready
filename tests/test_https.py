"""Safe connections with an expired certificate in the store of Windows (rig_https.py)."""

import http.server
import os
import shutil
import ssl
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import rig_https  # noqa: E402


def make(folder):
    """Root, intermediate, a second certificate of that same intermediate that is over its date, and one for localhost."""
    def run(*args):
        subprocess.run(["openssl", *args], cwd=folder, check=True, capture_output=True)

    def write(name, text):
        with open(os.path.join(folder, name), "w") as f:
            f.write(text)
    write("ca.ext", "basicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign,cRLSign\nsubjectKeyIdentifier=hash\n")
    write("site.ext", "subjectAltName=DNS:localhost\nauthorityKeyIdentifier=keyid\n")
    write("ca.cnf", "[ca]\ndefault_ca=d\n[d]\ndatabase=index.txt\nnew_certs_dir=.\nserial=serial\ndefault_md=sha256\npolicy=p\n"
                    "[p]\ncommonName=supplied\n[req]\ndistinguished_name=n\n[n]\n")
    write("index.txt", "")
    write("serial", "20\n")
    for name, subject in (("root", "Test root"), ("mid", "Test intermediate"), ("site", "localhost")):
        run("req", "-new", "-newkey", "rsa:2048", "-nodes", "-config", "ca.cnf", "-keyout", name + ".key", "-out", name + ".csr", "-subj", f"/CN={subject}")
    run("x509", "-req", "-in", "root.csr", "-signkey", "root.key", "-days", "30", "-extfile", "ca.ext", "-out", "root.pem")
    run("x509", "-req", "-in", "mid.csr", "-CA", "root.pem", "-CAkey", "root.key", "-set_serial", "2", "-days", "30", "-extfile", "ca.ext", "-out", "mid.pem")
    run("ca", "-batch", "-config", "ca.cnf", "-in", "mid.csr", "-cert", "root.pem", "-keyfile", "root.key", "-startdate", "20200101000000Z",
        "-enddate", "20210101000000Z", "-extfile", "ca.ext", "-notext", "-out", "old.pem")
    run("x509", "-req", "-in", "site.csr", "-CA", "mid.pem", "-CAkey", "mid.key", "-set_serial", "3", "-days", "30", "-extfile", "site.ext", "-out", "site.pem")

    def read(name):
        with open(os.path.join(folder, name + ".pem")) as f:
            return f.read()
    with open(os.path.join(folder, "chain.pem"), "w") as f:
        f.write(read("site") + read("mid"))
    return {name: ssl.PEM_cert_to_DER_cert(read(name)) for name in ("root", "mid", "old")}


@unittest.skipUnless(shutil.which("openssl"), "needs openssl")
class TestExpired(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.mkdtemp(prefix="rigready-tls-")
        cls.addClassCleanup(shutil.rmtree, cls.folder, True)
        try:
            cls.der = make(cls.folder)
        except subprocess.CalledProcessError as error:
            raise unittest.SkipTest(f"openssl: {error.stderr[-300:]}")

        class Hello(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"hello")

            def log_message(self, *_):
                pass
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Hello)
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.load_cert_chain(os.path.join(cls.folder, "chain.pem"), os.path.join(cls.folder, "site.key"))
        cls.server.socket = tls.wrap_socket(cls.server.socket, server_side=True)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(cls.server.shutdown)

    def open(self, context, host="localhost"):
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=context))
        with opener.open(f"https://{host}:{self.server.server_port}/", timeout=10) as r:
            return r.read()

    def store(self, *names):
        """The certificate store of Windows with these in it."""
        def certificates(store):
            return [(self.der[n], "x509_asn", True) for n in names if (n == "root") == (store == "ROOT")]
        return mock.patch.object(ssl, "enum_certificates", certificates, create=True)

    def test_python_itself_fails_and_we_do_not(self):
        everything = ssl.create_default_context(cadata=self.der["old"] + self.der["root"])
        with self.assertRaises(urllib.error.URLError) as failed:
            self.open(everything)
        self.assertIn("certificate has expired", str(failed.exception))
        self.assertTrue(rig_https.is_certificate(failed.exception))
        with self.store("old", "root"):
            self.assertEqual(self.open(rig_https.context()), b"hello")

    def test_still_checks_everything_else(self):
        with self.store("old", "root"):
            with self.assertRaises(urllib.error.URLError):
                self.open(rig_https.context(), "127.0.0.1")               # another name than in the certificate
        with self.store("mid", "old"):
            context = rig_https.context()
        self.assertEqual((context.verify_mode, context.check_hostname), (ssl.CERT_REQUIRED, True))
        with self.store("old"), self.assertRaises(urllib.error.URLError):  # nobody we trust
            self.open(rig_https.context())

    def test_expired(self):
        self.assertTrue(rig_https.expired(self.der["old"]))
        self.assertFalse(rig_https.expired(self.der["root"]))
        self.assertFalse(rig_https.expired(b"nonsense"))
        self.assertFalse(rig_https.readable(b"nonsense"))


class TestInstall(unittest.TestCase):
    def test_only_on_windows(self):
        with mock.patch.object(urllib.request, "install_opener") as install:
            with mock.patch.object(sys, "platform", "linux"):
                rig_https.install()
            install.assert_not_called()

    def test_other_errors(self):
        self.assertFalse(rig_https.is_certificate(urllib.error.URLError(OSError("offline"))))
        self.assertFalse(rig_https.is_certificate(OSError("offline")))

    @unittest.skipUnless(sys.platform == "win32", "Windows")
    def test_real_store(self):
        context = rig_https.context()
        self.assertGreater(len(context.get_ca_certs()), 5)
        self.assertEqual((context.verify_mode, context.check_hostname), (ssl.CERT_REQUIRED, True))


if __name__ == "__main__":
    unittest.main()
