"""Test mühiti — core import olunmadan ƏVVƏL env təyin olunur.

Hər test sessiyası müvəqqəti baza və çıxış qovluğu ilə, işlər isə
inline (sinxron) rejimdə işləyir.
"""
import os
import tempfile

_tmp = tempfile.mkdtemp(prefix="vga-test-")
os.environ["DB_PATH"] = os.path.join(_tmp, "test.db")
os.environ["OUTPUT_DIR"] = os.path.join(_tmp, "output")
os.environ["QUEUE_MODE"] = "inline"
os.environ["FREE_CREDITS"] = "20"
os.environ["BETA_CODES"] = "BETA2027"
