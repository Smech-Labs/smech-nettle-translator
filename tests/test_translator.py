# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Smech <smech@smech.xyz>
import hashlib
import hmac
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from smech_nettle_translator import core  # noqa: E402

NETTLE_INC = os.environ.get("NETTLE_INCLUDE", "/usr/include/nettle")

SAMPLE = """
#define sha1_digest nettle_sha1_digest
#define ccm_digest nettle_ccm_digest
#define rsa_sha1_sign_digest nettle_rsa_sha1_sign_digest

void
sha1_digest(struct sha1_ctx *ctx,
	    uint8_t *digest);

void
ccm_digest(struct ccm_ctx *ctx, const void *cipher, nettle_cipher_func *f,
	   uint8_t *digest);

int
rsa_sha1_sign_digest(const struct rsa_private_key *key, const uint8_t *digest, mpz_t s);

void
not_aliased_digest(struct x *ctx, uint8_t *digest);
"""


class ParserTests(unittest.TestCase):
    def test_finds_simple_and_long_signatures(self):
        self.assertEqual(core.digest_functions(SAMPLE), {"sha1_digest": 2, "ccm_digest": 4})

    def test_ignores_sign_digest_and_unaliased(self):
        found = core.digest_functions(SAMPLE)
        self.assertNotIn("rsa_sha1_sign_digest", found)
        self.assertNotIn("not_aliased_digest", found)

    def test_shim_macro_drops_the_length(self):
        text = core.render_shim("sha1.h", {"sha1_digest": 2}, (4, 0))
        self.assertIn("#include_next <nettle/sha1.h>", text)
        self.assertIn("#define sha1_digest(a1, length, a2) nettle_sha1_digest((a1), (a2))", text)

    def test_length_goes_before_the_last_parameter(self):
        text = core.render_shim("ccm.h", {"ccm_digest": 4}, (4, 0))
        self.assertIn("#define ccm_digest(a1, a2, a3, length, a4) nettle_ccm_digest((a1), (a2), (a3), (a4))", text)


def _have_nettle4():
    try:
        return core.nettle_version(NETTLE_INC)[0] >= 4 and shutil.which("gcc") is not None
    except core.TranslatorError:
        return False


@unittest.skipUnless(_have_nettle4(), "needs gcc and the nettle 4 headers")
class CompileTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def _compile(self, extra):
        exe = os.path.join(self.tmp, "old_api")
        r = subprocess.run(["gcc", "-Wall", "-o", exe, os.path.join(HERE, "old_api.c")] + extra + ["-lnettle", "-lhogweed"],
                           capture_output=True, text=True)
        return r, exe

    def test_old_code_fails_without_the_translator(self):
        r, _ = self._compile([])
        self.assertNotEqual(r.returncode, 0)

    def test_old_code_builds_and_gives_correct_digests(self):
        files = core.generate(NETTLE_INC, destdir=self.tmp, prefix="/usr")
        self.assertTrue(any(f.endswith("nettle/sha.h") for f in files))
        inc = os.path.join(self.tmp, "usr", "include", "smech-nettle-translator")
        r, exe = self._compile(["-I" + inc])
        self.assertEqual(r.returncode, 0, r.stderr)
        out = subprocess.run([exe], capture_output=True, text=True, check=True).stdout.split()
        abc = b"abc"
        want = [hashlib.sha1(abc).hexdigest(), hashlib.sha256(abc).hexdigest(), hashlib.sha512(abc).hexdigest(),
                hashlib.md5(abc).hexdigest(), hmac.new(b"key", abc, hashlib.sha256).hexdigest()]
        self.assertEqual(out, want)

    def test_pkgconfig_file_is_written(self):
        core.generate(NETTLE_INC, destdir=self.tmp, prefix="/usr")
        with open(os.path.join(self.tmp, "usr", "share", "pkgconfig", "smech-nettle-translator.pc")) as f:
            pc = f.read()
        self.assertIn("Cflags: -I${includedir}", pc)
        self.assertIn("Requires: nettle >= 4", pc)


class VersionTests(unittest.TestCase):
    def test_refuses_nettle_3(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "version.h"), "w") as f:
                f.write("#define NETTLE_VERSION_MAJOR 3\n#define NETTLE_VERSION_MINOR 10\n")
            with self.assertRaises(core.TranslatorError):
                core.generate(d, destdir=os.path.join(d, "out"))


if __name__ == "__main__":
    unittest.main()
