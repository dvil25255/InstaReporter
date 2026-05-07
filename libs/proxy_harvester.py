# coding=utf-8
#!/usr/bin/env python3

from __future__ import annotations

import asyncio

from proxybroker import Broker

from libs.utils import print_error
from libs.utils import print_status
from libs.utils import print_success


async def show(proxies: asyncio.Queue, proxy_list: list[str]) -> None:
    while len(proxy_list) < 100:
        proxy = await proxies.get()
        if proxy is None:
            break

        proxy_data = proxy.as_json()
        proxy_str = f"{proxy_data['host']}:{proxy_data['port']}"
        print_success(f"[{len(proxy_list) + 1}/100]", "Proxy found:", proxy_str)
        proxy_list.append(proxy_str)


def find_proxies() -> list[str]:
    proxy_list: list[str] = []
    proxies: asyncio.Queue = asyncio.Queue()
    broker = Broker(proxies)
    tasks = asyncio.gather(
        broker.find(types=["HTTPS"], limit=100),
        show(proxies, proxy_list),
    )

    asyncio.run(tasks)

    if len(proxy_list) % 5 != 0 and len(proxy_list) > 5:
        proxy_list = proxy_list[: -(len(proxy_list) % 5)]

    return proxy_list
