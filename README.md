# smech-nettle-translator

Compatibility headers that let C code written for the **nettle 3** API build against **nettle 4**.

Nettle 4.0 made two source-incompatible changes:

- `<nettle/sha.h>` is gone (it used to include `sha1.h`, `sha2.h` and `sha3.h`).
- Every hash and MAC `*_digest` function lost its length argument:
  `sha256_digest(ctx, length, out)` is now `sha256_digest(ctx, out)`.

Instead of patching each program, the translator generates a directory of shim headers that sit in front of
the real ones. A shim includes the real header (`#include_next`) and redefines the affected functions as macros
that accept the old argument list and drop the length. The list of functions is read from the installed
nettle headers, so it follows the nettle version present at build time.

## Use

    smech-nettle-translator generate --destdir /tmp/stage --prefix /usr

writes `include/smech-nettle-translator/nettle/*.h` and `share/pkgconfig/smech-nettle-translator.pc`.
A package that needs the old API then builds with:

    CFLAGS="$CFLAGS $(pkg-config --cflags smech-nettle-translator)"

In an RPM recipe, add `BuildRequires: smech-nettle-translator-devel` and that flag. The `-devel` package
requires `nettle-devel >= 4`; the real headers stay installed and are what the shims forward to.

## What it covers

Functions whose last parameter is `uint8_t *digest` and that nettle 4 declares with
`#define X nettle_X`: `md2`, `md4`, `md5`, `ripemd160`, `sha1`, `sha2` (all sizes), `sha3`, `sm3`, `streebog`,
`gosthash94`, `hmac_*`, `cmac*`, `gcm*`, `ccm*`, `eax*`, `ocb*`, `poly1305`, `umac`, `chacha-poly1305`.
Signing functions such as `rsa_sha1_sign_digest` did not change and are left alone.

## Limits

- **Source compatibility only.** It does not make a binary built for nettle 3 run on nettle 4.
- **Calls only.** A bare function name used as a value (for example `(nettle_hash_digest_func *) sha1_digest`)
  is not translated, because the old function pointer type took a length. Such code needs a real patch.
- **Old style only.** Code already using the two-argument form must not be built with the shims on the path.
- Other nettle 4 changes (removed ciphers, changed struct layouts) are not covered. Add them to `ALIASES` or
  open an issue if a package needs more.

## Tested

`python3 -m unittest discover -s tests` generates the headers from the installed nettle 4, compiles C code
written for the old API, runs it, and compares the SHA-1, SHA-256, SHA-512, MD5 and HMAC-SHA-256 output with
Python's `hashlib`. It also checks that the same code fails to compile without the translator. The unpatched
`stoken` 0.93 source (`stc-nettle.c`) compiles against nettle 4.0 with the shims and fails without them.

## License

MIT. Written by Smech with Claude Sonnet 5.5 (AI-assisted).
