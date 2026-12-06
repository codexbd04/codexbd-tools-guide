import math
import os
import select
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

# Knowledge base: tool_key -> (display_name, category_badge, description)
TOOLS_DB = {
    "nmap": (
        "Nmap",
        "NETWORK SCANNER",
        "Scans networks to find active hosts, open ports, running services, and OS versions for authorized security audits.",
    ),
    "sqlmap": (
        "SQLMap",
        "SQL INJECTION AUDIT",
        "Tests web parameters for SQL injection vulnerabilities and helps developers verify and patch database query flaws.",
    ),
    "hydra": (
        "Hydra",
        "AUTH SECURITY AUDIT",
        "Audits login services such as SSH, FTP, and HTTP against weak password policies in authorized environments.",
    ),
    "nikto": (
        "Nikto",
        "WEB SERVER AUDIT",
        "Checks web servers for outdated software versions, risky files, and server misconfigurations during permitted audits.",
    ),
    "gobuster": (
        "Gobuster",
        "DIR & DNS FINDER",
        "Finds hidden web directories, files, and DNS subdomains during authorized reconnaissance and site auditing.",
    ),
    "ffuf": (
        "ffuf",
        "WEB FUZZER",
        "Fast web fuzzer used to discover hidden paths, parameters, and virtual hosts in authorized testing.",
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
    "netcat": (
        "Netcat",
        "TCP/UDP SOCKET TOOL",
        "Reads and writes data over TCP and UDP connections for port checks, banner inspection, and network debugging.",
    ),
    "tshark": (
        "Tshark",
        "PACKET ANALYZER",
        "Captures and analyzes live network traffic from the terminal to debug protocols and monitor permitted networks.",
    ),
    "wireshark": (
        "Wireshark",
        "TRAFFIC INSPECTOR",
        "Inspects network packets and protocols in detail to diagnose connectivity issues and analyze traffic.",
    ),
    "aircrack": (
        "Aircrack-ng",
        "WIFI SECURITY AUDIT",
        "Audits wireless capture handshakes and WPA/WPA2 security strength strictly on your own WiFi network.",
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
        "High-speed password hash auditing utility used to evaluate hash resilience on authorized data.",
    ),
    "binwalk": (
        "Binwalk",
        "FIRMWARE ANALYZER",
        "Analyzes binary files and firmware images to inspect embedded structures, filesystems, and headers.",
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
    """Box with 'Codex BD Tools Details' title and custom instruction instead of tool lists."""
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

    msg_1 = "Type any tool name and press"
    msg_2 = "Enter to see what it does in"
    msg_3 = "the detail box."

    out = [
        top_cut,
        row_box(hdr_col, f"* {hdr_plain.center(inner_w - 4)} *"),
        f"{lm}{PURPLE}╞{bar}╡{R}",
        row_box(f"{WHITE}{B}{msg_1.center(inner_w)}{R}", msg_1.center(inner_w)),
        row_box(f"{NEON}{B}{msg_2.center(inner_w)}{R}", msg_2.center(inner_w)),
        row_box(f"{YELLOW}{B}{msg_3.center(inner_w)}{R}", msg_3.center(inner_w)),
        f"{lm}{PURPLE}╞{bar}╡{R}",
    ]

    ex_plain = "Ex: nmap | sqlmap | hydra | curl"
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


def lookup_tool_details(raw_query):
    q = raw_query.strip().lower()
    if q in TOOLS_DB:
        return TOOLS_DB[q]
    for k, val in TOOLS_DB.items():
        if q in k or k in q:
            return val
    return (
        raw_query.strip().upper(),
        "SECURITY TOOL OVERVIEW",
        f"{raw_query.strip()} is a command-line or security utility used in network, web, or system analysis. Always use only on authorized targets and permitted labs.",
    )


def show_centered_detail_dialog(query_name, cols, lines):
    """Centered detail box showing what the entered tool does with smooth typing animation."""
    name, badge, description = lookup_tool_details(query_name)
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
    top_title = f"TOOL: {name.upper()}"[: max(6, inner_w - 6)]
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
