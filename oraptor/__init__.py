# ORaptor — Disk Image Forensics
# Read-only forensic analysis of disk images (RAW / E01-header / VMDK / VDI /
# QCOW2 / VHD / VHDX): image-type identification, MBR & GPT partition parsing
# with unallocated-gap detection, signature carving (JPEG/PNG/GIF/PDF/ZIP/GZIP/
# 7Z/RAR/ELF/PE/SQLite/OLE), chunked MD5/SHA1/SHA256 and region hashing, ASCII
# strings with IOC extraction (URL/IP/email/paths), a block-entropy map for
# encrypted/compressed zones, and a full pipeline exporting JSON/TXT/CSV/HTML
# reports. Interactive menu plus a non-interactive CLI. Chain of custody is
# preserved — images are only read, never modified.

__version__ = "2.0.0"
__author__  = "khaled.s.haddad"
__website__ = "owlsec.org"
__license__ = "GPL-3.0"
