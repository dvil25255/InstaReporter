# coding=utf-8
#!/usr/bin/env python3

from __future__ import annotations

from pathlib import Path
import random

from colorama import Fore, Back, Style


def print_success(message: str, *argv: str) -> None:
    print(Fore.GREEN + "[ OK ] " + Style.RESET_ALL + Style.BRIGHT, end="")
    print(message, end=" ")
    for arg in argv:
        print(arg, end=" ")
    print("")


def print_error(message: str, *argv: str) -> None:
    print(Fore.RED + "[ ERR ] " + Style.RESET_ALL + Style.BRIGHT, end="")
    print(message, end=" ")
    for arg in argv:
        print(arg, end=" ")
    print("")


def print_status(message: str, *argv: str) -> None:
    print(Fore.BLUE + "[ * ] " + Style.RESET_ALL + Style.BRIGHT, end="")
    print(message, end=" ")
    for arg in argv:
        print(arg, end=" ")
    print("")


def ask_question(message: str, *argv: str) -> str:
    prompt = Fore.BLUE + "[ ? ] " + Style.RESET_ALL + Style.BRIGHT + message
    for arg in argv:
        prompt += " " + arg
    print(prompt, end="")
    return input(": ")


def parse_proxy_file(fpath: str) -> list[str]:
    proxy_file = Path(fpath)
    if not proxy_file.exists():
        print("")
        print_error("Proxy file not found! (Are you entering the wrong path?)")
        print_error("Program exits!")
        exit(1)

    proxies = [line.strip() for line in proxy_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(proxies) > 50:
        proxies = random.sample(proxies, 50)

    print("")
    print_success(f"{len(proxies)} Number of proxies found!")
    return proxies
