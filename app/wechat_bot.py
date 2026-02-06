from __future__ import annotations

import asyncio
from typing import Optional

from wechaty import Contact, Message, Wechaty

from .config import Settings
from .llm import LlmClient
from .memory import MemoryStore


class WechatGirlfriendBot(Wechaty):
    def __init__(self, settings: Settings, memory: MemoryStore, llm: LlmClient) -> None:
        super().__init__()
        self.settings = settings
        self.memory = memory
        self.llm = llm

    async def on_message(self, msg: Message) -> None:
        if msg.self():
            return

        talker = msg.talker()
        if talker is None:
            return

        text = msg.text().strip()
        if not text:
            return

        user_id = talker.contact_id
        self.memory.add_message(user_id, "user", text)

        summary = self.memory.get_summary(user_id)
        recent = self.memory.get_recent_messages(user_id)
        recent_text = "\n".join(f"{item.role}: {item.content}" for item in recent)

        system_prompt = (
            f"{self.settings.persona}\n"
            "你需要像真实女友一样回复，语气亲密温柔。"
        )
        messages = [
            {"role": "system", "content": system_prompt},
        ]
        if summary:
            messages.append({"role": "system", "content": f"长期记忆摘要：{summary}"})
        if recent_text:
            messages.append({"role": "user", "content": f"最近对话：\n{recent_text}"})
        messages.append({"role": "user", "content": text})

        reply = self.llm.chat(messages)
        await msg.say(reply)
        self.memory.add_message(user_id, "assistant", reply)

        await self._update_summary(user_id)

    async def _update_summary(self, user_id: str) -> None:
        recent = self.memory.get_recent_messages(user_id, limit=20)
        if not recent:
            return

        conversation = "\n".join(f"{item.role}: {item.content}" for item in recent)
        summary = self.llm.summarize(conversation)
        self.memory.update_summary(user_id, summary)

    async def send_outbox_messages(self) -> None:
        pending = list(self.memory.fetch_pending_outbox())
        for outbox_id, to_name, content in pending:
            contact = await Contact.find(to_name)
            if contact is None:
                continue
            await contact.say(content)
            self.memory.mark_outbox_sent(outbox_id)


async def run_outbox_loop(bot: WechatGirlfriendBot, interval: float = 5.0) -> None:
    while True:
        await bot.send_outbox_messages()
        await asyncio.sleep(interval)
