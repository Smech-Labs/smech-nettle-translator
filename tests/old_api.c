/* SPDX-License-Identifier: MIT */
/* SPDX-FileCopyrightText: 2026 Smech <smech@smech.xyz> */
/* Code written for the nettle 3 API: sha.h and the length argument of *_digest. */
#include <stdio.h>
#include <string.h>
#include <nettle/sha.h>
#include <nettle/md5.h>
#include <nettle/hmac.h>

static void hex(const uint8_t *p, size_t n) { for (size_t i = 0; i < n; i++) printf("%02x", p[i]); printf("\n"); }

int main(void)
{
	uint8_t out[64];
	struct sha1_ctx s1; struct sha256_ctx s2; struct sha512_ctx s5; struct md5_ctx m;
	struct hmac_sha256_ctx h;
	const uint8_t *abc = (const uint8_t *)"abc";

	sha1_init(&s1); sha1_update(&s1, 3, abc); sha1_digest(&s1, SHA1_DIGEST_SIZE, out); hex(out, SHA1_DIGEST_SIZE);
	sha256_init(&s2); sha256_update(&s2, 3, abc); sha256_digest(&s2, SHA256_DIGEST_SIZE, out); hex(out, SHA256_DIGEST_SIZE);
	sha512_init(&s5); sha512_update(&s5, 3, abc); sha512_digest(&s5, SHA512_DIGEST_SIZE, out); hex(out, SHA512_DIGEST_SIZE);
	md5_init(&m); md5_update(&m, 3, abc); md5_digest(&m, MD5_DIGEST_SIZE, out); hex(out, MD5_DIGEST_SIZE);
	hmac_sha256_set_key(&h, 3, (const uint8_t *)"key");
	hmac_sha256_update(&h, 3, abc);
	hmac_sha256_digest(&h, SHA256_DIGEST_SIZE, out); hex(out, SHA256_DIGEST_SIZE);
	return 0;
}
