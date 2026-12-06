import math
import os
import select
import shutil
import subprocess
import sys
import termios
import time
import tty

# ANSI Colors
R = "\033[0m"
B = "\033[1m"
CYAN = "\033[38;5;51m"
BLUE = "\033[38;5;33m"
DBLUE = "\033[38;5;18m"
GREEN = "\033[38;5;46m"
NEON = "\033[38;5;120m"
DGREEN = "\033[38;5;22m"
YELLOW = "\033[38;5;226m"
GOLD = "\033[38;5;214m"
RED = "\033[38;5;196m"
PURPLE = "\033[38;5;141m"
WHITE = "\033[38;5;255m"
GRAY = "\033[38;5;244m"

RAW_MAP = [
    "          .::::::.               .::::.                 .::::::::::::::::.   ",
    "       .::::::::::::.         .::::::::::.         .::::::::::::::::::::::. ",
    "     .:::::::::::::::.      .::::::::::::.      .::::::::::::::::::::::::::",
    "    .::::::::::::::::::      '::::::::::::'     .:::::::::::::::::::::::::::",
    "    ::::::::::::::::::'        '::::::::'       ::::::::::::::::::::::::::::",
    "     '::::::::::::::::           '::::'         '::::::::::::::::::::::::::'",
    "       '::::::::::::'            .::::.           '::::::::::::::::::::::'  ",
    "         '::::::::'            .::::::::.            ':::::::::::::::::'    ",
    "           '::::'             .::::::::::.              '::::::::::::'      ",
    "            .::.              ::::::::::::                '::::::::'        ",
    "          .::::.              '::::::::::'                  ':::::'         ",
    "         .::::::.              '::::::::'                     '::'          ",
    "         ::::::::                '::::'                 .::::::.            ",
    "         '::::::'                 '::'                .::::::::::.          ",
    "          '::::'                                      ::::::::::::          ",
    "            '::'                                      '::::::::::'          ",
    "                                                        '::::::::'            ",
    "                                                          ':::::'             ",
    "                                                            '::'              ",
]
MAP_W = max(len(r) for r in RAW_MAP)
WORLD_MAP = [r.ljust(MAP_W) for r in RAW_MAP]

# Comprehensive knowledge base: key -> (Display Name, Type Badge, Real Description)
KNOWLEDGE_DB = {
    # Shell & Core CLI Commands
    "clear": (
        "clear",
        "SHELL COMMAND",
        "Clears the visible terminal screen and resets the cursor view so you can work on a clean display.",
    ),
    "ls": (
        "ls",
        "SHELL COMMAND",
        "Lists files and directories inside the current working directory, often with permissions, sizes, or hidden entries.",
    ),
    "cd": (
        "cd",
        "SHELL COMMAND",
        "Changes the current working directory in the shell (for example, moving into a project folder or back with cd ..).",
    ),
    "pwd": (
        "pwd",
        "SHELL COMMAND",
        "Prints the full path of the current working directory where your terminal session is located.",
    ),
    "cat": (
        "cat",
        "FILE COMMAND",
        "Reads, displays, or concatenates the contents of text files directly in the terminal output.",
    ),
    "nano": (
        "nano",
        "TERMINAL EDITOR",
        "A lightweight command-line text editor used in Termux and Linux to view or edit scripts, configs, and Markdown files.",
    ),
    "vim": (
        "vim",
        "TERMINAL EDITOR",
        "A powerful modal terminal text editor widely used by developers and sysadmins for fast code and config editing.",
    ),
    "rm": (
        "rm",
        "FILE COMMAND",
        "Removes files or directories from storage (use with caution, especially with -r or -f flags, as deletion is permanent).",
    ),
    "cp": (
        "cp",
        "FILE COMMAND",
        "Copies files or directories from a source location to a destination path.",
    ),
    "mv": (
        "mv",
        "FILE COMMAND",
        "Moves files or directories from one path to another, and is also used to rename files.",
    ),
    "mkdir": (
        "mkdir",
        "FILE COMMAND",
        "Creates one or more new directories (folders) at the specified path.",
    ),
    "chmod": (
        "chmod",
        "PERMISSION COMMAND",
        "Changes read, write, and execute permissions on files or scripts (such as making a script executable with chmod +x).",
    ),
    "ps": (
        "ps",
        "SYSTEM COMMAND",
        "Displays a snapshot of currently running processes along with their PIDs and command names.",
    ),
    "top": (
        "top",
        "SYSTEM MONITOR",
        "Shows a real-time interactive view of running processes, CPU usage, and memory consumption.",
    ),
    "kill": (
        "kill",
        "PROCESS COMMAND",
        "Sends a termination or control signal to a running process using its Process ID (PID).",
    ),
    "grep": (
        "grep",
        "TEXT SEARCH TOOL",
        "Searches text or log output for lines matching a specific word, string, or regular expression pattern.",
    ),
    "awk": (
        "awk",
        "TEXT PROCESSING",
        "A pattern-scanning and text-processing language used to filter, format, and extract columns from structured text.",
    ),
    "sed": (
        "sed",
        "STREAM EDITOR",
        "A stream editor used to search, find-and-replace, insert, or delete text in files or command pipelines.",
    ),
    "tar": (
        "tar",
        "ARCHIVE UTILITY",
        "Creates and extracts archive files (such as .tar, .tar.gz, or .tgz) used for bundling code, backups, and releases.",
    ),
    "unzip": (
        "unzip",
        "ARCHIVE UTILITY",
        "Extracts compressed .zip archive files into a directory.",
    ),
    "zip": (
        "zip",
        "ARCHIVE UTILITY",
        "Compresses files and folders into a portable .zip archive.",
    ),
    "ssh": (
        "ssh",
        "REMOTE ACCESS TOOL",
        "Secure Shell client used to connect to remote servers or devices over an encrypted network connection.",
    ),
    "ping": (
        "ping",
        "NETWORK UTILITY",
        "Sends ICMP echo requests to a host or IP address to test reachability and measure round-trip response latency.",
    ),
    "traceroute": (
        "traceroute",
        "NETWORK UTILITY",
        "Traces the network hops/routers packets pass through on the way from your device to a destination host.",
    ),
    "ifconfig": (
        "ifconfig",
        "NETWORK COMMAND",
        "Displays or configures network interface details such as IP addresses and interface status.",
    ),
    "ip": (
        "ip",
        "NETWORK COMMAND",
        "Modern Linux/Termux networking utility for viewing and managing IP addresses, routes, and network interfaces.",
    ),
    "wget": (
        "wget",
        "DOWNLOAD UTILITY",
        "Downloads files, archives, or web resources from HTTP, HTTPS, or FTP URLs directly in the terminal.",
    ),

    # Package Managers & Runtimes
    "git": (
        "git",
        "VERSION CONTROL",
        "Distributed version control system used to track code changes, manage branches, and clone or push GitHub repositories.",
    ),
    "pkg": (
        "pkg",
        "TERMUX PKG MANAGER",
        "Termux's high-level package wrapper around apt for installing, updating, and removing packages cleanly.",
    ),
    "apt": (
        "apt",
        "PACKAGE MANAGER",
        "Advanced Package Tool used to update package lists and install or upgrade system packages.",
    ),
    "pip": (
        "pip",
        "PYTHON PKG MANAGER",
        "Package installer for Python used to install, upgrade, and manage third-party Python libraries and dependencies.",
    ),
    "python": (
        "python",
        "RUNTIME / LANGUAGE",
        "High-level programming language runtime used to build scripts, automation tools, CLI apps, web backends, and AI utilities.",
    ),
    "python3": (
        "python3",
        "RUNTIME / LANGUAGE",
        "Command invoking Python 3 to execute scripts, modules, or virtual environments.",
    ),
    "nodejs": (
        "Node.js",
        "JS RUNTIME",
        "JavaScript runtime built on Chrome's V8 engine for running JavaScript outside the browser, including CLI tools and servers.",
    ),
    "npm": (
        "npm",
        "NODE PKG MANAGER",
        "Default package manager for Node.js used to install JavaScript packages and run project scripts.",
    ),
    "golang": (
        "Go (Golang)",
        "COMPILER / LANGUAGE",
        "Compiled systems programming language known for fast execution, concurrency, and single-binary CLI security tools.",
    ),
    "rust": (
        "Rust",
        "COMPILER / LANGUAGE",
        "Memory-safe compiled systems language used for high-performance tools and low-level software.",
    ),
    "php": (
        "PHP",
        "SCRIPTING LANGUAGE",
        "Server-side scripting language commonly used for web applications and local/remote web testing.",
    ),
    "perl": (
        "Perl",
        "SCRIPTING LANGUAGE",
        "General-purpose scripting language strong in text parsing, regular expressions, and legacy utilities.",
    ),
    "ruby": (
        "Ruby",
        "SCRIPTING LANGUAGE",
        "Dynamic programming language used in web apps and security frameworks such as Metasploit.",
    ),
    "jq": (
        "jq",
        "JSON PROCESSOR",
        "Lightweight command-line JSON processor for parsing, filtering, and formatting JSON API responses.",
    ),
    "tmux": (
        "tmux",
        "TERMINAL MULTIPLEXER",
        "Terminal multiplexer that lets you keep sessions running in the background and split panes or windows.",
    ),
    "screen": (
        "screen",
        "TERMINAL MULTIPLEXER",
        "Terminal session manager allowing persistent background sessions across disconnects.",
    ),
    "proot": (
        "proot",
        "USER-SPACE TOOL",
        "Emulates chroot, bind mounts, and privilege behaviors in user space without requiring root access.",
    ),
    "termux-api": (
        "Termux:API",
        "ANDROID BRIDGE PKG",
        "Connects Termux scripts with Android features like notifications, clipboard, battery info, and device sensors.",
    ),

    # Build & System Dependencies
    "clang": (
        "clang",
        "C/C++ COMPILER",
        "LLVM-based C and C++ compiler used to compile native code and build Python/system packages with C extensions.",
    ),
    "make": (
        "make",
        "BUILD DEPENDENCY",
        "Build automation tool that reads Makefiles to compile binaries and build software from source.",
    ),
    "cmake": (
        "cmake",
        "BUILD SYSTEM",
        "Cross-platform build configuration generator used when compiling C/C++ projects and native dependencies.",
    ),
    "openssl": (
        "OpenSSL",
        "CRYPTO LIBRARY/PKG",
        "Toolkit and library providing SSL/TLS encryption protocols, certificates, and cryptographic primitives.",
    ),
    "libssl": (
        "libssl",
        "SSL/TLS DEPENDENCY",
        "Shared SSL/TLS library required by network clients, servers, and security tools for encrypted connections.",
    ),
    "libffi": (
        "libffi",
        "FFI DEPENDENCY",
        "Foreign Function Interface library allowing code in one language to call routines written in another language.",
    ),
    "libxml2": (
        "libxml2",
        "XML PARSER LIBRARY",
        "C library for parsing and manipulating XML documents, often required as a build dependency for web/data tools.",
    ),
    "libxslt": (
        "libxslt",
        "XSLT LIBRARY",
        "XSLT stylesheet processor library built on libxml2, commonly needed when installing XML-related packages.",
    ),
    "sqlite3": (
        "SQLite3",
        "EMBEDDED DATABASE",
        "Lightweight serverless SQL database engine and CLI tool that stores structured data in a single local file.",
    ),

    # Python & Security / Network Libraries
    "requests": (
        "requests",
        "PYTHON HTTP LIB",
        "Popular Python library for sending HTTP/HTTPS requests, working with REST APIs, and fetching web responses cleanly.",
    ),
    "beautifulsoup4": (
        "BeautifulSoup4",
        "HTML PARSER LIB",
        "Python library used to parse HTML and XML documents and extract links, tags, or structured page data.",
    ),
    "bs4": (
        "bs4 (BeautifulSoup)",
        "HTML PARSER LIB",
        "Import name for BeautifulSoup4, used to parse and navigate HTML/XML markup in Python.",
    ),
    "scapy": (
        "Scapy",
        "PACKET CRAFTING LIB",
        "Python library for crafting, sending, sniffing, and dissecting network packets across protocols.",
    ),
    "paramiko": (
        "Paramiko",
        "SSH PYTHON LIB",
        "Python implementation of the SSHv2 protocol for secure remote connections, command execution, and SFTP.",
    ),
    "cryptography": (
        "cryptography",
        "CRYPTO PYTHON LIB",
        "Python library providing modern cryptographic recipes, symmetric/asymmetric encryption, hashing, and X.509 handling.",
    ),
    "pycryptodome": (
        "PyCryptodome",
        "CRYPTO PYTHON LIB",
        "Self-contained Python cryptographic library offering ciphers, hashes, MACs, and key generation primitives.",
    ),
    "rich": (
        "Rich",
        "TERMINAL UI LIB",
        "Python library for rendering rich text, tables, progress bars, syntax highlighting, and styled terminal output.",
    ),
    "colorama": (
        "Colorama",
        "TERMINAL COLOR LIB",
        "Python library for cross-platform ANSI color formatting in terminal text output.",
    ),
    "flask": (
        "Flask",
        "PYTHON WEB LIB",
        "Lightweight Python web microframework used to build web apps, dashboards, and lightweight APIs.",
    ),
    "fastapi": (
        "FastAPI",
        "PYTHON API LIB",
        "Modern, fast Python web framework for building APIs with automatic validation and interactive docs.",
    ),
    "aiohttp": (
        "aiohttp",
        "ASYNC HTTP LIB",
        "Asynchronous HTTP client/server library for Python asyncio used for high-concurrency web requests.",
    ),
    "socket": (
        "socket",
        "STDLIB NETWORK MOD",
        "Python standard library module for low-level TCP/UDP network sockets, port checks, and client/server connections.",
    ),
    "os": (
        "os",
        "STDLIB SYSTEM MOD",
        "Python standard library module for interacting with the operating system, file paths, environment variables, and directories.",
    ),
    "sys": (
        "sys",
        "STDLIB RUNTIME MOD",
        "Python standard library module providing access to interpreter variables, CLI arguments, stdin/stdout, and exit codes.",
    ),
    "subprocess": (
        "subprocess",
        "STDLIB PROCESS MOD",
        "Python standard library module for spawning new processes, running external commands, and capturing their output.",
    ),

    # Security, Recon, Web, Forensics & Crypto Tools
    "nmap": (
        "Nmap",
        "NETWORK SCANNER",
        "Scans networks to discover active hosts, open ports, running services, and OS versions for authorized security audits.",
    ),
    "sqlmap": (
        "SQLMap",
        "SQL INJECTION AUDIT",
        "Tests web parameters for SQL injection flaws and helps verify and patch database query vulnerabilities on permitted targets.",
    ),
    "hydra": (
        "Hydra",
        "AUTH SECURITY AUDIT",
        "Audits login services (such as SSH, FTP, HTTP, and others) against weak password policies in authorized environments.",
    ),
    "nikto": (
        "Nikto",
        "WEB SERVER AUDIT",
        "Checks web servers for outdated software versions, risky files, and server misconfigurations during permitted audits.",
    ),
    "gobuster": (
        "Gobuster",
        "DIR & DNS FINDER",
        "Enumerates hidden web directories, files, and DNS subdomains during authorized reconnaissance and site auditing.",
    ),
    "dirsearch": (
        "dirsearch",
        "WEB PATH SCANNER",
        "Command-line tool that discovers hidden web paths, files, and directories on authorized web targets.",
    ),
    "ffuf": (
        "ffuf",
        "WEB FUZZER",
        "Fast web fuzzer used to discover hidden paths, parameters, and virtual hosts in authorized security testing.",
    ),
    "sherlock": (
        "Sherlock",
        "PUBLIC OSINT TOOL",
        "Checks public username presence across social platforms for open-source research and brand monitoring.",
    ),
    "whois": (
        "Whois",
        "DOMAIN & IP LOOKUP",
        "Looks up domain registration records, nameservers, and network ownership details for passive verification.",
    ),
    "dig": (
        "dig",
        "DNS LOOKUP TOOL",
        "Queries DNS name servers to inspect A, AAAA, MX, NS, TXT, and CNAME records for a domain.",
    ),
    "nslookup": (
        "nslookup",
        "DNS QUERY TOOL",
        "Interactive or command-line utility for querying DNS records and resolving domain names to IP addresses.",
    ),
    "netcat": (
        "Netcat",
        "TCP/UDP SOCKET TOOL",
        "Reads and writes data across TCP and UDP connections for port checks, banner inspection, and network debugging.",
    ),
    "nc": (
        "nc (Netcat)",
        "TCP/UDP SOCKET TOOL",
        "Short command name for Netcat, used for TCP/UDP socket testing, port probes, and network debugging.",
    ),
    "tshark": (
        "Tshark",
        "PACKET ANALYZER",
        "Captures and analyzes live network traffic from the terminal to debug protocols and monitor permitted networks.",
    ),
    "wireshark": (
        "Wireshark",
        "TRAFFIC INSPECTOR",
        "Inspects network packets and protocols in detail to diagnose connectivity issues and analyze network traffic.",
    ),
    "tcpdump": (
        "tcpdump",
        "PACKET SNIFFER",
        "Command-line packet analyzer for capturing and filtering network traffic on permitted interfaces.",
    ),
    "aircrack": (
        "Aircrack-ng",
        "WIFI SECURITY AUDIT",
        "Audits wireless capture handshakes and WPA/WPA2 security strength strictly on your own WiFi network.",
    ),
    "aircrack-ng": (
        "Aircrack-ng",
        "WIFI SECURITY AUDIT",
        "Suite of wireless auditing utilities for capturing packets and testing WPA/WPA2 security on your own network.",
    ),
    "metasploit": (
        "Metasploit",
        "EXPLOIT RESEARCH",
        "Validates known vulnerabilities inside controlled test labs to support defensive patching and security research.",
    ),
    "curl": (
        "Curl",
        "HTTP & API PROBE",
        "Sends HTTP/HTTPS requests to inspect headers, status codes, and API responses while debugging web services.",
    ),
    "burpsuite": (
        "Burp Suite",
        "WEB PROXY AUDIT",
        "Intercepts and inspects HTTP/HTTPS web traffic to analyze application security and request behavior.",
    ),
    "subfinder": (
        "Subfinder",
        "SUBDOMAIN DISCOVERY",
        "Enumerates passive subdomains for a target domain to map attack surface in authorized assessments.",
    ),
    "amass": (
        "Amass",
        "ATTACK SURFACE MAP",
        "Maps external network assets, DNS records, and subdomains for authorized reconnaissance and asset inventory.",
    ),
    "john": (
        "John the Ripper",
        "HASH AUDIT TOOL",
        "Tests password hash strength to identify weak passwords and enforce stronger hashing and credential policies.",
    ),
    "hashcat": (
        "Hashcat",
        "PASSWORD HASH AUDIT",
        "Password hash auditing utility used to evaluate hash resilience on authorized data.",
    ),
    "binwalk": (
        "Binwalk",
        "FIRMWARE ANALYZER",
        "Analyzes binary files and firmware images to inspect embedded structures, filesystems, and headers.",
    ),
    "exiftool": (
        "ExifTool",
        "METADATA TOOL",
        "Reads, writes, and edits metadata embedded inside images, documents, audio, and media files.",
    ),
    "steghide": (
        "Steghide",
        "STEGANOGRAPHY TOOL",
        "Embeds and extracts hidden data within supported image or audio cover files for authorized media testing.",
    ),
    "apktool": (
        "Apktool",
        "ANDROID APK TOOL",
        "Decodes and rebuilds Android APK resources and smali code for app analysis, localization, and debugging.",
    ),
}


def wrap_words(text, width):
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        w_part = w[:width]
        if not cur:
            cur = w_part
        elif len(cur) + 1 + len(w_part) <= width:
            cur += " " + w_part
        else:
            lines.append(cur)
            cur = w_part
    if cur:
        lines.append(cur)
    return lines


def get_term_size():
    try:
        sz = os.get_terminal_size()
        return max(38, sz.columns), max(24, sz.lines)
    except Exception:
        return 42, 32


def safe_inner_width(cols, desired=38):
    return min(desired, max(24, cols - 4))


def render_round_earth(angle, cols):
    """Round 3D globe centered horizontally without right-edge clipping."""
    rad = min(6.6, max(4.5, (cols - 8) / 4.2))
    aspect = 2.0
    half_w = int(math.ceil(rad * aspect))
    half_h = int(math.ceil(rad))

    lx, ly, lz = -0.58, -0.35, 0.78
    mh = len(WORLD_MAP)
    mw = MAP_W
    rows = []

    for y in range(-half_h, half_h + 1):
        line_buf = []
        for x in range(-half_w, half_w + 1):
            nx = x / (rad * aspect)
            ny = y / rad
            r2 = nx * nx + ny * ny

            if r2 <= 1.0:
                nz = math.sqrt(max(0.0, 1.0 - r2))
                light = max(0.15, nx * lx + ny * ly + nz * lz)

                lat = math.asin(max(-1.0, min(1.0, ny)))
                lon = math.atan2(nx, nz) + angle

                u = (lon / (2.0 * math.pi)) % 1.0
                v = max(0.0, min(0.999999, (lat / math.pi) + 0.5))

                mx = int(u * mw) % mw
                my = int(v * mh) % mh
                ch_src = WORLD_MAP[my][mx]

                if ch_src != " ":
                    ch = "@" if light > 0.68 else ("#" if light > 0.36 else "+")
                    col = (
                        NEON
                        if light > 0.72
                        else (GREEN if light > 0.40 else DGREEN)
                    )
                else:
                    ch = "~" if (x + y) % 4 == 0 else "."
                    col = (
                        CYAN
                        if light > 0.65
                        else (BLUE if light > 0.35 else DBLUE)
                    )
                line_buf.append((ch, f"{col}{ch}{R}"))
            else:
                line_buf.append((" ", " "))

        non_empty = [i for i, c in enumerate(line_buf) if c[0] != " "]
        if not non_empty:
            rows.append("")
            continue
        li, ri = non_empty[0], non_empty[-1] + 1
        trimmed_plain = "".join(c[0] for c in line_buf[li:ri])
        trimmed_col = "".join(c[1] for c in line_buf[li:ri])
        pad = max(0, (cols - len(trimmed_plain)) // 2)
        rows.append((" " * pad) + trimmed_col)

    return rows


def build_guide_prompt_box(cols):
    """Box with 'Codex BD Tools Details' title and custom instruction."""
    inner_w = safe_inner_width(cols, desired=38)
    lm = " " * max(0, (cols - (inner_w + 4)) // 2)

    def row_box(col_text, plain_text):
        p = plain_text[:inner_w]
        pad = max(0, inner_w - len(p))
        return f"{lm}{CYAN}│{R} {col_text}{' ' * pad} {CYAN}│{R}"

    bar = "═" * (inner_w + 2)
    top_cut = f"{lm}{PURPLE}{B}┌─/{'─' * (inner_w - 2)}\\─┐{R}"
    hdr_plain = "Codex BD Tools Details"[: max(10, inner_w - 4)]
    hdr_col = (
        f"{GOLD}★{R} {GREEN}{B}{hdr_plain.center(inner_w - 4)}{R} {GOLD}★{R}"
    )

    msg_1 = "Type any tool, pkg, dep or lib"
    msg_2 = "name and press Enter to see"
    msg_3 = "what it does in the detail box."

    out = [
        top_cut,
        row_box(hdr_col, f"* {hdr_plain.center(inner_w - 4)} *"),
        f"{lm}{PURPLE}╞{bar}╡{R}",
        row_box(f"{WHITE}{B}{msg_1.center(inner_w)}{R}", msg_1.center(inner_w)),
        row_box(f"{NEON}{B}{msg_2.center(inner_w)}{R}", msg_2.center(inner_w)),
        row_box(f"{YELLOW}{B}{msg_3.center(inner_w)}{R}", msg_3.center(inner_w)),
        f"{lm}{PURPLE}╞{bar}╡{R}",
    ]

    ex_plain = "Ex: clear | nmap | pip | requests"
    ex_col = f"{CYAN}{ex_plain[:inner_w].center(inner_w)}{R}"
    out.append(row_box(ex_col, ex_plain[:inner_w].center(inner_w)))

    act_plain = "clear | exit"
    act_col = f"{PURPLE}clear{R} {GRAY}|{R} {RED}exit{R}"
    out.append(row_box(act_col.center(inner_w + 18), act_plain.center(inner_w)))

    foot_plain = "CodeX BD • Khokon Talukdar"
    foot_col = f"{GRAY}{foot_plain[:inner_w].center(inner_w)}{R}"
    out.append(row_box(foot_col, foot_plain[:inner_w].center(inner_w)))
    out.append(f"{lm}{PURPLE}{B}└─\\{'─' * (inner_w - 2)}/─┘{R}")
    return out


def probe_installed_help(token):
    """If a command exists on PATH, try reading a short 1-line summary safely."""
    exe = shutil.which(token)
    if not exe:
        return None
    for flag in ["--version", "-V", "-v", "--help", "-h"]:
        try:
            proc = subprocess.run(
                [exe, flag],
                capture_output=True,
                text=True,
                timeout=1.2,
            )
            combined = (proc.stdout or proc.stderr or "").strip().splitlines()
            for ln in combined:
                clean = " ".join(ln.split())
                if clean and len(clean) >= 6:
                    return clean[:120]
        except Exception:
            continue
    return None


def lookup_real_info(raw_query):
    """Returns real info for tools, commands, packages, dependencies, and libraries."""
    token = raw_query.strip().split()[0].lower()
    if token in KNOWLEDGE_DB:
        return KNOWLEDGE_DB[token]

    # Partial match for known entries
    for k, val in KNOWLEDGE_DB.items():
        if len(token) >= 3 and (token == k or token in k):
            return val

    # Dependency / library heuristics
    if token.startswith("lib") or token.endswith("-dev") or token.endswith("dev"):
        return (
            raw_query.strip(),
            "SYSTEM DEPENDENCY",
            f"{raw_query.strip()} is a native system/development dependency providing headers or shared libraries needed to compile or run dependent software.",
        )
    if token.startswith("py-") or token.startswith("python-"):
        return (
            raw_query.strip(),
            "PYTHON LIBRARY / PKG",
            f"{raw_query.strip()} is a Python package/library providing reusable functions, modules, or integrations for Python applications.",
        )

    # Check if installed in Termux/Linux
    help_line = probe_installed_help(token)
    if help_line:
        return (
            raw_query.strip(),
            "INSTALLED CLI / TOOL",
            f"Installed executable ({token}): {help_line}",
        )

    return (
        raw_query.strip(),
        "TOOL / PKG / LIB INFO",
        f"{raw_query.strip()} is a software tool, package, dependency, or library used in development, system administration, or security workflows. Always use responsibly on authorized systems.",
    )


def show_centered_detail_dialog(query_name, cols, lines):
    """Centered detail box showing real info with smooth typing animation."""
    name, badge, description = lookup_real_info(query_name)
    inner_w = safe_inner_width(cols, desired=38)
    lm = " " * max(0, (cols - (inner_w + 4)) // 2)

    def d_row(col_text, plain_text):
        p = plain_text[:inner_w]
        pad = max(0, inner_w - len(p))
        return f"{lm}{GREEN}║{R} {col_text}{' ' * pad} {GREEN}║{R}"

    wrapped_full = wrap_words(description, max(16, inner_w - 2))
    total_chars = sum(len(x) for x in wrapped_full)
    step_size = max(4, total_chars // 24)
    steps = list(range(step_size, total_chars + 1, step_size)) + [total_chars]

    bar = "═" * (inner_w + 2)
    top_title = f"INFO: {name.upper()}"[: max(6, inner_w - 6)]
    eth_p = "ETHICAL & AUTHORIZED USE ONLY"[:inner_w]
    bot_tag = "CODEX-BD DETAIL"[: max(6, inner_w - 6)]

    for pos in steps:
        rem = pos
        shown_lines = []
        active_idx = 0
        for i, w_ln in enumerate(wrapped_full):
            if rem >= len(w_ln):
                shown_lines.append(w_ln)
                rem -= len(w_ln)
            elif rem > 0:
                shown_lines.append(w_ln[:rem])
                active_idx = i
                rem = 0
                break
            else:
                shown_lines.append("")
        while len(shown_lines) < len(wrapped_full):
            shown_lines.append("")

        dialog_lines = [
            f"{lm}{GREEN}{B}╔══[ {GOLD}{top_title} {GREEN}]══╗{R}",
            d_row(
                f"{CYAN}{B}{badge[:inner_w].center(inner_w)}{R}",
                badge[:inner_w].center(inner_w),
            ),
            f"{lm}{GREEN}╟{bar}╢{R}",
        ]

        for i, s_ln in enumerate(shown_lines):
            has_cur = pos < total_chars and i == active_idx
            cur_sym = "▌" if has_cur else ""
            max_txt = max(0, inner_w - (1 if has_cur else 0))
            txt_part = s_ln[:max_txt]
            plain_part = txt_part + cur_sym
            col_part = (
                f"{NEON}{B}{txt_part}{R}"
                + (f"{YELLOW}{cur_sym}{R}" if has_cur else "")
            )
            dialog_lines.append(d_row(col_part, plain_part))

        dialog_lines.append(f"{lm}{GREEN}╟{bar}╢{R}")
        dialog_lines.append(
            d_row(f"{RED}{B}{eth_p.center(inner_w)}{R}", eth_p.center(inner_w))
        )
        dialog_lines.append(f"{lm}{GREEN}{B}╚══[ {PURPLE}{bot_tag} {GREEN}]══╝{R}")
        footer_hint = f"{lm}{YELLOW}[*] Press Enter to return...{R}"

        top_pad = max(1, (lines - (len(dialog_lines) + 2)) // 2)
        sys.stdout.write("\033[3J\033[2J\033[H")
        sys.stdout.write("\n" * top_pad)
        sys.stdout.write("\n".join(dialog_lines))
        sys.stdout.write(f"\n\n{footer_hint}")
        sys.stdout.flush()
        time.sleep(0.025)


def get_left_shell_prompt(typed_buffer=""):
    return (
        f"\n{BLUE}┌──({B}{CYAN}CodeX{R}{BLUE}㉿{B}{GREEN}BD{R}{BLUE})"
        f"-[{WHITE}~/Tools{R}{BLUE}]\n"
        f"└─{B}{YELLOW}⚡{CYAN}❯{GREEN}❯{R} {typed_buffer}"
    )


def render_dashboard(angle, typed_buffer="", full_clear=False):
    cols, lines = get_term_size()
    if full_clear:
        sys.stdout.write("\033[3J\033[2J\033[H")
    else:
        sys.stdout.write("\033[H")

    earth_rows = render_round_earth(angle, cols)
    box_rows = build_guide_prompt_box(cols)
    content_block = earth_rows + [""] + box_rows

    usable_lines = max(20, lines - 5)
    top_offset = max(0, (usable_lines - len(content_block)) // 2)

    out = ["\033[2K" for _ in range(top_offset)]
    for c_line in content_block:
        out.append("\033[2K" + c_line)

    for _ in range(5):
        out.append("\033[2K")

    sys.stdout.write("\n".join(out))
    sys.stdout.write(get_left_shell_prompt(typed_buffer))
    sys.stdout.flush()


def main():
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    angle = 0.0
    typed_buffer = ""
    last_size = os.get_terminal_size()

    try:
        tty.setcbreak(fd)
        render_dashboard(angle, typed_buffer, full_clear=True)

        while True:
            cur_size = os.get_terminal_size()
            resized = cur_size != last_size
            if resized:
                last_size = cur_size

            rlist, _, _ = select.select([sys.stdin], [], [], 0.11)
            if rlist:
                ch = sys.stdin.read(1)
                if ch in ("\n", "\r"):
                    cmd = typed_buffer.strip()
                    typed_buffer = ""
                    cols, lines = get_term_size()
                    low_cmd = cmd.lower()

                    if low_cmd in ["00", "exit", "quit"]:
                        print(f"\n  {RED}[!] Exiting CodeX㉿BD Shell...{R}")
                        break

                    elif low_cmd == "clear":
                        render_dashboard(angle, "", full_clear=True)

                    elif cmd != "":
                        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
                        show_centered_detail_dialog(cmd, cols, lines)
                        input()
                        tty.setcbreak(fd)
                        last_size = os.get_terminal_size()
                        render_dashboard(angle, "", full_clear=True)

                    else:
                        render_dashboard(angle, "", full_clear=True)

                elif ch in ("\x7f", "\b"):
                    typed_buffer = typed_buffer[:-1]
                    render_dashboard(angle, typed_buffer, full_clear=resized)
                else:
                    typed_buffer += ch
                    sys.stdout.write(ch)
                    sys.stdout.flush()
            else:
                angle += 0.11
                render_dashboard(angle, typed_buffer, full_clear=resized)

    except KeyboardInterrupt:
        print(f"\n  {RED}[!] Stopped.{R}")
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


if __name__ == "__main__":
    main()
