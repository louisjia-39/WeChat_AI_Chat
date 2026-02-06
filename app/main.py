from __future__ import annotations

import argparse
import asyncio

from .config import load_settings
from .llm import LlmClient
from .memory import MemoryStore
from .wechat_bot import WechatGirlfriendBot, run_outbox_loop


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="WeChat AI 女友机器人")
    subparsers = parser.add_subparsers(dest="command")

    send_parser = subparsers.add_parser("send", help="主动发送消息")
    send_parser.add_argument("--to", required=True, help="好友备注或昵称")
    send_parser.add_argument("--text", required=True, help="消息内容")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    settings = load_settings()
    memory = MemoryStore(settings.memory_db_path)

    if args.command == "send":
        memory.enqueue_outbox(args.to, args.text)
        print("消息已入队，机器人在线后会发送。")
        return

    llm = LlmClient(settings)
    bot = WechatGirlfriendBot(settings, memory, llm)

    loop = asyncio.get_event_loop()
    loop.create_task(run_outbox_loop(bot))
    loop.run_until_complete(bot.start())


if __name__ == "__main__":
    main()
