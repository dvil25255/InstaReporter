# coding=utf-8
#!/usr/bin/env python3

from __future__ import annotations

from libs.check_modules import check_modules
from os import _exit

check_modules()

from libs.logo import print_logo
from libs.utils import print_success
from libs.utils import print_error
from libs.utils import ask_question
from libs.utils import print_status
from libs.utils import parse_proxy_file
from libs.proxy_harvester import find_proxies
from libs.attack import report_profile_attack
from libs.attack import report_video_attack

from multiprocessing import Process
from colorama import Fore, Back, Style


def chunked(lst: list[str], size: int) -> list[list[str]]:
    return [lst[i : i + size] for i in range(0, len(lst), size)]


def profile_attack_process(username: str, proxy_list: list[str]) -> None:
    if not proxy_list:
        for _ in range(10):
            report_profile_attack(username, None)
        return

    for proxy in proxy_list:
        report_profile_attack(username, proxy)


def video_attack_process(video_url: str, proxy_list: list[str]) -> None:
    if not proxy_list:
        for _ in range(10):
            report_video_attack(video_url, None)
        return

    for proxy in proxy_list:
        report_video_attack(video_url, proxy)


def video_attack(proxies: list[str]) -> None:
    video_url = ask_question("Enter the link of the video you want to report")
    print(Style.RESET_ALL)
    if not proxies:
        for k in range(5):
            p = Process(target=video_attack_process, args=(video_url, []))
            p.start()
            print_status(f"{k + 1}. Transaction Opened!")
        return

    chunks = chunked(proxies, 20)

    print("")
    print_status("Video complaint attack is starting!\n")

    for index, proxy_list in enumerate(chunks, start=1):
        p = Process(target=video_attack_process, args=(video_url, proxy_list))
        p.start()
        print_status(f"{index}. Transaction Opened!")
        if index == 5:
            print()


def profile_attack(proxies: list[str]) -> None:
    username = ask_question("Enter the username of the person you want to report")
    print(Style.RESET_ALL)
    if not proxies:
        for k in range(5):
            p = Process(target=profile_attack_process, args=(username, []))
            p.start()
            print_status(f"{k + 1}. Transaction Opened!")
        return

    chunks = chunked(proxies, 20)

    print("")
    print_status("Profile complaint attack is starting!\n")

    for index, proxy_list in enumerate(chunks, start=1):
        p = Process(target=profile_attack_process, args=(username, proxy_list))
        p.start()
        print_status(f"{index}. Transaction Opened!")
        if index == 5:
            print()


def main() -> None:
    print_success("Modules loaded!\n")

    ret = ask_question("Would you like to use a proxy? [Y/N]")
    proxies: list[str] = []

    match ret.strip().lower():
        case "y":
            ret = ask_question("Would you like to collect your proxies from the internet? [Y/N]")
            match ret.strip().lower():
                case "y":
                    print_status("Gathering proxy from the Internet! This may take a while.\n")
                    proxies = find_proxies()
                case "n":
                    print_status("Please have a maximum of 50 proxies in a file!")
                    file_path = ask_question("Enter the path to your proxy list")
                    proxies = parse_proxy_file(file_path)
                case _:
                    print_error("Answer not understood, exiting!")
                    exit(1)
            print_success(f"{len(proxies)} Number of proxies found!\n")
        case "n":
            pass
        case _:
            print_error("Answer not understood, exiting!")
            exit(1)

    print("")
    print_status("1 - Report the profile.")
    print_status("2 - Report a video.")
    report_choice = ask_question("Please select the complaint method")
    print("")

    if not report_choice.isdigit():
        print_error("The answer is not understood.")
        exit(1)

    choice = int(report_choice)
    if choice == 1:
        profile_attack(proxies)
    elif choice == 2:
        video_attack(proxies)
    else:
        print_error("The answer is not understood.")
        exit(1)


if __name__ == "__main__":
    print_logo()
    try:
        main()
        print(Style.RESET_ALL)
    except KeyboardInterrupt:
        print("\n\n" + Fore.RED + "[ * ] The program is closing!")
        print(Style.RESET_ALL)
        _exit(0)
