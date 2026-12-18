"""Vendored third-party code in the OpenSSL, 7-Zip, libsodium, argon2 and
EquiX sources.

Declarations for recipe.VendoredComponent. OPENSSL, SEVENZIP and LIBSODIUM
are keyed (version, "mingw"/"msvc") and used by openssl.py, openssl_msvc.py,
sevenzip.py, sevenzip_msvc.py, libsodium.py and libsodium_msvc.py; the
argon2 and EquiX declarations are built by argon2_blake2b() and
equix_blake2b() at the end. The first three were first written by hand into
those families' provenance.json (#84, alongside the standalone BLAKE2
family) and are kept here so that a rebuild writes them again and
refresh_provenance.py keeps the committed records in step; the text below
is what those records said, unchanged.

source_sha256 is the digest of the file in the recipe's pinned source; the
pipeline checks it against the tree before building. The per-architecture
notes are measurements taken on the committed images (function names and
PicHashes against data/BLAKE2 and data/argon2) and describe those images: a
rebuild that changes the images should re-measure them, not carry them over.

libsodium's Argon2 entries are within scope of what vendored_components is
for, even though #84 was about BLAKE2: libsodium's crypto_pwhash/argon2/
directory is its copy of the P-H-C Argon2 reference implementation (core,
encoding, the fill-block variants and blake2b-long), compiled into every
libsodium image, so a body shared with data/argon2 is vendored code and not
misattribution.

Modules whose names start with an underscore are not recipe modules (see
recipes/__init__.py), so this one defines no RECIPES.
"""

from ..recipe import VendoredComponent


OPENSSL = {
    ("1.1.1w", "mingw"): [
        VendoredComponent(
            name="BLAKE2b (derived from the BLAKE2 reference implementation)",
            source_path="crypto/blake2/blake2b.c",
            source_sha256="a270a88442ff7a5ad50aeb98f201631733ecd94b3d16ccf4e293f326069870f4",
            upstream="https://github.com/BLAKE2/BLAKE2",
            notes_by_arch={
                "x64": ("Measured on this image: 10 functions (10 distinct "
                        "names) carry \"blake2\" in their name (BLAKE2b and "
                        "BLAKE2s). No function of 10+ instructions shares a "
                        "PicHash with the BLAKE2 2023-02-12 ref and sse "
                        "mingw13 x64 images (data/BLAKE2) apart from the "
                        "unnamed 15-instruction MinGW-w64 runtime routine "
                        "that every MinGW image compared carries."),
                "x86": ("Measured on this image: 10 functions (10 distinct "
                        "names) carry \"blake2\" in their name (BLAKE2b and "
                        "BLAKE2s). No function of 10+ instructions shares a "
                        "PicHash with the BLAKE2 2023-02-12 ref and sse "
                        "mingw13 x86 images (data/BLAKE2) apart from the "
                        "unnamed 15-instruction MinGW-w64 runtime routine "
                        "that every MinGW image compared carries."),
            },
            components=["libcrypto"],
        ),
        VendoredComponent(
            name="BLAKE2s (derived from the BLAKE2 reference implementation)",
            source_path="crypto/blake2/blake2s.c",
            source_sha256="3127b5f1e4b7c86b4b3f98906be4e02cbf6c6ddb76ec562df22bb90f8dc703e3",
            upstream="https://github.com/BLAKE2/BLAKE2",
            notes="Measurement recorded on the BLAKE2b entry.",
            components=["libcrypto"],
        ),
    ],
    ("1.1.1w", "msvc"): [
        VendoredComponent(
            name="BLAKE2b (derived from the BLAKE2 reference implementation)",
            source_path="crypto/blake2/blake2b.c",
            source_sha256="a270a88442ff7a5ad50aeb98f201631733ecd94b3d16ccf4e293f326069870f4",
            upstream="https://github.com/BLAKE2/BLAKE2",
            notes_by_arch={
                "x64": ("Measured on this image: 16 functions (16 distinct "
                        "names) carry \"blake2\" in their name (BLAKE2b and "
                        "BLAKE2s). 2 function(s) / 2 distinct PicHash(es) "
                        "shared at 10+ instructions with the BLAKE2 "
                        "2023-02-12 ref and sse msvc143 x64 images "
                        "(data/BLAKE2): U32TO8 (10), U8TOU32 (11)."),
                "x86": ("Measured on this image: 16 functions (16 distinct "
                        "names) carry \"blake2\" in their name (BLAKE2b and "
                        "BLAKE2s). 3 function(s) / 3 distinct PicHash(es) "
                        "shared at 10+ instructions with the BLAKE2 "
                        "2023-02-12 ref and sse msvc143 x86 images "
                        "(data/BLAKE2): rotr64 (18), U32TO8 (12), U8TOU32 "
                        "(12)."),
            },
            components=["libcrypto"],
        ),
        VendoredComponent(
            name="BLAKE2s (derived from the BLAKE2 reference implementation)",
            source_path="crypto/blake2/blake2s.c",
            source_sha256="3127b5f1e4b7c86b4b3f98906be4e02cbf6c6ddb76ec562df22bb90f8dc703e3",
            upstream="https://github.com/BLAKE2/BLAKE2",
            notes="Measurement recorded on the BLAKE2b entry.",
            components=["libcrypto"],
        ),
    ],
    ("3.0.15", "mingw"): [
        VendoredComponent(
            name="BLAKE2b (derived from the BLAKE2 reference implementation)",
            source_path="providers/implementations/digests/blake2b_prov.c",
            source_sha256="bccde7fd7872aa730cc157eaeeab905a187a32cae01102b4d46afdec8ba1a740",
            upstream="https://github.com/BLAKE2/BLAKE2",
            notes_by_arch={
                "x64": ("Measured on this image: 66 functions (55 distinct "
                        "names) carry \"blake2\" in their name (BLAKE2b and "
                        "BLAKE2s). No function of 10+ instructions shares a "
                        "PicHash with the BLAKE2 2023-02-12 ref and sse "
                        "mingw13 x64 images (data/BLAKE2) apart from the "
                        "unnamed 15-instruction MinGW-w64 runtime routine "
                        "that every MinGW image compared carries."),
                "x86": ("Measured on this image: 66 functions (55 distinct "
                        "names) carry \"blake2\" in their name (BLAKE2b and "
                        "BLAKE2s). No function of 10+ instructions shares a "
                        "PicHash with the BLAKE2 2023-02-12 ref and sse "
                        "mingw13 x86 images (data/BLAKE2) apart from the "
                        "unnamed 15-instruction MinGW-w64 runtime routine "
                        "that every MinGW image compared carries."),
            },
            components=["libcrypto"],
        ),
        VendoredComponent(
            name="BLAKE2s (derived from the BLAKE2 reference implementation)",
            source_path="providers/implementations/digests/blake2s_prov.c",
            source_sha256="17dd381dce21e15c42469c25de064ca28b2c8d5719349ad33d858c0c7ed51d32",
            upstream="https://github.com/BLAKE2/BLAKE2",
            notes="Measurement recorded on the BLAKE2b entry.",
            components=["libcrypto"],
        ),
    ],
    ("3.5.8", "mingw"): [
        VendoredComponent(
            name="BLAKE2b (derived from the BLAKE2 reference implementation)",
            source_path="providers/implementations/digests/blake2b_prov.c",
            source_sha256="89bd3c26f33a79873dcba798c9eecb8b2f586e07ee6f2d5fb466f839c941607e",
            upstream="https://github.com/BLAKE2/BLAKE2",
            notes_by_arch={
                "x64": ("Measured on this image: 77 functions (66 distinct "
                        "names) carry \"blake2\" in their name (BLAKE2b and "
                        "BLAKE2s). No function of 10+ instructions shares a "
                        "PicHash with the BLAKE2 2023-02-12 ref and sse "
                        "mingw13 x64 images (data/BLAKE2) apart from the "
                        "unnamed 15-instruction MinGW-w64 runtime routine "
                        "that every MinGW image compared carries. This "
                        "libcrypto also carries OpenSSL's own RFC 9106 "
                        "Argon2 KDF "
                        "(providers/implementations/kdfs/argon2.c, "
                        "Argon2d/i/id, not vendored from P-H-C): 10 "
                        "functions carry \"argon2\" in their name. No "
                        "function of 10+ instructions shares a PicHash with "
                        "argon2_20190702_mingw13_x64_libargon2.dll apart "
                        "from the unnamed 15-instruction MinGW-w64 runtime "
                        "routine that every MinGW image compared carries."),
                "x86": ("Measured on this image: 77 functions (66 distinct "
                        "names) carry \"blake2\" in their name (BLAKE2b and "
                        "BLAKE2s). No function of 10+ instructions shares a "
                        "PicHash with the BLAKE2 2023-02-12 ref and sse "
                        "mingw13 x86 images (data/BLAKE2) apart from the "
                        "unnamed 15-instruction MinGW-w64 runtime routine "
                        "that every MinGW image compared carries. This "
                        "libcrypto also carries OpenSSL's own RFC 9106 "
                        "Argon2 KDF "
                        "(providers/implementations/kdfs/argon2.c, "
                        "Argon2d/i/id, not vendored from P-H-C): 10 "
                        "functions carry \"argon2\" in their name. No "
                        "function of 10+ instructions shares a PicHash with "
                        "argon2_20190702_mingw13_x86_libargon2.dll apart "
                        "from the unnamed 15-instruction MinGW-w64 runtime "
                        "routine that every MinGW image compared carries."),
            },
            components=["libcrypto"],
        ),
        VendoredComponent(
            name="BLAKE2s (derived from the BLAKE2 reference implementation)",
            source_path="providers/implementations/digests/blake2s_prov.c",
            source_sha256="5ae09603694411a1f8cc3fabc1119f7ed9e37a627d1f592638d6a11453902945",
            upstream="https://github.com/BLAKE2/BLAKE2",
            notes="Measurement recorded on the BLAKE2b entry.",
            components=["libcrypto"],
        ),
    ],
}

SEVENZIP = {
    ("23.01", "mingw"): [
        VendoredComponent(
            name=("BLAKE2s and BLAKE2sp (rewritten from Samuel Neves' "
                  "public-domain code)"),
            source_path="C/Blake2s.c",
            source_sha256="fae58714b2bd87151aef4a002ceefb207167e4678376d410b1ea93c410b0926a",
            upstream="https://github.com/BLAKE2/BLAKE2",
            notes_by_arch={
                "x64": ("Measured on this image: 13 functions carry "
                        "\"blake2\" in their name, all BLAKE2s/BLAKE2sp (0 "
                        "BLAKE2b); heavily rewritten by Igor Pavlov, so an "
                        "upstream build is not expected to match. No "
                        "function of 10+ instructions shares a PicHash with "
                        "the BLAKE2 2023-02-12 ref and sse mingw13 x64 "
                        "images (data/BLAKE2) apart from the unnamed "
                        "15-instruction MinGW-w64 runtime routine that "
                        "every MinGW image compared carries."),
                "x86": ("Measured on this image: 13 functions carry "
                        "\"blake2\" in their name, all BLAKE2s/BLAKE2sp (0 "
                        "BLAKE2b); heavily rewritten by Igor Pavlov, so an "
                        "upstream build is not expected to match. No "
                        "function of 10+ instructions shares a PicHash with "
                        "the BLAKE2 2023-02-12 ref and sse mingw13 x86 "
                        "images (data/BLAKE2) apart from the unnamed "
                        "15-instruction MinGW-w64 runtime routine that "
                        "every MinGW image compared carries."),
            },
        ),
    ],
    ("23.01", "msvc"): [
        VendoredComponent(
            name=("BLAKE2s and BLAKE2sp (rewritten from Samuel Neves' "
                  "public-domain code)"),
            source_path="C/Blake2s.c",
            source_sha256="fae58714b2bd87151aef4a002ceefb207167e4678376d410b1ea93c410b0926a",
            upstream="https://github.com/BLAKE2/BLAKE2",
            notes_by_arch={
                "x64": ("Measured on this image: 17 functions carry "
                        "\"blake2\" in their name, all BLAKE2s/BLAKE2sp (0 "
                        "BLAKE2b); heavily rewritten by Igor Pavlov, so an "
                        "upstream build is not expected to match. No "
                        "function of 10+ instructions shares a PicHash with "
                        "the BLAKE2 2023-02-12 ref and sse msvc143 x64 "
                        "images (data/BLAKE2)."),
                "x86": ("Measured on this image: 17 functions carry "
                        "\"blake2\" in their name, all BLAKE2s/BLAKE2sp (0 "
                        "BLAKE2b); heavily rewritten by Igor Pavlov, so an "
                        "upstream build is not expected to match. No "
                        "function of 10+ instructions shares a PicHash with "
                        "the BLAKE2 2023-02-12 ref and sse msvc143 x86 "
                        "images (data/BLAKE2)."),
            },
        ),
    ],
    ("26.03", "mingw"): [
        VendoredComponent(
            name="BLAKE2sp (rewritten from Samuel Neves' CC0 BLAKE2 code)",
            source_path="C/Blake2s.c",
            source_sha256="9bd16d56cf8a88a6f43a8aa05d25eb55ee655064712781d7afd349b4edb323a5",
            upstream="https://github.com/BLAKE2/BLAKE2",
            notes_by_arch={
                "x64": ("Measured on this image: 25 functions carry "
                        "\"blake2\" in their name, all BLAKE2s/BLAKE2sp (0 "
                        "BLAKE2b); heavily rewritten by Igor Pavlov, so an "
                        "upstream build is not expected to match. No "
                        "function of 10+ instructions shares a PicHash with "
                        "the BLAKE2 2023-02-12 ref and sse mingw13 x64 "
                        "images (data/BLAKE2) apart from the unnamed "
                        "15-instruction MinGW-w64 runtime routine that "
                        "every MinGW image compared carries."),
                "x86": ("Measured on this image: 25 functions carry "
                        "\"blake2\" in their name, all BLAKE2s/BLAKE2sp (0 "
                        "BLAKE2b); heavily rewritten by Igor Pavlov, so an "
                        "upstream build is not expected to match. No "
                        "function of 10+ instructions shares a PicHash with "
                        "the BLAKE2 2023-02-12 ref and sse mingw13 x86 "
                        "images (data/BLAKE2) apart from the unnamed "
                        "15-instruction MinGW-w64 runtime routine that "
                        "every MinGW image compared carries."),
            },
        ),
    ],
    ("26.03", "msvc"): [
        VendoredComponent(
            name="BLAKE2sp (rewritten from Samuel Neves' CC0 BLAKE2 code)",
            source_path="C/Blake2s.c",
            source_sha256="9bd16d56cf8a88a6f43a8aa05d25eb55ee655064712781d7afd349b4edb323a5",
            upstream="https://github.com/BLAKE2/BLAKE2",
            notes_by_arch={
                "x64": ("Measured on this image: 34 functions carry "
                        "\"blake2\" in their name, all BLAKE2s/BLAKE2sp (0 "
                        "BLAKE2b); heavily rewritten by Igor Pavlov, so an "
                        "upstream build is not expected to match. No "
                        "function of 10+ instructions shares a PicHash with "
                        "the BLAKE2 2023-02-12 ref and sse msvc143 x64 "
                        "images (data/BLAKE2)."),
                "x86": ("Measured on this image: 34 functions carry "
                        "\"blake2\" in their name, all BLAKE2s/BLAKE2sp (0 "
                        "BLAKE2b); heavily rewritten by Igor Pavlov, so an "
                        "upstream build is not expected to match. No "
                        "function of 10+ instructions shares a PicHash with "
                        "the BLAKE2 2023-02-12 ref and sse msvc143 x86 "
                        "images (data/BLAKE2)."),
            },
        ),
    ],
}

LIBSODIUM = {
    ("1.0.18", "mingw"): [
        VendoredComponent(
            name="BLAKE2b reference implementation",
            source_path="src/libsodium/crypto_generichash/blake2b/ref/blake2b-ref.c",
            source_sha256="b712bc4f00a81ecec8fef02825506334983fa99e549107dc175ff1f48e3b17f6",
            upstream="https://github.com/BLAKE2/BLAKE2",
            notes_by_arch={
                "x64": ("Measured on this image: 34 functions carry "
                        "\"blake2\" in their name (BLAKE2b only). No "
                        "function of 10+ instructions shares a PicHash with "
                        "the BLAKE2 2023-02-12 ref and sse mingw13 x64 "
                        "images (data/BLAKE2) apart from the unnamed "
                        "15-instruction MinGW-w64 runtime routine that "
                        "every MinGW image compared carries."),
                "x86": ("Measured on this image: 34 functions carry "
                        "\"blake2\" in their name (BLAKE2b only). No "
                        "function of 10+ instructions shares a PicHash with "
                        "the BLAKE2 2023-02-12 ref and sse mingw13 x86 "
                        "images (data/BLAKE2) apart from the unnamed "
                        "15-instruction MinGW-w64 runtime routine that "
                        "every MinGW image compared carries."),
            },
        ),
        VendoredComponent(
            name="Argon2 reference implementation: core (P-H-C argon2 core.c)",
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-core.c",
            source_sha256="1850c013dd9a764fed92eabe128855ff3ebd63b517075141c5e56b117203bdf2",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes_by_arch={
                "x64": ("Argon2i and Argon2id only; libsodium carries no "
                        "Argon2d (0 function names contain \"argon2d\" "
                        "without \"argon2id\"). Measured on this image: 57 "
                        "functions carry \"argon2\" in their name (15 of "
                        "them 10+ instructions, the rest small API "
                        "accessors and wrappers). No function of 10+ "
                        "instructions shares a PicHash with "
                        "argon2_20190702_mingw13_x64_libargon2.dll "
                        "(P-H-C/phc-winner-argon2 20190702, commit 62358ba) "
                        "apart from the unnamed 15-instruction MinGW-w64 "
                        "runtime routine that every MinGW image compared "
                        "carries."),
                "x86": ("Argon2i and Argon2id only; libsodium carries no "
                        "Argon2d (0 function names contain \"argon2d\" "
                        "without \"argon2id\"). Measured on this image: 57 "
                        "functions carry \"argon2\" in their name (17 of "
                        "them 10+ instructions, the rest small API "
                        "accessors and wrappers). No function of 10+ "
                        "instructions shares a PicHash with "
                        "argon2_20190702_mingw13_x86_libargon2.dll "
                        "(P-H-C/phc-winner-argon2 20190702, commit 62358ba) "
                        "apart from the unnamed 15-instruction MinGW-w64 "
                        "runtime routine that every MinGW image compared "
                        "carries."),
            },
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: PHC string encoding "
                  "(P-H-C argon2 encoding.c)"),
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-encoding.c",
            source_sha256="9cee75b62668cab99398f595b9a571d3136fd6bc35e60679d9cfba25ccad25f2",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: API layer (P-H-C argon2 "
                  "argon2.c)"),
            source_path="src/libsodium/crypto_pwhash/argon2/argon2.c",
            source_sha256="3621714cd3677ecd346819a1e2e8b3e446a1465a5f35c2a8da1a5deae43587d3",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: portable fill_segment "
                  "(P-H-C argon2 ref.c)"),
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-fill-block-ref.c",
            source_sha256="5fbbace0055d92056cdcd7621a9694de1ef7046542f710e1a478c04b0ab423ba",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: SSSE3 fill_segment "
                  "(P-H-C argon2 opt.c)"),
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-fill-block-ssse3.c",
            source_sha256="b57e67f3c976bbfec062815b1ce0b3afc796c1bd80fea3868c60119c083408f7",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name="Argon2 reference implementation: AVX2 fill_segment",
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-fill-block-avx2.c",
            source_sha256="8192730e7e3c335d3a1924893b832e83832a3e87c7a26615bd4ae964d4509036",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name="Argon2 reference implementation: AVX-512F fill_segment",
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-fill-block-avx512f.c",
            source_sha256="1ee75ff725441be5c6f493f14ab3e14e427fd2bd33c27a2ac2bc3e84c80caacb",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: variable-length BLAKE2b "
                  "H' (P-H-C argon2 blake2b_long)"),
            source_path="src/libsodium/crypto_pwhash/argon2/blake2b-long.c",
            source_sha256="37f1b01973dd484e009346bc46d7eb16e74d2f9b5186c29f2d8df4a1d286ef2d",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
    ],
    ("1.0.18", "msvc"): [
        VendoredComponent(
            name="BLAKE2b reference implementation",
            source_path="src/libsodium/crypto_generichash/blake2b/ref/blake2b-ref.c",
            source_sha256="b712bc4f00a81ecec8fef02825506334983fa99e549107dc175ff1f48e3b17f6",
            upstream="https://github.com/BLAKE2/BLAKE2",
            notes_by_arch={
                "x64": ("Measured on this image: 37 functions carry "
                        "\"blake2\" in their name (BLAKE2b only). No "
                        "function of 10+ instructions shares a PicHash with "
                        "the BLAKE2 2023-02-12 ref and sse msvc143 x64 "
                        "images (data/BLAKE2)."),
                "x86": ("Measured on this image: 36 functions carry "
                        "\"blake2\" in their name (BLAKE2b only). No "
                        "function of 10+ instructions shares a PicHash with "
                        "the BLAKE2 2023-02-12 ref and sse msvc143 x86 "
                        "images (data/BLAKE2)."),
            },
        ),
        VendoredComponent(
            name="Argon2 reference implementation: core (P-H-C argon2 core.c)",
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-core.c",
            source_sha256="1850c013dd9a764fed92eabe128855ff3ebd63b517075141c5e56b117203bdf2",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes_by_arch={
                "x64": ("Argon2i and Argon2id only; libsodium carries no "
                        "Argon2d (0 function names contain \"argon2d\" "
                        "without \"argon2id\"). Measured on this image: 57 "
                        "functions carry \"argon2\" in their name (14 of "
                        "them 10+ instructions, the rest small API "
                        "accessors and wrappers). 5 function(s) / 4 "
                        "distinct PicHash(es) shared at 10+ instructions "
                        "with argon2_20190702_msvc143_x64_libargon2.dll "
                        "(P-H-C/phc-winner-argon2 20190702, commit "
                        "62358ba): load_block (38), store_block (38), "
                        "decode_decimal (35), b64_byte_to_char (37), "
                        "b64_char_to_byte (52)."),
                "x86": ("Argon2i and Argon2id only; libsodium carries no "
                        "Argon2d (0 function names contain \"argon2d\" "
                        "without \"argon2id\"). Measured on this image: 57 "
                        "functions carry \"argon2\" in their name (17 of "
                        "them 10+ instructions, the rest small API "
                        "accessors and wrappers). No function of 10+ "
                        "instructions shares a PicHash with "
                        "argon2_20190702_msvc143_x86_libargon2.dll "
                        "(P-H-C/phc-winner-argon2 20190702, commit "
                        "62358ba)."),
            },
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: PHC string encoding "
                  "(P-H-C argon2 encoding.c)"),
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-encoding.c",
            source_sha256="9cee75b62668cab99398f595b9a571d3136fd6bc35e60679d9cfba25ccad25f2",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: API layer (P-H-C argon2 "
                  "argon2.c)"),
            source_path="src/libsodium/crypto_pwhash/argon2/argon2.c",
            source_sha256="3621714cd3677ecd346819a1e2e8b3e446a1465a5f35c2a8da1a5deae43587d3",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: portable fill_segment "
                  "(P-H-C argon2 ref.c)"),
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-fill-block-ref.c",
            source_sha256="5fbbace0055d92056cdcd7621a9694de1ef7046542f710e1a478c04b0ab423ba",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: SSSE3 fill_segment "
                  "(P-H-C argon2 opt.c)"),
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-fill-block-ssse3.c",
            source_sha256="b57e67f3c976bbfec062815b1ce0b3afc796c1bd80fea3868c60119c083408f7",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name="Argon2 reference implementation: AVX2 fill_segment",
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-fill-block-avx2.c",
            source_sha256="8192730e7e3c335d3a1924893b832e83832a3e87c7a26615bd4ae964d4509036",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name="Argon2 reference implementation: AVX-512F fill_segment",
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-fill-block-avx512f.c",
            source_sha256="1ee75ff725441be5c6f493f14ab3e14e427fd2bd33c27a2ac2bc3e84c80caacb",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: variable-length BLAKE2b "
                  "H' (P-H-C argon2 blake2b_long)"),
            source_path="src/libsodium/crypto_pwhash/argon2/blake2b-long.c",
            source_sha256="37f1b01973dd484e009346bc46d7eb16e74d2f9b5186c29f2d8df4a1d286ef2d",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
    ],
    ("1.0.20", "mingw"): [
        VendoredComponent(
            name="BLAKE2b reference implementation",
            source_path="src/libsodium/crypto_generichash/blake2b/ref/blake2b-ref.c",
            source_sha256="b712bc4f00a81ecec8fef02825506334983fa99e549107dc175ff1f48e3b17f6",
            upstream="https://github.com/BLAKE2/BLAKE2",
            notes_by_arch={
                "x64": ("Measured on this image: 34 functions carry "
                        "\"blake2\" in their name (BLAKE2b only). No "
                        "function of 10+ instructions shares a PicHash with "
                        "the BLAKE2 2023-02-12 ref and sse mingw13 x64 "
                        "images (data/BLAKE2) apart from the unnamed "
                        "15-instruction MinGW-w64 runtime routine that "
                        "every MinGW image compared carries."),
                "x86": ("Measured on this image: 34 functions carry "
                        "\"blake2\" in their name (BLAKE2b only). No "
                        "function of 10+ instructions shares a PicHash with "
                        "the BLAKE2 2023-02-12 ref and sse mingw13 x86 "
                        "images (data/BLAKE2) apart from the unnamed "
                        "15-instruction MinGW-w64 runtime routine that "
                        "every MinGW image compared carries."),
            },
        ),
        VendoredComponent(
            name="Argon2 reference implementation: core (P-H-C argon2 core.c)",
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-core.c",
            source_sha256="0a386f401f14c2417f9ab6cc03bad124f4c1c035d4aa1396e8349bb299f38324",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes_by_arch={
                "x64": ("Argon2i and Argon2id only; libsodium carries no "
                        "Argon2d (0 function names contain \"argon2d\" "
                        "without \"argon2id\"). Measured on this image: 68 "
                        "functions carry \"argon2\" in their name (26 of "
                        "them 10+ instructions, the rest small API "
                        "accessors and wrappers). No function of 10+ "
                        "instructions shares a PicHash with "
                        "argon2_20190702_mingw13_x64_libargon2.dll "
                        "(P-H-C/phc-winner-argon2 20190702, commit 62358ba) "
                        "apart from the unnamed 15-instruction MinGW-w64 "
                        "runtime routine that every MinGW image compared "
                        "carries."),
                "x86": ("Argon2i and Argon2id only; libsodium carries no "
                        "Argon2d (0 function names contain \"argon2d\" "
                        "without \"argon2id\"). Measured on this image: 68 "
                        "functions carry \"argon2\" in their name (28 of "
                        "them 10+ instructions, the rest small API "
                        "accessors and wrappers). No function of 10+ "
                        "instructions shares a PicHash with "
                        "argon2_20190702_mingw13_x86_libargon2.dll "
                        "(P-H-C/phc-winner-argon2 20190702, commit 62358ba) "
                        "apart from the unnamed 15-instruction MinGW-w64 "
                        "runtime routine that every MinGW image compared "
                        "carries."),
            },
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: PHC string encoding "
                  "(P-H-C argon2 encoding.c)"),
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-encoding.c",
            source_sha256="d1743937f1e5549667fe2d6d65d1c35636b462c95c368fa0900d2e0c00ee223a",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: API layer (P-H-C argon2 "
                  "argon2.c)"),
            source_path="src/libsodium/crypto_pwhash/argon2/argon2.c",
            source_sha256="b91797fc040a6531ac6fd4220226c095d8855b22aa397875165b27c4b4945163",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: portable fill_segment "
                  "(P-H-C argon2 ref.c)"),
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-fill-block-ref.c",
            source_sha256="fcc5aa0b37892084c792e1eb8f5c096bbbf9a3ae6c0052efe9444818813cc005",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: SSSE3 fill_segment "
                  "(P-H-C argon2 opt.c)"),
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-fill-block-ssse3.c",
            source_sha256="8e539874a0e9a9337ffbb83b2ef2e9e6ee3ff40f47f44080859edcf220342d50",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name="Argon2 reference implementation: AVX2 fill_segment",
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-fill-block-avx2.c",
            source_sha256="57c29c603f97fcd367b60cf45ee9ea35fb5c231a5ea4598442fd540f8ecf80ba",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name="Argon2 reference implementation: AVX-512F fill_segment",
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-fill-block-avx512f.c",
            source_sha256="0d0b927d51d74a0c757c531eb162f3490dc5517cae8f14018f53ab00c6b41c5a",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: variable-length BLAKE2b "
                  "H' (P-H-C argon2 blake2b_long)"),
            source_path="src/libsodium/crypto_pwhash/argon2/blake2b-long.c",
            source_sha256="37f1b01973dd484e009346bc46d7eb16e74d2f9b5186c29f2d8df4a1d286ef2d",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
    ],
    ("1.0.20", "msvc"): [
        VendoredComponent(
            name="BLAKE2b reference implementation",
            source_path="src/libsodium/crypto_generichash/blake2b/ref/blake2b-ref.c",
            source_sha256="b712bc4f00a81ecec8fef02825506334983fa99e549107dc175ff1f48e3b17f6",
            upstream="https://github.com/BLAKE2/BLAKE2",
            notes_by_arch={
                "x64": ("Measured on this image: 37 functions carry "
                        "\"blake2\" in their name (BLAKE2b only). No "
                        "function of 10+ instructions shares a PicHash with "
                        "the BLAKE2 2023-02-12 ref and sse msvc143 x64 "
                        "images (data/BLAKE2)."),
                "x86": ("Measured on this image: 36 functions carry "
                        "\"blake2\" in their name (BLAKE2b only). No "
                        "function of 10+ instructions shares a PicHash with "
                        "the BLAKE2 2023-02-12 ref and sse msvc143 x86 "
                        "images (data/BLAKE2)."),
            },
        ),
        VendoredComponent(
            name="Argon2 reference implementation: core (P-H-C argon2 core.c)",
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-core.c",
            source_sha256="0a386f401f14c2417f9ab6cc03bad124f4c1c035d4aa1396e8349bb299f38324",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes_by_arch={
                "x64": ("Argon2i and Argon2id only; libsodium carries no "
                        "Argon2d (0 function names contain \"argon2d\" "
                        "without \"argon2id\"). Measured on this image: 70 "
                        "functions carry \"argon2\" in their name (27 of "
                        "them 10+ instructions, the rest small API "
                        "accessors and wrappers). 5 function(s) / 4 "
                        "distinct PicHash(es) shared at 10+ instructions "
                        "with argon2_20190702_msvc143_x64_libargon2.dll "
                        "(P-H-C/phc-winner-argon2 20190702, commit "
                        "62358ba): load_block (38), store_block (38), "
                        "decode_decimal (35), b64_byte_to_char (37), "
                        "b64_char_to_byte (52)."),
                "x86": ("Argon2i and Argon2id only; libsodium carries no "
                        "Argon2d (0 function names contain \"argon2d\" "
                        "without \"argon2id\"). Measured on this image: 68 "
                        "functions carry \"argon2\" in their name (28 of "
                        "them 10+ instructions, the rest small API "
                        "accessors and wrappers). No function of 10+ "
                        "instructions shares a PicHash with "
                        "argon2_20190702_msvc143_x86_libargon2.dll "
                        "(P-H-C/phc-winner-argon2 20190702, commit "
                        "62358ba)."),
            },
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: PHC string encoding "
                  "(P-H-C argon2 encoding.c)"),
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-encoding.c",
            source_sha256="d1743937f1e5549667fe2d6d65d1c35636b462c95c368fa0900d2e0c00ee223a",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: API layer (P-H-C argon2 "
                  "argon2.c)"),
            source_path="src/libsodium/crypto_pwhash/argon2/argon2.c",
            source_sha256="b91797fc040a6531ac6fd4220226c095d8855b22aa397875165b27c4b4945163",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: portable fill_segment "
                  "(P-H-C argon2 ref.c)"),
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-fill-block-ref.c",
            source_sha256="fcc5aa0b37892084c792e1eb8f5c096bbbf9a3ae6c0052efe9444818813cc005",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: SSSE3 fill_segment "
                  "(P-H-C argon2 opt.c)"),
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-fill-block-ssse3.c",
            source_sha256="8e539874a0e9a9337ffbb83b2ef2e9e6ee3ff40f47f44080859edcf220342d50",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name="Argon2 reference implementation: AVX2 fill_segment",
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-fill-block-avx2.c",
            source_sha256="57c29c603f97fcd367b60cf45ee9ea35fb5c231a5ea4598442fd540f8ecf80ba",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name="Argon2 reference implementation: AVX-512F fill_segment",
            source_path="src/libsodium/crypto_pwhash/argon2/argon2-fill-block-avx512f.c",
            source_sha256="0d0b927d51d74a0c757c531eb162f3490dc5517cae8f14018f53ab00c6b41c5a",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
        VendoredComponent(
            name=("Argon2 reference implementation: variable-length BLAKE2b "
                  "H' (P-H-C argon2 blake2b_long)"),
            source_path="src/libsodium/crypto_pwhash/argon2/blake2b-long.c",
            source_sha256="37f1b01973dd484e009346bc46d7eb16e74d2f9b5186c29f2d8df4a1d286ef2d",
            upstream="https://github.com/P-H-C/phc-winner-argon2",
            notes="Measurement recorded on the argon2-core.c entry.",
        ),
    ],
}


# --- BLAKE2b inside argon2 and EquiX (familiary/mcrit-data#122).
#
# validate --deep reports blake2b_increment_counter (22 instructions, MSVC
# x86) under BLAKE2, EquiX and argon2 at once. It is the same source three
# times: the Argon2 reference package carries its own BLAKE2b
# (src/blake2/blake2b.c, by two of the BLAKE2 authors), RandomX's Argon2
# subset copies that file, and HashX copies it again as hashx/src/blake2.c
# ("Original code from Argon2 reference source code package used under
# CC0"). These declarations record that on the argon2 and EquiX entries.
# The notes are measurements over the committed images: PicHashes of
# functions of 10+ instructions shared with data/BLAKE2, data/argon2 and
# data/EquiX of the same compiler and architecture.

_BLAKE2 = "https://github.com/BLAKE2/BLAKE2"

_MINGW_RUNTIME = ("the unnamed 15-instruction MinGW-w64 runtime routine that "
                  "every MinGW image compared carries")


def _argon2_msvc_notes(init_param, update):
    return {
        "x86": "Measured on this image: blake2b_increment_counter (22 "
               "instructions) and rotr64 (18) share a PicHash with the "
               "msvc143 x86 images of data/BLAKE2 and data/EquiX, and "
               "blake2b_init0 (17), %s (63) and %s (98) with those of "
               "data/EquiX, whose HashX carries a copy of this file."
               % (init_param, update),
        "x64": "Measured on this image: blake2b_init0 (17 instructions), %s "
               "(48) and %s (76) share a PicHash with the msvc143 x64 images "
               "of data/EquiX, whose HashX carries a copy of this file; no "
               "function of 10+ instructions shares one with data/BLAKE2."
               % (init_param, update),
    }


def argon2_blake2b(kind, randomx=False):
    """argon2's BLAKE2b: the reference package's own, or RandomX's copy."""
    if randomx:
        name = ("BLAKE2b (RandomX's copy of the Argon2 reference package's "
                "BLAKE2b, derived from the BLAKE2 reference implementation)")
        digest = ("71284511ea05c25665bdd47114ff7e63"
                  "a478f2773c3af557ca2fb56db29de721")
        prefix = "randomx_"
    else:
        name = ("BLAKE2b (the Argon2 reference package's own copy, derived "
                "from the BLAKE2 reference implementation)")
        digest = ("52519ccbc1e48f489ff444091f630d05"
                  "dadcc8f1ee61c5b7361e3a9618299c9a")
        prefix = ""
    if kind == "msvc":
        notes = _argon2_msvc_notes(prefix + "blake2b_init_param",
                                   prefix + "blake2b_update")
    else:
        text = ("Measured on this image: no named function of 10+ "
                "instructions shares a PicHash with data/BLAKE2 or "
                "data/EquiX; the only shared hash is " + _MINGW_RUNTIME + ".")
        notes = {"x86": text, "x64": text}
    return [VendoredComponent(name=name, source_path="src/blake2/blake2b.c",
                              source_sha256=digest, upstream=_BLAKE2,
                              notes_by_arch=notes)]


# Measured notes per (build, kind); a build with no committed images gets
# the declaration without a measurement.
_EQUIX_NOTES = {
    "msvc": {
        "x86": "Measured on this image: blake2b_increment_counter (22 "
               "instructions) and rotr64 (18) share a PicHash with the "
               "msvc143 x86 images of data/BLAKE2 and data/argon2, and "
               "blake2b_init0 (17), hashx_blake2b_init_param (63) and "
               "hashx_blake2b_update (98) with those of data/argon2.",
        "x64": "Measured on this image: blake2b_init0 (17 instructions), "
               "hashx_blake2b_init_param (48) and hashx_blake2b_update (76) "
               "share a PicHash with the msvc143 x64 images of data/argon2; "
               "no function of 10+ instructions shares one with "
               "data/BLAKE2.",
    },
    "mingw": {
        "x86": "Measured on this image: _blake2b_compress (5251 "
               "instructions) shares a PicHash with "
               "BLAKE2_2023-02-12-ref_mingw13_x86_blake2-ref.dll; the only "
               "other hash shared with data/BLAKE2 or data/argon2 is "
               + _MINGW_RUNTIME + ".",
        "x64": "Measured on this image: blake2b_compress (1682 "
               "instructions) shares a PicHash with "
               "BLAKE2_2023-02-12-ref_mingw13_x64_blake2-ref.dll; the only "
               "other hash shared with data/BLAKE2 or data/argon2 is "
               + _MINGW_RUNTIME + ".",
    },
    "linux": {
        "x86": "Measured on this image: blake2b_compress (5705 "
               "instructions) shares a PicHash with "
               "BLAKE2_2023-02-12-ref_gcc14_x86_blake2-ref.so, and nothing "
               "else of 10+ instructions with data/BLAKE2 or data/argon2.",
        "x64": "Measured on this image: blake2b_compress (1653 "
               "instructions) shares a PicHash with "
               "BLAKE2_2023-02-12-ref_gcc14_x64_blake2-ref.so, and nothing "
               "else of 10+ instructions with data/BLAKE2 or data/argon2.",
    },
}


def equix_blake2b(flavor, tevador=False):
    """HashX's blake2.c, in Tor's vendored tree or in tevador/equix."""
    if tevador:
        path = "hashx/src/blake2.c"
        digest = ("7b84153c8a78fab4d559007ef1613e6f"
                  "42a105d719ae0ee91f73348504e5b667")
        # Only the MSVC images of the tevador build are committed.
        notes = _EQUIX_NOTES["msvc"] if flavor == "msvc" else {}
    else:
        path = "src/ext/equix/hashx/src/blake2.c"
        digest = ("d08af54bac5db5d48adc792d5483a9c4"
                  "3e843cadada23736eed8470da1787250")
        notes = _EQUIX_NOTES[flavor]
    return [VendoredComponent(
        name="BLAKE2b (HashX's blake2.c, the Argon2 reference package's "
             "BLAKE2b used under CC0, derived from the BLAKE2 reference "
             "implementation)",
        source_path=path, source_sha256=digest, upstream=_BLAKE2,
        notes_by_arch=notes)]
