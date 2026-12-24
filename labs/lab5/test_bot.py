import os
import subprocess
import sys
import unittest
from unittest.mock import patch

import bot


class TestBot(unittest.TestCase):
    def test_answers(self):
        for text, fragment in [
            ("/start", "Привет"),
            ("Чек-лист", "фикс-втулку"),
            ("Совместимость", "120 мм"),
            ("Передача", "46/17 = 2.71"),
            ("?", "клавиатуре"),
        ]:
            with self.subTest(text=text):
                self.assertIn(fragment, bot.answer(text))

    @patch("bot.telegram")
    def test_telegram_payloads(self, api):
        api.side_effect = [[
            {"update_id": 7, "message": {"chat": {"id": 13}, "text": "/start"}},
            {"update_id": 8, "message": {"chat": {"id": 42}, "photo": []}},
            {"update_id": 9, "message": {"chat": {"id": 42}, "text": "Передача"}},
        ], {}, {}]
        self.assertEqual(bot.poll("test", 7), 10)
        self.assertEqual([call.args[1] for call in api.call_args_list],
                         ["getUpdates", "sendMessage", "sendMessage"])
        self.assertEqual(api.call_args_list[0].args[2], {"offset": 7, "timeout": 25})
        first = api.call_args_list[1].args[2]
        self.assertEqual(first["chat_id"], 13)
        self.assertEqual(first["reply_markup"], {"keyboard": bot.MENU, "resize_keyboard": True})
        last = api.call_args_list[2].args[2]
        self.assertEqual(last["chat_id"], 42)
        self.assertIn("2.71", last["text"])

    def test_no_token(self):
        env = dict(os.environ, PYTHONIOENCODING="utf8")
        env.pop("BOT_TOKEN", None)
        run = subprocess.run([sys.executable, "bot.py"], capture_output=True,
                             text=True, encoding="utf-8", env=env)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("BOT_TOKEN", run.stderr)

    def test_demo_entrypoint(self):
        demo = subprocess.check_output([sys.executable, "bot.py", "--demo"],
                                       text=True, encoding="utf-8",
                                       env=dict(os.environ, PYTHONIOENCODING="utf8"))
        for text in ["/start"] + bot.MENU[0]:
            self.assertIn(f">>> {text}", demo)
        self.assertIn("46/17 = 2.71", demo)


if __name__ == "__main__":
    unittest.main()
