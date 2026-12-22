<h1 align="center">🦉 ORaptor</h1>

<p align="center"><b>Disk Image Forensics</b><br/>
Identify · Partition · Carve · Hash · Strings · Entropy · Report</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000" alt="Platform Linux"/>
  <img src="https://img.shields.io/badge/Category-OForensics-0a0a0a?style=flat-square&labelColor=b30000" alt="Category OForensics"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000" alt="License GPL-3.0-only"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-1.0-0a0a0a?style=flat-square&labelColor=b30000" alt="Version 1.0"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/ORaptor/releases/tag/v1.0"><b>⬇️ Download v1.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** — ORaptor only reads images, never modifies them. Analyse images you are authorised to examine. Unauthorised use is illegal.

## 📌 Overview

> 🔓 Fully open source (GNU GPL-3.0) · standard library only — no dependencies.

ORaptor is a read-only **disk image forensics** toolkit. It **identifies** image
containers (RAW / E01-header / VMDK / VDI / QCOW2 / VHD / VHDX), parses **MBR**
and **GPT** partition tables and highlights **unallocated gaps**, **carves** files
by signature (JPEG, PNG, GIF, PDF, ZIP, GZIP, 7Z, RAR, ELF, PE, SQLite, OLE),
computes chunked **MD5/SHA1/SHA256** and **region** hashes, extracts **ASCII
strings** with **IOC** detection (URLs, IPs, emails, Unix/Windows paths), builds
a **block-entropy map** to flag encrypted/compressed zones, and runs a **full
pipeline** that exports **JSON / TXT / CSV / HTML** reports. Runs as an
interactive menu or a non-interactive CLI.

## 💭 Why I built this

Triage on a seized image usually means juggling `file`, `fdisk`, `foremost`,
`strings` and a hashing tool, then stitching the output together by hand. I
wanted one offline, dependency-free tool that identifies the container, maps the
partitions and gaps, carves the obvious artefacts, hashes for chain of custody,
pulls IOCs out of the strings, and flags high-entropy regions — then drops a
single report in JSON, CSV and HTML, all while never writing a byte back to the
evidence.

## ✨ Features

- **Identify** RAW / E01-header / VMDK / VDI / QCOW2 / VHD / VHDX
- Parse **MBR** & **GPT** partition tables + **unallocated gap** detection
- **Signature carving** — JPEG PNG GIF PDF ZIP GZIP 7Z RAR ELF PE SQLite OLE
- Chunked **MD5/SHA1/SHA256** (full or sampled) and **region** hashing
- **Strings + IOC** extraction (URL / IPv4 / email / Unix & Windows paths)
- **Block-entropy map** — encrypted/compressed region hints
- **Full pipeline** → JSON / TXT / CSV / HTML reports
- Read-only, chain-of-custody preserving; interactive menu and CLI

## ⚙️ Requirements

- **Linux**
- Prebuilt binary: nothing else needed
- From source: Python 3.8+, standard library only

## 📥 Install

```bash
git clone https://github.com/owlsecx/ORaptor.git
cd ORaptor
pip install .        # stdlib only, no dependencies
# or: python3 -m oraptor
```

## 🚀 Usage

```bash
ORaptor                                              # interactive menu
ORaptor --image disk.img --identify                  # container type / size
ORaptor --image disk.img --partitions                # MBR/GPT + gaps
ORaptor --image disk.img --carve --scan-mb 128       # signature carving
ORaptor --image disk.img --full --output /tmp/out    # full pipeline + reports
```

## 🗂️ Project layout

A Python package (`oraptor/`): `constants`, `colours`, `path_safety`, `session`,
`magics`, `banner`, `readers`, `hashing`, `partitions`, `carving`, `strings_ioc`,
`gaps`, `entropy`, `report_writer`, `modules`, `help_text`, `menu`, `cli` and
`entry_point`.

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/ORaptor/issues).

See [TRUST.md](https://github.com/owlsecx/owl-os/blob/main/TRUST.md) for release verification and licensing information.

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
